# appsKOR · MGU Store 한국어 앱

![BMW Coding Study Cafe](https://raw.githubusercontent.com/jaimeen77-cmyk/apps/main/screenshots/banner.png)

**제작: 잼님**

| | |
|---|---|
| 다운로드 (GitHub) | **[github.com/jaimeen77-cmyk/appsKOR](https://github.com/jaimeen77-cmyk/appsKOR)** |
| MGU Store 소스 | 저장소 **`jaimeen77-cmyk/appsKOR`** · 브랜치 **`main`** |
| 계기판 레드라인 소스 | **`jaimeen77-cmyk/apps`** · 브랜치 **`main`** ([apps](https://github.com/jaimeen77-cmyk/apps) · [설치·사용 설명서](https://github.com/jaimeen77-cmyk/apps/blob/main/docs/CLUSTER-REDLINE.ko.md)) |
| 네이버 블로그 | **[blog.naver.com/jaimeen77](https://blog.naver.com/jaimeen77)** |

## 빠른 설치

1. 차량에서 **MGU Store → Settings → 소스 추가** 를 엽니다.
2. 저장소 **`jaimeen77-cmyk/appsKOR`**, 브랜치 **`main`** 을 입력하고 **새로고침** 합니다.
3. 이름에 **(한국어)** 가 붙은 앱을 골라 **Install** 합니다. 필요한 도구 설치 안내가 나오면 따릅니다.

---

## 한국어 앱 화면

실제 앱 화면 코드에 데모 데이터를 넣어 만든 미리보기입니다. 화면 속 수치는 차량 측정값이 아닙니다.

| M 차량 정보 | 실시간 정보 |
|---|---|
| ![M 차량 정보](docs/screens-ko/car_vitals.png) | ![실시간 정보](docs/screens-ko/live_data.png) |
| eDrive | G 센서 |
| ![eDrive](docs/screens-ko/edrive.png) | ![G 센서](docs/screens-ko/gforce.png) |
| 레드라인 | 엔진 예열 |
| ![레드라인](docs/screens-ko/redline.png) | ![엔진 예열](docs/screens-ko/warmup.png) |
| 가속 타이머 | 제동 테스트 |
| ![가속 타이머](docs/screens-ko/draggy.png) | ![제동 테스트](docs/screens-ko/brake_test.png) |
| 가상 다이노 | 고장 진단 |
| ![가상 다이노](docs/screens-ko/dyno.png) | ![고장 진단](docs/screens-ko/dtc_scanner.png) |
| 정비 정보 | 변속기 정보 |
| ![정비 정보](docs/screens-ko/service.png) | ![변속기 정보](docs/screens-ko/zf8hp.png) |
| 엔진 설정 | 앰비언트 설정 |
| ![엔진 설정](docs/screens-ko/live_adjustments.png) | ![앰비언트 설정](docs/screens-ko/ambient_config.png) |

---

이 저장소는 `jaimeen77-cmyk/appsKOR_fork`(원본 `cauliflowermossgrape/idrive7-apps`의 포크)의 앱 15개를 한국어로 빌드해 한 소스에서 제공합니다. 앱 버전은 원본과 같습니다.

- 저장소: `jaimeen77-cmyk/appsKOR`
- 브랜치: `main`
- MGU Store에서 소스 추가 → 위 저장소 입력 → 새로고침 → 이름에 **(한국어)**가 붙은 앱 설치
- 기존 소스로 등록했다면 소스를 새로고침하세요. 동일 ID의 기존 앱이 있으면 Store의 업데이트/교체 또는 별도 ID 설치 기능을 사용합니다.

원본(`appsKOR_fork`)과 같은 방식으로 **차에서 빌드합니다.** Store가 그 차량에서 만든 BMW SDK(`oap-sdk`)를 넣어 주면, `tools/build-korean.py`가 원본 `kit/tools/build.py`로 앱을 한국어로 빌드합니다. 이때 SDK가 패키지에 들어가고, SOME/IP 인터페이스가 그 차량(iDrive 7·8)에 맞춰집니다. Doom은 원본처럼 이때 Freedoom 데이터를 내려받습니다. 이 저장소에는 BMW SDK가 들어 있지 않습니다.

필요한 렌더러와 컨트롤러 도구는 Store가 의존성으로 확인합니다. 앱의 차량 신호·설정 기본값·동작은 원본 그대로 유지합니다.

**iDrive 7·8:** 앱 15개는 원본처럼 iDrive 7과 iDrive 8에 모두 설치됩니다. 설치 패키지(`package.json`)와 Store 목록의 `mguHmi`가 원본 `apps/<id>/app.json`을 따릅니다.

`needs mgu-inputgate 1.1.0 or newer, which no source has`가 나오면, 차량에 다른 소스에서 받은 오래된 컨트롤러 연결 도구가 설치되어 있는 경우입니다(iDrive 7·8 공통). Store는 설치된 도구를 처음 받은 소스에서만 업데이트합니다. 그 소스를 새로고침해 업데이트하거나, Store에서 **iDrive 컨트롤러 연결 (mgu-inputgate)** 을 제거한 뒤 앱을 다시 설치하세요.

| 한국어 앱 | 스토어 버전 |
|---|---|
| 앰비언트 설정 (한국어) | 2.8.15 |
| 제동 테스트 (한국어) | 1.5.34 |
| M 차량 정보 (한국어) | 2.28.8 |
| Doom (한국어) | 1.7.33 |
| 가속 타이머 (한국어) | 2.7.15 |
| 고장 진단 (한국어) | 2.15.10 |
| 가상 다이노 (한국어) | 1.6.15 |
| eDrive (한국어) | 2.11.24 |
| G 센서 (한국어) | 1.7.8 |
| 엔진 설정 (한국어) | 0.9.26 |
| 실시간 정보 (한국어) | 1.2.19 |
| 레드라인 (한국어) | 2.1.18 |
| 정비 정보 (한국어) | 1.7.9 |
| 엔진 예열 (한국어) | 1.12.13 |
| 변속기 정보 (한국어) | 1.5.21 |

스토어가 요구하는 `x.y.z` 버전 형식을 사용합니다. 컴파일 원본의 `-ko.2` 정보는 앱별 `store/korean/<id>/layer.json`에 기록되어 있으며 설치 파일의 언어는 한국어로 고정됩니다.

이 저장소의 `레드라인`은 원본 프로젝트의 앱입니다. 별도로 개발한 `계기판 레드라인(cluster_redline)`은 [jaimeen77-cmyk/apps](https://github.com/jaimeen77-cmyk/apps)에서 배포합니다.

현재 한국어 번역은 3,612개입니다. 차량/진단기에서 직접 받은 고유명·원본 고장 설명 등은 원래 언어로 나올 수 있습니다.

유지보수·재생성 방법: [한국어 Store 패키지 안내](docs/KOREAN-STORE.md).

---

# MGU Custom Apps 한국어판

원본: https://github.com/cauliflowermossgrape/idrive7-apps


[검증 기록](#검증-기록)

## 설치 방법: A, B, C

| | 대상 | 업데이트 | E-Sys 코딩 필요 |
|---|---|---|---|
| **A. [iDrive 7 앱 설치 대행](https://idriveapps.com/)** (iDriveApps.com) | 누구나: 코딩 불필요 | 자동 (MGU Store 통해) | 없음 |
| **B. [MGU Store](https://github.com/robertnisipeanu/mgu-store)** (추천) | root SSH 접근이 있는 고급 사용자 | 자동 | 루팅 과정에서 |
| **C. 직접 빌드·배포** | 개발자 | 수동: 다시 빌드해서 전송 | 루팅 과정에서 |

**A.** root 권한, SSH, 빌드가 익숙하지 않다면 [iDrive 7 앱 설치 대행](https://idriveapps.com/): BMW iDrive 7용 커스텀 앱, iDriveApps 제공. 코딩이나 컴퓨터 경험이 필요 없습니다. iDriveApps가 BMW 헤드유닛에 MGU Store를 설치해 주며, 그 뒤로는 차량 화면에서 직접 앱을 설치·업데이트·삭제하고 업데이트는 자동으로 됩니다.

**B.** [MGU Store](https://github.com/robertnisipeanu/mgu-store)는 헤드유닛용 앱스토어입니다. 이 저장소가 기본 소스 중 하나라서 여기 있는 모든 앱이 들어 있고 **자동으로 최신 상태로 유지**되므로 추천하는 방법입니다. 헤드유닛의 root SSH 접근과 root 개인 키([idrive7-8-ssh-root](https://github.com/cauliflowermossgrape/idrive7-8-ssh-root) 같은 도구로 설정), 차량에 연결된 컴퓨터가 필요합니다. 설치 명령은 [MGU Store README](https://github.com/robertnisipeanu/mgu-store#install)에 있습니다.

**C.** PC에서 직접 빌드해 SSH로 차량에 보냅니다. 이 문서의 아래 내용과 [영문 README](README.md#3-option-c-step-by-step)를 참고하세요.

## 포함된 작업

- Redline, Service, M Vitals, eDrive, Live Data, G-Force, Warm-Up, Virtual Dyno,
  Brake Test, Drag Timer, Fault Scanner, Engine Config, Transmission Config,
  Doom의 공통 설정 및 앱 표시 문구 번역.
- `kit/runtime/locales/ko.tsv`와 `ko.json`: 한국어 사전 2,574개 항목.
- Noto Sans CJK KR 기반 한글 글꼴. 번역에 쓰인 모든 글자, KS X 1001의 완성형
  한글 2,350자, 호환 자모, 숫자·단위·기호를 하나의 공용 아틀라스에 포함.
- 한국어가 들어 있는 문장을 한글 글꼴로 그리도록 공통 런타임 수정.
- Service의 한국어 정비 명칭·힌트 표시와 `2027년 9월`, `2027년 9월 15일`
  날짜 해석. 상세 화면에 `10개월 후`, `1개월 초과`, `이번 달` 표시.
- 차량 신호 이름, 제어 명령, 설정 키와 기본값은 원본과 동일.

저장소 소스는 차량에 설치하는 `.mgu` 파일이 아닙니다. SDK 없이 만든
`--preview-only` 출력도 PC 미리보기 전용이며 차량 설치 파일을 만들지 않습니다.

## 설치 파일 만들기

한국어 언어 태그는 `ko`, `ko-kr`, `ko-KR`, `ko_KR`를 지원합니다. 모두 같은 한국어
사전을 사용하고, 출력 패키지 이름과 미리보기 시작 로그에는 `ko`로 표시됩니다.
`--language`는 **빌드 명령**에 지정하세요. `preview.js`는 빌드된 언어를 그대로 읽습니다.

Python 3와 Node.js 14 이상이 필요합니다. 기존 프로젝트에 이미 필요한 도구입니다.
생성된 글꼴이 들어 있으므로 일반 빌드에 Pillow나 별도 글꼴 다운로드는 필요 없습니다.

1. 이 폴더에 소유 차량에서 추출한 SDK를 넣습니다.

   ```text
   idrive7-apps/
     oap-sdk/
       index.js
       package.json
     apps/
     kit/
   ```

2. 이 폴더에서 아래 명령을 실행합니다. macOS/Linux에서 `python`이 없으면
   `python3`를 사용하세요.

   ```sh
   python kit/tools/build.py --language ko redline service
   ```

   생성 파일:

   ```text
   dist/redline@1.12.0-ko.1.mgu
   dist/service@1.4.21-ko.1.mgu
   ```

3. 설치 도구·렌더러까지 들어 있는 Redline + Service 키트는 아래 명령으로 만듭니다.

   ```sh
   python kit/tools/make_kit.py --language ko redline service
   ```

   결과: `dist/mgu-custom-apps-ko.tar.gz`, `dist/mgu-custom-apps-ko/`.

다른 앱도 원본 ID를 뒤에 적으면 됩니다. 예:

```sh
python kit/tools/make_kit.py --language ko redline service car_vitals edrive warmup gforce
```

앱 이름을 생략하면 전체 15개 앱을 한국어로 빌드합니다.
```sh
python kit/tools/make_kit.py --language ko
```

Doom은 첫 빌드에 Freedoom 게임
데이터를 다운로드하므로 인터넷 연결이 필요합니다. 차량 설치·제거 방법과 요구되는
MGU 접근 환경은 원본 [README](README.md)와 [배포 안내](deploy/car/README.txt)를 따릅니다.
이 수정본은 실차에서 검증 되었습니다.

배포 체크
```sh
powershell.exe -ExecutionPolicy bypass -File push-to-car.ps1 check -key "key" -ip "ip" -kit mgu-custom-apps-ko.tar.gz
```

인스톨
```sh
powershell.exe -ExecutionPolicy bypass -File push-to-car.ps1 install -key "key" -ip "ip" -kit mgu-custom-apps-ko.tar.gz
```

## SDK가 없을 때 미리보기

**한국어 미리보기:** 먼저 `--language ko`로 빌드하세요. `preview.js`는 빌드된 앱의
언어를 사용합니다. 기본 빌드를 다시 실행하면 `dist/<id>`가 영문으로 바뀝니다.
`ko-kr`, `ko-KR`, `ko_KR`도 `ko`와 같은 한국어 빌드 태그로 지원합니다.
Windows에서는 `python3` 대신 `python`을 사용하세요.

```sh
python3 kit/tools/build.py --language ko --preview-only redline service car_vitals
node kit/tools/preview.js dist/redline preview/ko/redline render --set renderer=software
node kit/tools/preview.js dist/service preview/ko/service render --set renderer=software
node kit/tools/preview.js dist/car_vitals preview/ko/car_vitals render --set renderer=software
```

위 명령은 SDK 없이 화면만 확인합니다. 설치용 `.mgu`를 만들 때는 소유 차량의 SDK를
준비하고 `--preview-only`를 제외하세요.

`preview.js`는 `dist/<앱>/source/javascript/kit/locale.json`에 기록된 빌드 언어로
화면을 그립니다. 한국어 사전이 소스에 있는 것만으로 영문 빌드가 한국어로 바뀌지는
않습니다. 위 빌드·미리보기 명령을 같은 소스 폴더에서 순서대로 실행하세요.

`preview/ko/` 아래에 PNG가 생성됩니다. 차량 연결 오류를 알리는 `preview` 로그는
이 모드의 정상 동작입니다. 표시된 수치와 정비 항목은 데모 데이터입니다.

미리보기 시작 시 `[preview] UI language: ko`가 표시되는지 확인하세요. `en`이면
미리보기 대상 폴더가 영문 빌드입니다. `--language ko` 빌드를 다시 실행하고 같은
앱 경로로 미리보기를 실행하세요. 예를 들어 Redline을 빌드했다면 `dist/redline`을
지정해야 합니다. 인수 없이 실행한 `preview.js`의 기본 대상은 `dist/car_vitals`입니다.
기본 빌드(`python kit/tools/build.py` 등)를 나중에 실행하면 같은 `dist` 폴더가
영문으로 다시 만들어집니다. 로그의 `preview`, `subscribing signals` 같은 개발용
문구는 번역 대상이 아니며 실제 한글 여부는 생성된 PNG에서 확인하세요.

## 검증

### 직접 검사

```sh
python kit/tools/test_ko.py
python kit/tools/test_zh.py
node kit/tools/test_service.js
```
### 사용자 실차 테스트 사진

<img width="4000" height="2252" alt="20261104_214724" src="https://github.com/user-attachments/assets/1c097e1a-8725-413d-b60f-bea7941bf4b5" />
<img width="4000" height="2252" alt="20261104_214713" src="https://github.com/user-attachments/assets/deff7beb-24c5-4786-860f-e58318633495" />
<img width="4000" height="2252" alt="20261104_214703" src="https://github.com/user-attachments/assets/1a7abda3-35b8-4f67-b2ff-5237556235d5" />
<img width="4000" height="2252" alt="20261104_214654" src="https://github.com/user-attachments/assets/bce7be58-ea11-49c1-9601-847cfc5f9b17" />
<img width="4000" height="2252" alt="20261104_214644" src="https://github.com/user-attachments/assets/5e4bd362-a13c-4575-a9b9-a0aedc21b624" />
<img width="4000" height="2252" alt="20261104_214631" src="https://github.com/user-attachments/assets/83f9fa8c-45f3-4e6c-877a-4515bee7da19" />
<img width="4000" height="2252" alt="20261104_214620" src="https://github.com/user-attachments/assets/bcc01384-1e53-4cc6-83df-3d2ce8430f4c" />
<img width="4000" height="2252" alt="20261104_214609" src="https://github.com/user-attachments/assets/ef3c166e-68a9-48da-b96f-0b331e9e9060" />
<img width="4000" height="2252" alt="20261104_214559" src="https://github.com/user-attachments/assets/d9d0252b-8e8d-41b4-8c5d-8d792cbe125f" />
<img width="4000" height="2252" alt="20261104_214540" src="https://github.com/user-attachments/assets/476994f0-bc2f-4179-befd-38db5509f2a9" />
<img width="4000" height="2252" alt="20261104_214530" src="https://github.com/user-attachments/assets/2d1b8991-6422-4b29-9080-62c4554f15f1" />
<img width="4000" height="2252" alt="20261104_214512" src="https://github.com/user-attachments/assets/2d8e07fa-d472-427c-8b5a-36a98b57de75" />
<img width="4000" height="2252" alt="20261104_214435" src="https://github.com/user-attachments/assets/e1e31b89-829f-4360-88b2-cc3d2dbf080b" />
<img width="4000" height="2252" alt="20261104_214410" src="https://github.com/user-attachments/assets/78db2b0d-d2d8-45ca-8e1d-724649fd8603" />
<img width="4000" height="2252" alt="20261104_214401" src="https://github.com/user-attachments/assets/216e2d29-6160-4427-8d1f-37092ea642f5" />
<img width="4000" height="2252" alt="20261104_221128" src="https://github.com/user-attachments/assets/a4a20777-4ce6-4206-9fac-1cf2a287dd6f" />
<img width="4000" height="2252" alt="20261104_214734" src="https://github.com/user-attachments/assets/e0b8972a-bc2b-4b31-a901-643d6cfbbbaa" />

위 사진은 실차 테스트 기록입니다.

## 남는 원문과 표시 한계

- 차량별 고장 코드 설명 전체 데이터베이스와 외부 SGBD 설명은 별도 자료이며,
  한국어 사전에 없는 설명은 원문으로 표시합니다. 고장 코드 자체는 유지합니다.
- Doom 게임 본문의 이미지·게임 데이터는 변경하지 않았습니다.
- 한글은 번역에 필요한 글자와 일반 한글 집합을 포함합니다. 모든 유니코드 한글
  11,172자나 옛한글을 포함하는 것은 아닙니다. 차량의 정비 명칭에 글꼴로 그릴 수
  없는 글자 또는 이미 깨진 `?`가 들어오면 원본 앱의 항목 ID 기반 대체 이름을
  한국어로 표시합니다. 표시할 수 없는 상세 힌트는 생략됩니다.
- 통화 선택지는 원본 그대로입니다. KRW 등 기능 추가는 이 번역에 포함하지 않았습니다.
- 실행 중 언어 변경 메뉴는 없습니다. 한국어 `.mgu`로 교체 설치하는 방식입니다.

## 번역·글꼴 수정

문구를 바꾸려면 `kit/runtime/locales/ko.tsv`를 편집한 뒤:

```sh
python kit/tools/sync_locales.py ko
python kit/tools/bake_korean.py /path/to/NotoSansCJK-Regular.ttc
python kit/tools/test_ko.py
```

글꼴 재생성에는 Pillow가 필요합니다. 기본 글꼴 경로는 Debian/Ubuntu의
`fonts-noto-cjk` 패키지 위치이며 TTC의 한국어 면은 인덱스 1입니다.
한글 아틀라스 상한은 1024 × 3072이며, 숫자 전용 글꼴은 기존 것을 유지합니다.
글꼴 출처·SHA-256은 생성 JSON에, OFL 라이선스는
`kit/localization/fonts/OFL-NotoSansKR.txt`에 포함되어 있습니다.



## 검증 기록

검증일: 2026-11-04

- 한국어 검사: 18개 앱의 메뉴·리소스 한도, 번역 2,574개와 글꼴 포함 범위,
  Service 한국어 날짜·정비 명칭·힌트·깨진 값 대체, 단위·단복수 처리 검사.
- M Vitals와 Redline의 `Rev scale up to`를 `회전수 눈금 최댓값`으로 번역.
  설정 키 `rpmScale`, 숫자 선택값과 기본값은 원본 그대로 유지.
- 기존 언어 검사: 영어·중국어·러시아어의 45개 레이아웃,
  HMI 문자열 표 1,485개와 동적 문자열 ID 검사.
- Service 기존 동작과 AA Cluster Companion의 지도 배율·카드 선택·적용·재시작 검사.
  AA 검사는 메모리 데모로 실행하고 제어 값이 번역되지 않는지도 확인.
- 소프트웨어 그리기와 GPU 명령 생성 경로의 한글 처리·글자 폭 검사.
- SDK 없이 `--preview-only`로 한국어 화면을 생성하며 설치용 파일로 포장하지 않음.
