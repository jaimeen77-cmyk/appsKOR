# MGU Store 재설치 도구 (`deploy/mgu-reset`)

PC에서 실행합니다. **root 개인키(id_rsa) 경로만 알려주면** 헤드유닛을 찾아서 아래를 모두 처리합니다.

| 명령 | 하는 일 | 차 연결 |
|---|---|---|
| `find` | 헤드유닛 IP 찾기 | 필요 |
| `scan` | 설치된 것 보기 (아무것도 바꾸지 않음) | 필요 |
| `download` | MGU Store를 PC(`mgu-offline/`)에 받아두기 | 불필요 (인터넷 필요) |
| `clean` | **전체 삭제**: MGU Store + Store로 설치한 앱/툴 + SSH로 직접 올린 키트와 그 앱 | 필요 |
| `install` | 받아둔 MGU Store로 설치 (받아둔 것이 없으면 GitHub에서) | 필요 |
| `reinstall` | `clean` 후 `install`, 마지막에 한 번만 재시작 | 필요 |

필요한 것: Python 3.8 이상, OpenSSH 클라이언트(Windows 10/11, macOS, Linux에 기본 포함). Node.js는 필요 없습니다.

## 사용 순서

```bat
:: Windows (집에서, 인터넷 있을 때)
deploy\mgu-reset\mgu-reset.cmd download

:: 차에서 (핫스팟 또는 ENET 연결 후)
deploy\mgu-reset\mgu-reset.cmd scan      -i C:\Users\me\.ssh\id_rsa
deploy\mgu-reset\mgu-reset.cmd reinstall -i C:\Users\me\.ssh\id_rsa
```

```sh
# macOS / Linux
deploy/mgu-reset/mgu-reset.sh download
deploy/mgu-reset/mgu-reset.sh reinstall -i ~/.ssh/id_rsa
```

옵션: `--host <주소>`/`--port <n>`(자동 검색 대신 직접 지정), `--yes`(질문 없이 진행, 끝나면 재시작),
`--no-reboot`(재시작하지 않음), `--purge-backups`(직접 올린 키트의 백업까지 삭제), `--dir <폴더>`(받아둔 폴더).

## 헤드유닛 찾기

1. 차량 Wi-Fi 핫스팟: `172.16.222.97:22`에서 SSH가 응답하면 그 주소를 씁니다.
2. ENET: PC의 `169.254.x.x` 인터페이스마다 게이트웨이를 찾고(UDP 6811 HSFZ 식별), 게이트웨이에
   헤드유닛(0x63) 주소를 묻습니다(TCP 6801, UDS `22 17 2A`, 읽기 전용, 진단 세션 변경 없음).
   찾은 주소는 `~/.cache/mgu-store/last_hu_enet_ip`에 저장합니다. 이 파일은 MGU Store 설치기와 같이 씁니다.

## `clean`이 지우는 순서

1. **MGU Store**: 공식 설치기의 `uninstall --yes`를 실행합니다. 받아둔 폴더가 있으면 `--from`을 붙여 인터넷 없이도 됩니다.
   Store로 설치한 앱/툴(다른 저장소 것 포함), app manager 패치, provisioning fallback, 소스·토큰, deploy tool을 지웁니다.
   Store가 "재시작 후 마저 삭제"를 요구하면 재시작을 묻고 멈춥니다. 재시작 후 **같은 명령을 다시 실행**하면 이어서 지웁니다.
2. **직접 올린 것**: Store가 없어진 뒤에만 실행합니다.
   - 대상: `push-to-car.sh`/USB로 복사한 키트(`/var/opt/mgu-custom-apps` 등). `/var/opt`, `/home/root`, `/tmp`, `/data`에서
     `deploy-car.sh`/`mgu-app-install.sh`를 찾습니다.
   - 남은 사용자 앱(키트 `app-spec.json`이 있거나 `custom_apps.json`에 있는 앱)을 이 저장소의 `deploy/mgu-app-install.sh uninstall`로 지웁니다.
   - `unpatch`로 MainApp hook을 끄고, `renderd-remove`로 renderer·페이지 템플릿·inputgate를 지웁니다.
   - 키트 폴더를 지웁니다. 백업(`backups/`, `/var/opt/public/mgu_custom_backup`)은 `--purge-backups`를 줄 때만 지웁니다.
     지우기 전 앱 목록 백업은 `/var/opt/public/mgu_reset_backup`에 남깁니다.
3. 결과를 다시 확인하고 **헤드유닛 재시작**을 묻습니다. 지운 앱의 타일과 inputgate는 재시작해야 사라집니다.

BMW 순정 앱(M Laptimer 등)은 건드리지 않습니다. 차는 주차하고, 시동을 걸거나 충전기를 연결해 전원을 안정적으로 유지하세요.

## Windows 키 권한

ssh가 `UNPROTECTED PRIVATE KEY FILE`로 거부하면 아래를 실행하세요.

```bat
icacls C:\Users\me\.ssh\id_rsa /inheritance:r /grant:r "%USERNAME%:R"
```

## 시험 상태

가짜 헤드유닛 파일 구조와 가짜 ssh로 `scan`·`clean`(Store 있음/없음, 재시작 필요, `--purge-backups`)·`install`·`reinstall`의
인자와 결과를 확인했습니다. HSFZ 응답 해석은 가짜 게이트웨이로 확인했습니다.
설치기 다운로드와 SHA256 검증은 실제로 확인했습니다.
**실차에서는 아직 시험하지 않았습니다.** 실제 `usb-repo` 다운로드와 Store `uninstall`/`first-install`도 아직 실행해 보지 않았습니다.
처음에는 `scan`으로 목록을 확인한 뒤 `clean`을 실행하세요.
