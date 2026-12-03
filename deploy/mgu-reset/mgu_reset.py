#!/usr/bin/env python3
"""mgu_reset.py - MGU Store 재설치 도구 (PC에서 실행, Python 3.8+, 표준 라이브러리만 사용).

  python3 mgu_reset.py find      -i <id_rsa>   헤드유닛 IP 찾기
  python3 mgu_reset.py scan      -i <id_rsa>   무엇이 설치되어 있는지 보기 (아무것도 바꾸지 않음)
  python3 mgu_reset.py download                MGU Store를 PC에 받아두기 (인터넷 필요, 차 연결 불필요)
  python3 mgu_reset.py clean     -i <id_rsa>   전체 삭제: MGU Store + Store로 설치한 앱/툴
                                               + SSH로 직접 올린 키트(deploy-car.sh / mgu-app-install.sh)와 그 앱
  python3 mgu_reset.py install   -i <id_rsa>   받아둔 MGU Store로 설치 (받아둔 것이 없으면 인터넷에서)
  python3 mgu_reset.py reinstall -i <id_rsa>   clean 후 install

옵션
  -i, --identity <파일>  root 개인키 (id_rsa)
  --host <주소>          헤드유닛 주소를 직접 지정 (없으면 자동으로 찾음: 핫스팟 172.16.222.97 → ENET)
  --port <n>             SSH 포트 (기본 22)
  --user <이름>          SSH 사용자 (기본 root)
  --dir <폴더>           받아둔 파일 폴더 (기본: 이 스크립트 옆 mgu-offline)
  --yes                  확인 질문 없이 진행
  --purge-backups        clean: 직접 올린 키트의 백업(/var/opt/public/mgu_custom_backup 등)까지 삭제
  --no-reboot            clean: 끝나고 재시작을 묻지 않음

삭제 순서: ① MGU Store 공식 설치기(mgu-install)의 uninstall이 Store와 Store로 설치한 모든 앱/툴을 지움
           ② 남은 '직접 올린' 앱을 키트 자체 도구(mgu-app-install.sh)로 지우고 hook·renderer·inputgate·키트 폴더 정리
           ③ 헤드유닛 재시작
Store가 '재시작 후 다시 실행'을 요구하면 재시작 후 같은 명령을 다시 실행하면 이어서 끝냅니다.
"""
import argparse
import gzip
import hashlib
import json
import os
import platform
import re
import select
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STORE_REPO = 'robertnisipeanu/mgu-store'
INSTALLER_BASE = 'https://github.com/%s/releases/download/installer' % STORE_REPO
INSTALLER_JS = 'https://raw.githubusercontent.com/%s/main/deploy/mgu-install.js' % STORE_REPO
HOTSPOT = '172.16.222.97'
HSFZ_IDENT_PORT, HSFZ_DIAG_PORT, TESTER, HEAD_UNIT = 6811, 6801, 0xF4, 0x63
LAST_ENET = Path.home() / '.cache' / 'mgu-store' / 'last_hu_enet_ip'   # mgu-install.js와 같은 파일
REMOTE_TMP = '/tmp/mgu-reset'
WINDOWS = os.name == 'nt'


def say(msg=''):
    print(msg, flush=True)


def fail(msg, code=1):
    print('[오류] ' + msg, file=sys.stderr, flush=True)
    sys.exit(code)


def ask(question, opts):
    if opts.yes:
        return True
    try:
        return input(question + ' [y/N] ').strip().lower() in ('y', 'yes')
    except EOFError:
        return False


# ---------------------------------------------------------------- 헤드유닛 찾기

def ssh_banner(host, port=22, local=None, timeout=4):
    """SSH 배너면 문자열, 응답은 있는데 SSH가 아니면 False, 응답이 없으면 None."""
    try:
        s = socket.create_connection((host, int(port)), timeout, (local, 0) if local else None)
    except ConnectionRefusedError:
        return False
    except OSError:
        return None
    try:
        s.settimeout(timeout)
        data = b''
        while b'\n' not in data and len(data) < 255:
            chunk = s.recv(255)
            if not chunk:
                break
            data += chunk
        line = data.split(b'\n')[0].decode('latin1').strip()
        return line if line.startswith('SSH-') else False
    except OSError:
        return False
    finally:
        s.close()


def link_local_addresses():
    """PC에서 169.254.x.x 주소를 가진 인터페이스(ENET 어댑터)의 주소들."""
    cmds = [['ipconfig']] if WINDOWS else [['ip', '-4', '-o', 'addr'], ['ifconfig']]
    for cmd in cmds:
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        found = []
        for ip in re.findall(r'169\.254\.\d{1,3}\.\d{1,3}', out):
            # 브로드캐스트(…255.255)와 넷마스크 줄은 제외
            if not ip.endswith('.255.255') and ip not in found:
                found.append(ip)
        return found
    return []


def is_link_local_host(ip, local):
    m = re.match(r'^169\.254\.(\d{1,3})\.(\d{1,3})$', ip or '')
    return bool(m) and 1 <= int(m.group(1)) <= 254 and int(m.group(2)) <= 255 and ip != local


def hsfz_gateway(local, timeout=6.0):
    """ENET 게이트웨이(ZGW) 주소: UDP 6811로 HSFZ 식별(00 00 00 00 00 11)을 브로드캐스트."""
    ident = bytes([0, 0, 0, 0, 0, 0x11])
    socks = []
    send = None
    for port in (HSFZ_IDENT_PORT, 0):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.bind((local, port))
            send = s
            break
        except OSError:
            s.close()
    if not send:
        return None
    socks.append(send)
    try:   # 게이트웨이가 브로드캐스트로 답할 때를 위해 모든 주소의 6811도 듣는다
        a = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        a.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        a.bind(('0.0.0.0', HSFZ_IDENT_PORT))
        socks.append(a)
    except OSError:
        pass
    try:
        end = time.time() + timeout
        next_send = 0
        while time.time() < end:
            if time.time() >= next_send:
                for dst in ('169.254.255.255', '255.255.255.255'):
                    try:
                        send.sendto(ident, (dst, HSFZ_IDENT_PORT))
                    except OSError:
                        pass
                next_send = time.time() + 1
            ready, _, _ = select.select(socks, [], [], 0.3)
            for s in ready:
                try:
                    msg, addr = s.recvfrom(4096)
                except OSError:
                    continue
                if msg != ident and addr[0] != local:
                    return addr[0]
        return None
    finally:
        for s in socks:
            s.close()


def hsfz_head_unit_address(gw, local, timeout=8.0):
    """게이트웨이에 헤드유닛(0x63) IP를 묻는다: UDS 22 17 2A (읽기만 함, 세션 변경 없음)."""
    uds = bytes([0x22, 0x17, 0x2A])
    frame = struct.pack('>IHBB', 2 + len(uds), 0x0001, TESTER, HEAD_UNIT) + uds
    try:
        s = socket.create_connection((gw, HSFZ_DIAG_PORT), timeout, (local, 0))
    except OSError:
        return None
    try:
        s.settimeout(timeout)
        s.sendall(frame)
        buf = b''
        end = time.time() + timeout
        while time.time() < end:
            chunk = s.recv(4096)
            if not chunk:
                return None
            buf += chunk
            while len(buf) >= 6 and len(buf) >= 6 + struct.unpack('>I', buf[:4])[0]:
                length, control = struct.unpack('>IH', buf[:6])
                payload, buf = buf[8:6 + length], buf[6 + length:]
                # ack(0x0002), 빈 프레임, response pending(7F xx 78)은 답이 아님
                if control != 0x0001 or not payload or (len(payload) >= 3 and payload[0] == 0x7F and payload[2] == 0x78):
                    continue
                if len(payload) >= 8 and payload[:3] == b'\x62\x17\x2a':
                    return '.'.join(str(b) for b in payload[4:8])
                return None
        return None
    except OSError:
        return None
    finally:
        s.close()


def read_last():
    try:
        ip = LAST_ENET.read_text().strip()
        return ip if re.match(r'^169\.254\.\d+\.\d+$', ip) else None
    except OSError:
        return None


def save_last(ip):
    try:
        LAST_ENET.parent.mkdir(parents=True, exist_ok=True)
        LAST_ENET.write_text(ip + '\n')
    except OSError:
        pass


def find_unit(opts):
    """opts.host / opts.bind를 정한다."""
    if opts.host:
        say('헤드유닛: %s:%s (직접 지정)' % (opts.host, opts.port))
        return
    say('헤드유닛 찾는 중...')
    banner = ssh_banner(HOTSPOT, 22)
    if banner:
        opts.host, opts.bind = HOTSPOT, None
        say('헤드유닛: %s (차량 Wi-Fi 핫스팟)' % HOTSPOT)
        return
    closed = HOTSPOT if banner is False else None
    last = read_last()
    tried = []
    locals_ = link_local_addresses()
    for local in locals_:
        gw = hsfz_gateway(local)
        reported = hsfz_head_unit_address(gw, local) if gw else None
        ip = reported if is_link_local_host(reported, local) else None
        if gw:
            say('  ENET %s: 게이트웨이 %s, 헤드유닛 %s' % (local, gw, ip or '응답 없음'))
        for cand in [c for c in dict.fromkeys([ip, last]) if is_link_local_host(c, local)]:
            tried.append(cand)
            if ssh_banner(cand, 22, local):
                save_last(cand)
                opts.host, opts.port = cand, 22
                opts.bind = None if WINDOWS else local   # Windows의 오래된 OpenSSH는 -b가 실패함
                say('헤드유닛: %s (ENET, PC 주소 %s%s)' % (cand, local, '' if cand == ip else ', 지난번 주소'))
                return
        closed = closed or ip
    if closed:
        fail('헤드유닛(%s)은 찾았지만 SSH가 닫혀 있습니다. root SSH를 먼저 켜고 다시 실행하세요.' % closed)
    lines = ['헤드유닛이 SSH에 응답하지 않습니다. 차량 Wi-Fi 핫스팟에 연결하거나 ENET 케이블을 연결하고(차량 깨어 있는 상태) 다시 실행하세요.',
             '다른 경로라면 --host <주소> 로 지정하세요.']
    if tried:
        lines.append('ENET로 시도한 주소: ' + ', '.join(tried))
    if not locals_:
        lines.append('PC에 169.254.x.x 주소가 없습니다. ENET 연결 후 Windows는 1분쯤 기다리고, '
                     'Linux는 nmcli con mod <연결이름> ipv4.method link-local 후 다시 연결하세요.')
    fail('\n'.join(lines))


# ---------------------------------------------------------------- SSH

def check_key(opts):
    if not opts.identity:
        fail('root 개인키를 -i <id_rsa 경로> 로 알려주세요.', 2)
    key = Path(opts.identity).expanduser()
    if not key.is_file():
        fail('개인키 파일이 없습니다: %s' % key, 2)
    opts.identity = str(key.resolve())
    if not WINDOWS and key.stat().st_mode & 0o077:
        fail('ssh는 다른 사람이 읽을 수 있는 키를 쓰지 않습니다. 실행: chmod 600 "%s"' % key, 2)


_ssh_ver = None


def rsa_opts():
    global _ssh_ver
    if _ssh_ver is None:
        try:
            r = subprocess.run(['ssh', '-V'], capture_output=True, text=True)
        except OSError:
            fail('ssh(OpenSSH 클라이언트)가 없습니다. Windows: 설정 → 앱 → 선택적 기능 → OpenSSH 클라이언트', 2)
        m = re.search(r'OpenSSH[^\d]*(\d+)\.(\d+)', (r.stderr or '') + (r.stdout or ''))
        _ssh_ver = int(m.group(1)) + int(m.group(2)) / 100 if m else 0
    # 헤드유닛의 키가 ssh-rsa라서 OpenSSH 8.8 이상은 따로 허용해야 함
    return ['-o', 'HostKeyAlgorithms=+ssh-rsa', '-o', 'PubkeyAcceptedAlgorithms=+ssh-rsa'] if _ssh_ver >= 8.08 else []


def ssh_args(opts, remote):
    args = ['ssh', '-p', str(opts.port)]
    if opts.bind:
        args += ['-b', opts.bind]
    args += ['-i', opts.identity, '-o', 'IdentitiesOnly=yes', '-o', 'ConnectTimeout=15',
             '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR']
    return args + rsa_opts() + ['%s@%s' % (opts.user, opts.host), remote]


def ssh(opts, remote, data=b'', capture=False):
    """remote 명령 실행 (data는 stdin). 큰따옴표/역슬래시 없는 명령만 (Windows 인용 문제)."""
    r = subprocess.run(ssh_args(opts, remote), input=data, stdout=subprocess.PIPE if capture else None)
    if r.returncode == 255:
        hint = ''
        if WINDOWS:
            hint = ('\nWindows에서 키 권한 오류가 나면: icacls "%s" /inheritance:r /grant:r "%%USERNAME%%:R"' % opts.identity)
        fail('SSH 연결 실패 (%s@%s:%s). 키와 연결을 확인하세요.%s' % (opts.user, opts.host, opts.port, hint))
    return r.returncode, (r.stdout.decode('utf-8', 'replace') if capture else '')


def run_sh(opts, script, env=None, capture=False):
    """sh 스크립트를 stdin으로 보내 실행."""
    head = 'export LC_ALL=C\n' + ''.join('%s=%s\n' % (k, v) for k, v in (env or {}).items())
    return ssh(opts, 'sh -s', (head + script).encode(), capture)


# ---------------------------------------------------------------- 헤드유닛에서 실행하는 스크립트

# 읽기만 함. KEY=값 줄로 보고.
SCAN_SH = r'''
OAP=/var/opt/public/oap; MAIN=$OAP/oap_12201; UIDS=$MAIN/security/uids.txt; CUSTOM=$MAIN/data/custom_apps.json
if [ -e /usr/bin/Hmi8 ] && [ ! -e /usr/bin/HmiMain3D ]; then echo HMI=iDrive8; else echo HMI=iDrive7; fi
[ -e /var/opt/mgu-deploy/mgu-deploy.sh ] && echo STORE=yes || echo STORE=no
for f in $(find /var/opt /home/root /tmp /data -maxdepth 3 \( -name deploy-car.sh -o -name mgu-app-install.sh \) 2>/dev/null); do
    case "$f" in /var/opt/mgu-deploy/*|/tmp/mgu-reset/*) continue;; esac
    grep -q -e 'install the custom apps on a real BMW MGU' -e 'install custom OAP apps on a BMW MGU' "$f" 2>/dev/null && echo "KITDIR=$(dirname "$f")"
done | sort -u
[ -d $OAP/_mgu_custom ] && echo KITHOOK=$OAP/_mgu_custom
[ -f /etc/systemd/system/oapcontroller.service.d/50-mgu-custom-apps.conf ] && echo KITHOOK=/etc/systemd/system/oapcontroller.service.d/50-mgu-custom-apps.conf
[ -e /var/opt/mgu-renderd ] && echo KITRENDER=/var/opt/mgu-renderd
for f in /etc/systemd/system/mgu-renderd.service /etc/systemd/system/mgu-renderd-hmi.service /etc/systemd/system/mgu-inputgate-guard.service \
         /etc/systemd/system/mgu-inputgate-check.service /etc/systemd/system/hmi.service.d/zz-mgu-inputgate.conf /etc/systemd/system/hmi8.service.d/zz-mgu-inputgate.conf; do
    [ -e "$f" ] && echo KITRENDER=$f
done
for d in /var/opt/public/mgu_custom_backup /var/opt/public/mgu_reset_backup /var/opt/mgu-custom-apps*/backups; do [ -d "$d" ] && echo "KITBACKUP=$d"; done
if [ -f "$UIDS" ]; then
    sed 's/\r//' "$UIDS" | while IFS='=' read -r u id || [ -n "$u" ]; do
        [ -n "$u" ] && [ -n "$id" ] || continue
        kind=
        [ -f "$OAP/oap_$u/source/javascript/kit/app-spec.json" ] && kind=kit
        [ -z "$kind" ] && [ -f "$CUSTOM" ] && grep -q "\"$id\"" "$CUSTOM" && kind=custom
        [ -n "$kind" ] || continue
        v=$(sed -n 's/.*"version"[^"]*"\([^"]*\)".*/\1/p' "$OAP/oap_$u/source/package.json" 2>/dev/null | head -n 1)
        echo "APP=$u $id ${v:--}"
    done
fi
'''

# Store가 없어진 뒤에만 실행: 남은 '직접 올린' 앱과 키트 흔적을 키트 자체 도구로 정리.
KIT_CLEAN_SH = r'''
set -u
X=/tmp/mgu-reset/mgu-app-install.sh
OAP=/var/opt/public/oap; MAIN=$OAP/oap_12201; UIDS=$MAIN/security/uids.txt; CUSTOM=$MAIN/data/custom_apps.json
say() { echo "[mgu-reset] $*"; }
[ "$(id -u)" = 0 ] || { say "root가 아닙니다"; exit 1; }
[ -e /var/opt/mgu-deploy/mgu-deploy.sh ] && { say "MGU Store(deploy tool)가 아직 있습니다 - 먼저 Store 삭제를 끝내세요"; exit 3; }
export BACKUP_ROOT=/var/opt/public/mgu_reset_backup NO_RESTART=1
rc=0; STOPPED=0
if [ -d "$MAIN" ] && [ -f "$UIDS" ] && [ -x /usr/bin/node ]; then
    ids=$(sed 's/\r//' "$UIDS" | while IFS='=' read -r u id || [ -n "$u" ]; do
        [ -n "$u" ] && [ -n "$id" ] || continue
        if [ -f "$OAP/oap_$u/source/javascript/kit/app-spec.json" ] || { [ -f "$CUSTOM" ] && grep -q "\"$id\"" "$CUSTOM"; }; then echo "$id"; fi
    done)
    hook=0; { [ -d $OAP/_mgu_custom ] || [ -f /etc/systemd/system/oapcontroller.service.d/50-mgu-custom-apps.conf ]; } && hook=1
    if [ -n "$ids" ] || [ $hook = 1 ]; then
        say "앱 플랫폼 정지 (화면의 앱 목록이 잠시 사라짐)"
        systemctl stop oapcontroller.service; STOPPED=1
    fi
    if [ -n "$ids" ]; then
        say "직접 올린 앱 삭제:" $ids
        sh "$X" uninstall $ids || rc=1
    fi
    if [ $hook = 1 ]; then
        sh "$X" unpatch || rc=1
    fi
    if [ -f "$CUSTOM" ] && [ "$(tr -d ' \t\r\n' < "$CUSTOM")" = "{}" ]; then rm -f "$CUSTOM"; fi
fi
# renderer / 페이지 템플릿 / inputgate (Doom 컨트롤러) 정리 - 키트 도구가 쓰는 것과 같은 절차
if [ -e /var/opt/mgu-renderd ] || [ -e /etc/systemd/system/mgu-renderd.service ] || [ -e /etc/systemd/system/mgu-renderd-hmi.service ] \
   || [ -e /etc/systemd/system/mgu-inputgate-guard.service ] || ls /etc/systemd/system/hmi*.service.d/zz-mgu-inputgate.conf >/dev/null 2>&1; then
    if [ -d "$MAIN" ] && [ -f "$UIDS" ] && [ -x /usr/bin/node ]; then
        sh "$X" renderd-remove || rc=1
    else
        say "키트 도구를 쓸 수 없는 유닛이라 renderer 파일만 지웁니다"
        systemctl stop mgu-renderd.service 2>/dev/null
        mount -o remount,rw / 2>/dev/null
        rm -f /etc/systemd/system/mgu-renderd.service /etc/systemd/system/oapcontroller.service.wants/mgu-renderd.service \
              /etc/systemd/system/mgu-renderd-hmi.service /etc/systemd/system/hmi.service.wants/mgu-renderd-hmi.service \
              /etc/systemd/system/mgu-inputgate-guard.service /etc/systemd/system/mgu-inputgate-check.service \
              /etc/systemd/system/hmi.service.d/zz-mgu-inputgate.conf /etc/systemd/system/hmi8.service.d/zz-mgu-inputgate.conf
        sync; mount -o remount,ro / 2>/dev/null
        systemctl daemon-reload; rm -rf /var/opt/mgu-renderd
    fi
fi
# 키트 폴더 (push-to-car.sh / USB로 복사한 것)
for d in $KITDIRS; do
    [ -d "$d" ] || continue
    case "$d" in /|/var|/var/opt|/var/opt/public|/home|/home/root|/tmp|/data) say "건너뜀: $d"; continue;; esac
    if [ "${PURGE:-0}" = 1 ] || [ ! -d "$d/backups" ]; then
        rm -rf "$d"; say "키트 폴더 삭제: $d"
    else
        find "$d" -mindepth 1 -maxdepth 1 ! -name backups -exec rm -rf {} +
        say "키트 폴더 정리: $d (backups/ 는 남김)"
    fi
done
if [ "${PURGE:-0}" = 1 ]; then
    rm -rf /var/opt/public/mgu_custom_backup /var/opt/public/mgu_reset_backup
    for d in /var/opt/mgu-custom-apps*; do [ -d "$d/backups" ] && rm -rf "$d"; done
    say "키트 백업 삭제"
fi
if [ $STOPPED = 1 ]; then say "앱 플랫폼 시작"; systemctl start oapcontroller.service; fi
rm -rf /tmp/mgu-reset
exit $rc
'''

RESTART_CMD = 'sync; /usr/bin/nsm_control --requestRestart 7 --normal 2>&1 || reboot'


def scan(opts, show=True):
    code, out = run_sh(opts, SCAN_SH, capture=True)
    info = {'HMI': '?', 'STORE': 'no', 'KITDIR': [], 'KITHOOK': [], 'KITRENDER': [], 'KITBACKUP': [], 'APP': []}
    for line in out.splitlines():
        k, _, v = line.partition('=')
        if k in info:
            if isinstance(info[k], list):
                info[k].append(v)
            else:
                info[k] = v
    if show:
        say('')
        say('== %s %s:%s' % (info['HMI'], opts.host, opts.port))
        say('MGU Store            : %s' % ('설치됨 (/var/opt/mgu-deploy)' if info['STORE'] == 'yes' else '없음'))
        say('직접 올린 키트 폴더  : %s' % (', '.join(info['KITDIR']) or '없음'))
        say('키트 hook            : %s' % (', '.join(info['KITHOOK']) or '없음'))
        say('renderer/inputgate   : %s' % (', '.join(info['KITRENDER']) or '없음'))
        say('키트 백업            : %s' % (', '.join(info['KITBACKUP']) or '없음'))
        if info['APP']:
            say('사용자 설치 앱 (Store 또는 직접):')
            for a in info['APP']:
                u, app, ver = (a.split(' ') + ['', '', ''])[:3]
                say('    %-6s %-28s %s' % (u, app, ver))
        else:
            say('사용자 설치 앱       : 없음')
        say('')
    return info


def kit_left(info):
    return bool(info['KITDIR'] or info['KITHOOK'] or info['KITRENDER'] or info['APP'])


# ---------------------------------------------------------------- mgu-install (MGU Store 공식 설치기)

def installer_name():
    sysname = platform.system()
    os_ = {'Windows': 'windows', 'Darwin': 'macos', 'Linux': 'linux'}.get(sysname)
    m = platform.machine().lower()
    cpu = 'arm64' if m in ('arm64', 'aarch64') else 'x64' if m in ('x86_64', 'amd64') else None
    if not os_ or not cpu:
        return None
    return 'mgu-install-%s-%s%s' % (os_, cpu, '.exe' if os_ == 'windows' else '')


def node_ok():
    node = shutil.which('node')
    if not node:
        return None
    try:
        v = subprocess.run([node, '--version'], capture_output=True, text=True).stdout.strip()
        return node if int(v.lstrip('v').split('.')[0]) >= 18 else None
    except (OSError, ValueError):
        return None


def installer_cmd(opts):
    """받아둔 실행 파일 → 받아둔 mgu-install.js(Node 18+) → 그 자리에서 내려받기."""
    d = Path(opts.dir)
    name = installer_name()
    if name and (d / name).is_file():
        return [str(d / name)]
    node = node_ok()
    if node and (d / 'mgu-install.js').is_file():
        return [node, str(d / 'mgu-install.js')]
    if getattr(opts, '_fetched', False):
        fail('이 PC에서 쓸 수 있는 설치기가 없습니다: %s 실행 파일이 없고 Node.js 18+도 없습니다.' % (name or '이 OS용'))
    say('받아둔 설치기가 없어 지금 내려받습니다 (인터넷 필요).')
    get_installer(d)
    opts._fetched = True
    return installer_cmd(opts)


def http_get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'mgu-reset'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def get_installer(d):
    d.mkdir(parents=True, exist_ok=True)
    name = installer_name()
    ok = False
    if name:
        try:
            sums = http_get(INSTALLER_BASE + '/SHA256SUMS').decode()
            want = None
            for line in sums.splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1].lstrip('*') == name + '.gz':
                    want = parts[0]
            if want:
                say('  %s.gz 받는 중...' % name)
                gz = http_get('%s/%s.gz' % (INSTALLER_BASE, name))
                got = hashlib.sha256(gz).hexdigest()
                if got != want:
                    fail('%s.gz 의 sha256이 SHA256SUMS와 다릅니다 (잠시 후 다시 시도)' % name)
                (d / 'SHA256SUMS').write_text(sums)
                exe = d / name
                exe.write_bytes(gzip.decompress(gz))
                exe.chmod(0o755)
                ok = True
        except OSError as e:
            say('  실행 파일을 받지 못함: %s' % e)
    try:
        (d / 'mgu-install.js').write_bytes(http_get(INSTALLER_JS))
        ok = True
    except OSError as e:
        say('  mgu-install.js 를 받지 못함: %s' % e)
    if not ok:
        fail('MGU Store 설치기를 받지 못했습니다. 인터넷 연결을 확인하세요.')


def ssh_passthrough(opts):
    a = ['--identity', opts.identity, '--host', opts.host, '--port', str(opts.port), '--user', opts.user]
    if opts.bind:
        a += ['--ssh-opt', 'BindAddress=' + opts.bind]
    return a


def store_repo_dir(opts):
    p = Path(opts.dir) / 'mgu-repo' / 'mgu-store'
    return p if (p / 'catalog.json').is_file() else None


# ---------------------------------------------------------------- 명령

def cmd_download(opts):
    d = Path(opts.dir)
    say('MGU Store를 %s 에 받습니다.' % d)
    get_installer(d)
    rc = subprocess.run(installer_cmd(opts) + ['usb-repo', str(d), 'github:' + STORE_REPO]).returncode
    if rc != 0 or not store_repo_dir(opts):
        fail('MGU Store 카탈로그를 받지 못했습니다 (usb-repo 종료 코드 %s).' % rc)
    (d / 'downloaded.json').write_text(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'repo': STORE_REPO}, ensure_ascii=False))
    say('')
    say('받기 완료: %s' % store_repo_dir(opts))
    say('이 폴더를 USB에 복사하면 차에서 Store의 USB 페이지로도 쓸 수 있습니다.')
    return 0


def cmd_find(opts):
    check_key(opts)
    find_unit(opts)
    return 0


def cmd_scan(opts):
    check_key(opts)
    find_unit(opts)
    scan(opts)
    return 0


def offer_reboot(opts):
    if opts.no_reboot:
        say('헤드유닛을 재시작해야 남은 타일과 inputgate가 사라집니다 (나중에 직접 재시작하세요).')
        return
    if ask('헤드유닛을 지금 재시작할까요? (화면이 1~2분 꺼짐)', opts):
        ssh(opts, RESTART_CMD)
        say('재시작 요청을 보냈습니다.')


def cmd_clean(opts):
    check_key(opts)
    find_unit(opts)
    info = scan(opts)
    if info['STORE'] != 'yes' and not kit_left(info) and not (opts.purge_backups and info['KITBACKUP']):
        say('지울 것이 없습니다: MGU Store도, 직접 올린 앱도 없습니다.')
        return 0
    say('삭제할 것: ' + ', '.join(x for x in [
        'MGU Store와 Store로 설치한 모든 앱/툴' if info['STORE'] == 'yes' else '',
        '직접 올린 앱/키트' if kit_left(info) else '',
        '키트 백업' if opts.purge_backups and info['KITBACKUP'] else ''] if x))
    say('BMW 순정 앱은 건드리지 않습니다. 차는 주차 상태, 안정적인 전원(시동 또는 충전기)이어야 합니다.')
    if not ask('전부 삭제할까요?', opts):
        say('아무것도 지우지 않았습니다.')
        return 0

    # ① MGU Store (공식 uninstall: Store로 설치한 앱/툴, app manager 패치, fallback, 소스/토큰, deploy tool)
    if info['STORE'] == 'yes':
        say('\n[1/2] MGU Store 삭제 (공식 설치기 uninstall)')
        cmd = installer_cmd(opts) + ['uninstall', '--yes', '--no-restart-prompt'] + ssh_passthrough(opts)
        repo = store_repo_dir(opts)
        if repo:
            cmd += ['--from', str(repo)]
        rc = subprocess.run(cmd).returncode
        info = scan(opts, show=False)
        if info['STORE'] == 'yes':
            say('\nMGU Store가 헤드유닛 재시작 후에 마저 지워집니다 (종료 코드 %s).' % rc)
            say('재시작 후 같은 명령을 다시 실행하면 직접 올린 앱까지 이어서 지웁니다.')
            offer_reboot(opts)
            return 1
    else:
        say('\n[1/2] MGU Store 없음 - 건너뜀')

    # ② 직접 올린 키트와 앱
    if kit_left(info) or (opts.purge_backups and info['KITBACKUP']):
        say('\n[2/2] 직접 올린 앱/키트 삭제')
        tool = HERE.parent / 'mgu-app-install.sh'
        if not tool.is_file():
            tool = HERE / 'mgu-app-install.sh'
        if not tool.is_file():
            fail('mgu-app-install.sh 가 없습니다 (deploy/ 폴더 또는 이 스크립트 옆에 두세요).')
        data = tool.read_bytes().replace(b'\r\n', b'\n')   # Windows 체크아웃의 CRLF 제거
        ssh(opts, 'mkdir -p %s && cat > %s/mgu-app-install.sh' % (REMOTE_TMP, REMOTE_TMP), data)
        rc, _ = run_sh(opts, KIT_CLEAN_SH, env={'KITDIRS': "'%s'" % ' '.join(info['KITDIR']),
                                                'PURGE': '1' if opts.purge_backups else '0'})
        if rc == 3:
            fail('MGU Store가 아직 있어 직접 올린 앱은 지우지 않았습니다.')
        if rc != 0:
            say('일부 단계가 실패했습니다 (위 메시지 참고).')
    else:
        say('\n[2/2] 직접 올린 앱/키트 없음 - 건너뜀')

    info = scan(opts)
    left = info['STORE'] == 'yes' or kit_left(info)
    say('결과: ' + ('남은 것이 있습니다 (위 목록). 재시작 후 다시 실행해 보세요.' if left else '모두 삭제했습니다.'))
    offer_reboot(opts)
    return 1 if left else 0


def cmd_install(opts):
    check_key(opts)
    find_unit(opts)
    cmd = installer_cmd(opts) + ['first-install'] + ssh_passthrough(opts)
    repo = store_repo_dir(opts)
    if repo:
        say('받아둔 MGU Store로 설치: %s' % repo)
        cmd += ['--from', str(repo)]
    else:
        say('받아둔 MGU Store가 없어 GitHub에서 설치합니다 (PC에 인터넷 필요). 미리 받으려면: download')
    if opts.yes or opts.no_reboot:
        cmd += ['--no-restart-prompt']
    rc = subprocess.run(cmd).returncode
    if rc == 0 and opts.yes:
        offer_reboot(opts)         # --yes: 설치기가 묻지 않으므로 여기서 재시작 (--no-reboot이면 안내만)
    return rc


def cmd_reinstall(opts):
    rc = cmd_clean_for_reinstall(opts)
    if rc != 0:
        return rc
    say('\n=== MGU Store 설치 ===')
    return cmd_install(opts)


def cmd_clean_for_reinstall(opts):
    no_reboot = opts.no_reboot
    opts.no_reboot = True          # 설치가 끝난 뒤 한 번만 재시작
    rc = cmd_clean(opts)
    opts.no_reboot = no_reboot
    return rc


def main():
    p = argparse.ArgumentParser(description='MGU Store 재설치 도구', formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__.split('\n', 2)[2])
    p.add_argument('command', choices=['find', 'scan', 'download', 'clean', 'install', 'reinstall'])
    p.add_argument('-i', '--identity')
    p.add_argument('--host')
    p.add_argument('--port', type=int, default=22)
    p.add_argument('--user', default='root')
    p.add_argument('--dir', default=str(HERE / 'mgu-offline'))
    p.add_argument('--yes', action='store_true')
    p.add_argument('--purge-backups', action='store_true')
    p.add_argument('--no-reboot', action='store_true')
    opts = p.parse_args()
    opts.bind = None
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass
    fn = {'find': cmd_find, 'scan': cmd_scan, 'download': cmd_download, 'clean': cmd_clean,
          'install': cmd_install, 'reinstall': cmd_reinstall}[opts.command]
    try:
        sys.exit(fn(opts))
    except KeyboardInterrupt:
        fail('중단됨. 같은 명령을 다시 실행하면 이어서 진행합니다.', 130)


if __name__ == '__main__':
    main()
