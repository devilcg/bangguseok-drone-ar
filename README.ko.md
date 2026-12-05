# 방구석 드론 AR 시뮬레이터 (bangguseok-drone-ar)

[English README](README.md)

실제 FPV 카메라 영상 위에 **가상 게이트**를 합성해서 **DJI 고글 안에서** 보며 비행 연습하는 MR(혼합현실) 시뮬레이터.
배경은 내 방 그대로, 게이트만 가상. 게이트를 사서 세울 필요도, 부딪혀서 부서질 것도 없다.

천안·아산 드론동호회 에어로러쉬FPV / 드론에듀패스 프로젝트.

**오픈소스(MIT)이고 누구나 개발에 참여할 수 있다.** 포크해서 코스를 추가하거나, 추적을 개선하거나, 다른 고글·수신기를 지원하고 풀 리퀘스트를 보내 주세요. 자세한 방법은 [English README의 Contributing](README.md#contributing).

## 지금 되는 것 (2026-12-06)

- **휴대폰 앱 버전**: [고글2 브리지 앱](https://github.com/devilcg/goggles2-android-bridge)에서 PC 없이 MR 게이트·레이스 모드 ([아래](#휴대폰-앱-버전-pc-없이-고글2로))

- 웹캠 영상 + ArUco 마커 기준 가상 게이트 합성, 통과 판정, 랩타임·베스트랩 (`mr_gates.py`)
- **코스 파일**(courses/*.json)과 **게이트 편집기**: 카메라로 바닥을 보며 게이트 놓기·돌리기·옮기기·높이기·저장
- **마커 여러 장**으로 넓은 공간 추적 (하나만 보여도 됨), 흔들림 필터, 잘못된 인식 거르기
- **카메라 보정 도구** (tools/calibrate.py, ChArUco) — 광각 FPV 카메라용
- 화면을 DJI Goggles 2로 전송해 **고글 안에서 MR 화면 확인 완료** (Intel Mac, macOS 26.5.2, Goggles 2 fw 01.11)
  - 전송: [shramko-goggles-link](https://github.com/AndriiShramko/shramko-goggles-link) PR #134의 Goggles 2 / Integra 경로 (Virtual Flight, 약 50 fps)
  - Goggles 3는 shramko-goggles-link 본체로 같은 화면을 보낼 수 있다

## 웹 버전 (설치 없이 바로)

**https://devilcg.github.io/bangguseok-drone-ar/** — 크롬·사파리·엣지에서 열기 (화면 글자는 영어)

- **카메라 시작 버튼 없음**: USB FPV 수신기를 꽂으면 자동으로 잡아서 켠다 (노트북 내장 카메라는 건너뜀, "노트북 카메라로 테스트" 버튼으로만 사용)
- 마커를 잠깐 놓쳐도(빠른 비행, 블러) 0.4초 동안 직전 속도로 위치를 예측
- **게이트 키트·게임 OSD·레이스 모드** (휴대폰 앱과 같은 화면): 링·체커 링·큐브·2단 더블·플래그·LED 게이트, 바닥 레이싱
  라인, 골드 랩타임·미니맵·랩 보드, **Mode**에서 연습 / 레이스 3랩·5랩(3·2·1 카운트다운, FALSE START, 결과 카드)
- 코스 선택, 게이트 편집(버튼·키보드), 내 코스 저장(브라우저), 코스 JSON 받기·열기
- **마커 인쇄**: 코스에 필요한 마커를 실제 크기(mm)로 인쇄 — 인쇄 창에서 100% 크기로. A4보다 큰 마커는 A4 여러 장으로 나눠 인쇄(붙여서 사용), 인쇄소용 PNG 받기도 가능
- **마커 크기 선택**(10~100cm): 아날로그 드론은 빨라서 50cm 이상 큰 마커가 필요하다
- calib.json(카메라 보정) 넣기, 화각·코스 배율 조절
- "고글용 전체화면" 후 shramko-goggles-link / bridge_goggles2.py 로 고글에 전송
- 파이썬 버전(mr_gates.py)과 같은 코스 파일·좌표계를 쓴다. 마커 인식은 [js-aruco2](https://github.com/damianofalcioni/js-aruco2)(MIT), 위치 계산·게이트·편집기는 `web/arcore.js`
- 테스트: `node web/test_arcore.js` (위치 추정, 흔들림 필터, 게이트 통과, 편집기)

## 휴대폰 앱 버전 (PC 없이 고글2로)

방구석 드론 AR이 **[고글2 안드로이드 브리지](https://github.com/devilcg/goggles2-android-bridge) 앱 안에** 들어갔다.
휴대폰에 아날로그 수신기와 DJI Goggles 2만 꽂으면 마커 인식, 게이트 합성, 고글 송출까지 폰 혼자 한다.
APK: [Releases](https://github.com/devilcg/goggles2-android-bridge/releases/latest).

<p align="center">
  <img src="docs/app-room-circuit-01-map.jpg" width="49%" alt="AERORUSH Room Circuit 01 코스 설계도">
  <img src="docs/app-room-circuit-01-fpv.jpg" width="49%" alt="출발 직전 고글 화면">
</p>
<p align="center"><sub>AERORUSH Room Circuit 01: 코스 설계도와 출발 직전 고글 화면 (디자인 시안 렌더링)</sub></p>

- **게이트 키트**: 폴 링(START), 체커 링, 큐브, 2단 더블(위로), 플래그(돌아서), 육각·사각 LED. 다음 게이트는 시안
  네온 + NEXT, 통과하면 초록. 바닥에 레이싱 라인 점선.
- **게임 스타일 OSD**: 골드 랩타임, BEST, 미니맵(내 드론 위치), 랩·게이트 알약, 출발 게이트 위 랩 보드, GO! / BEST LAP.
- **연습 / 레이스 모드**: 레이스(3·5랩)는 3·2·1 카운트다운, FALSE START, FINAL LAP, 결승 결과 카드.
- **코스**: 기본 코스 **AERORUSH Room Circuit 01**(15.4m, 게이트 7개, 20cm 마커 6장) + 이 저장소의 코스 22개.
  마커는 이 저장소에서 인쇄: 웹 버전 *Print markers*(그룹 "AERORUSH gate kit") 또는
  `python mr_gates.py --course courses/aerorush_room01.json --print-markers`.
- **웹 버전도 같은 게이트·OSD·레이스 모드**를 그린다 (아래는 웹 버전에서 합성 영상으로 실제 마커 인식을 돌린 화면).
- 코스 파일 형식은 같다. 게이트마다 `type`(ring, small, cube, double, flag, hex, square), `zc`, `size`, `take`와
  레이싱 라인 `line`이 더 있다. PC 버전(`mr_gates.py`)은 아직 이 값들을 무시하고 사각 프레임으로 그린다.

<p align="center">
  <img src="docs/web-gate-kit-practice.png" width="49%" alt="웹 버전 연습 모드: START 통과 직후 GO!">
  <img src="docs/web-gate-kit-race.png" width="49%" alt="웹 버전 레이스 모드: 카운트다운 중 FALSE START">
</p>
<p align="center">
  <img src="docs/web-kit-room.png" width="49%" alt="Room basic 코스, 게이트 키트">
  <img src="docs/web-kit-desk.png" width="49%" alt="Desk basic 코스, 작은 게이트 키트">
</p>

**코스 23개 전부 게이트 키트**: 첫 게이트는 폴 링 START, 공중 게이트는 육각·큐브·링·LED, 바닥 게이트는 큐브·체커 링·LED,
통과 구멍은 예전 사각 프레임과 같은 크기·위치(책상 코스는 게이트도 작게). 모든 코스에 레이싱 라인이 있고, 한 방향으로
가는 코스는 START 뒤로 돌아 들어와 랩이 끝난다.

<p align="center"><sub>웹 버전 실행 화면: 바닥의 마커를 실제로 인식해서 나온 게이트다 (연습 모드 START 통과 직후 / 레이스 카운트다운 중 FALSE START). 휴대폰 앱도 같은 기능이고, 드론 영상 위에 이 게이트가 나타난다.</sub></p>

## 코스 (22개)

![코스 전체 위에서 본 모습](docs/courses.png)

마젠타 = 바닥 게이트, 파랑 = 50cm 이하 공중, 노랑 = 그보다 높은 게이트, 흰 사각형 = 마커

| 장소 | 코스 | 난이도 | 게이트 | 설명 |
|---|---|---|---|---|
| 책상 | 책상 기본 | 입문 | 4 | 마커 0번(10cm)을 책상에 눕혀 두기. 앞으로 쭉 4개 |
| 책상 | 책상 슬라롬 | 초급 | 6 | 좌우로 흔들며 6개. 마커 0번을 책상에 눕혀서 |
| 책상 | 책상 8자 | 중급 | 12 | 마커를 가운데 두고 8자로 한 바퀴 |
| 책상 | 책상 계단 | 중급 | 6 | 게이트가 한 칸씩 높아진다. 카메라를 들어 올리며 통과 |
| 책상 | 책상 나선 | 상급 | 8 | 마커를 중심으로 바깥으로 도는 나선 |
| 책상 | 책상 터널 | 초급 | 5 | 가까이 붙은 게이트 5개를 일직선으로 쭉 |
| 세운 마커 | 세운 마커 기본 | 입문 | 3 | 마커 0번(10cm)을 세워서 (폰 화면, 벽, 모니터). 게이트는 카메라 쪽에 선다 |
| 세운 마커 | 세운 마커 지그재그 | 초급 | 5 | 마커를 향해 지그재그로 다가가기 |
| 세운 마커 | 세운 마커 사다리 | 중급 | 6 | 마커 쪽으로 다가가며 높이가 오르내린다 |
| 방 | 방 기본 | 입문 | 4 | 20cm 마커 4장을 바닥에 1.5m 간격 사각형으로 (0 출발, 1 오른쪽, 2 앞, 3 오른쪽 앞) |
| 방 | 방 타원 레이스 | 초급 | 8 | 마커 사각형 바깥을 타원으로 도는 레이스 트랙 |
| 방 | 방 슬라롬 | 초급 | 6 | 앞으로 가며 좌우 슬라롬 6개 |
| 방 | 방 8자 | 중급 | 12 | 마커 사각형 위로 8자 비행 |
| 방 | 방 나선 상승 | 중급 | 12 | 사각형을 두 바퀴 돌며 점점 높아진다 |
| 방 | 방 다이브 | 상급 | 5 | 높은 게이트 다음 바로 바닥 게이트. 높낮이 연습 |
| 방 | 방 헤어핀 | 상급 | 7 | 앞으로 갔다가 180도 돌아오기를 두 번 |
| 방 | 방 시케인 | 중급 | 6 | 짧은 간격으로 꺾이는 S자 4연속 |
| 큰 마커 | Big oval | 입문 | 6 | 50cm 마커 6장을 2열 3줄, 1.2m 간격. 마커 둘레 쉬운 타원 |
| 큰 마커 | Big slalom | 초급 | 7 | 마커 줄을 따라 슬라롬 |
| 큰 마커 | Big sprint | 중급 | 8 | 긴 직선 + 넓은 게이트: 빠르게 날기 |
| 큰 마커 | Big figure-8 | 중급 | 10 | 마커 전체 위로 긴 8자 |
| 큰 마커 | Big dive | 상급 | 8 | 높은 게이트·낮은 게이트가 번갈아 나오는 타원 |

- 웹 화면의 코스 이름은 영어다 (예: 책상 기본 = Desk basic, 방 헤어핀 = Room hairpin).
- **아날로그 드론은 빨라서 작은 마커는 블러로 놓친다**: 큰 마커 코스(50cm 6장)를 쓰거나 "Printed marker size"를 크게. 수치와 부품: [docs/PARTS.ko.md](docs/PARTS.ko.md)
- 같은 마커 배치(책상 = 마커 0번 눕힘, 세운 마커 = 마커 0번 세움, 방 = 20cm 마커 4장, 큰 마커 = 50cm 6장)를 쓰는 코스끼리는 마커를 다시 놓을 필요 없이 바로 바꿔 탈 수 있다.
- 새 코스 만들기: 웹/파이썬 편집 모드에서 직접 놓거나, `tools/make_courses.py`에 경로를 추가하고 `python tools/make_courses.py && python tools/course_sheet.py` (겹침·통과 가능 여부 자동 검사)

### 큰 마커 코스 깔기 (빠른 아날로그 비행용)

1. 웹에서 Big 코스를 고르고 **Print markers (A4)** (50cm 마커 1장 = A4 6장, 점선대로 잘라 순서대로 붙이기) 또는
   **Marker images (PNG)**로 받아 인쇄소에 맡기기 (A1 또는 60×60cm 무광, A2는 작아서 안 됨).
2. 검은 사각형이 50cm인지 자로 확인하고 폼보드에 붙이기.
3. 바닥에 2열 3줄, 1.2m 간격으로 깔기: 0·1 앞줄, 2·3 가운데, 4·5 뒷줄.
4. 조명을 최대한 밝게 (블러 감소) 하고 비행. Big 코스 5개는 마커 배치가 같아서 바로 바꿔 탈 수 있다.

자세한 부품·가격·인식 거리 표: [docs/PARTS.ko.md](docs/PARTS.ko.md). 업데이트 후에도 예전 화면이 보이면 Cmd+Shift+R(Mac) / Ctrl+Shift+R로 새로고침.

## 테스트 기록

### 2026-12-04 웹캠 + 고글2 (성공)

![웹캠 MR 테스트: 폰 화면의 마커 위에 가상 게이트 합성](docs/test-2026-12-04-webcam.jpg)

| 항목 | 내용 |
|---|---|
| 장비 | Intel MacBook Pro 내장 웹캠, 폰 화면에 띄운 ArUco 마커 0번, DJI Goggles 2 (fw 01.11) |
| 결과 | 마커 인식(MARKER OK) 유지, 가상 게이트 4개가 마커를 따라 움직임, **고글2 안에서 MR 화면 정상 표시** |
| 전송 | bridge_goggles2.py, 약 47~52 fps, 끊김·멈춤 없음 |
| 발견 | 마커를 세워 들면 게이트가 위로 쌓여 보임 → `--wall` 모드 추가 |

하드웨어 다음 단계: [docs/HARDWARE.ko.md](docs/HARDWARE.ko.md) · 부품 리스트(가격·링크): [docs/PARTS.ko.md](docs/PARTS.ko.md)

## 구조

```
[카메라]                      [PC / Mac]                               [고글]
웹캠 (지금)          ─┐   ArUco 마커 → 카메라 위치·자세 (solvePnP)
5.8GHz USB 수신기    ─┼─▶ 가상 게이트 렌더링 + 통과 판정 + HUD   ─▶  화면 전송
(아날로그 훕, 다음)  ─┘   1920x1080 전체화면 창                      Goggles 2: bridge_goggles2.py
                                                                      Goggles 3: shramko-goggles-link
```

## 실행

```bash
pip install opencv-contrib-python numpy
python mr_gates.py --print-markers                      # 코스에 필요한 마커 PNG (desk: 0번 10cm)
python mr_gates.py --fullscreen                          # 기본 코스 courses/desk.json (마커를 책상에 눕혀서)
python mr_gates.py --course courses/desk_wall.json       # 마커를 세워서 (폰을 들거나 벽에 붙여서)
python mr_gates.py --course courses/room.json --print-markers   # 방 코스: 20cm 마커 4장
python mr_gates.py --course courses/big_sprint.json --camera 1 --fullscreen   # 큰 마커 코스: 50cm 6장
python mr_gates.py --course courses/aerorush_room01.json --print-markers   # AERORUSH Room Circuit 01 마커 6장(20cm); 게이트 키트는 고글 브리지 앱에서
python mr_gates.py --marker-cm 50 --print-markers        # 어떤 코스든 마커를 50cm로
```

다른 터미널에서 고글로 전송 (Goggles 2, shramko-goggles-link 폴더에서):
```bash
python orchestrator/bridge_goggles2.py     # 고글에서 More > DJI Virtual Flight
```

옵션: `--camera 1` (USB FPV 수신기), `--calib calib.json` (광각 FPV 카메라 보정), `--scale 2` (코스 키우기, 마커 크기는 그대로), `--hfov 70` (보정 없을 때 화각), `--marker-cm 50` (인쇄한 마커 크기, 마커 1장 코스는 게이트도 같이 커짐), `--edit` (편집 모드로 시작).

### 플레이 키
q 종료 · r 랩 다시 · f 전체화면 · e 편집 모드

### 게이트 만들기 (편집 모드, `e`)
카메라로 바닥을 보면서 게이트를 놓는다.

| 키 | 동작 |
|---|---|
| g | 카메라 화면 가운데가 바닥과 만나는 곳에 게이트 추가 (카메라를 향하게) |
| n | 다음 게이트 선택 (선택된 게이트는 파란색) |
| [ ] | 15도씩 회전 |
| i k j l | 앞·뒤·왼쪽·오른쪽으로 5cm 이동 |
| u o | 높이 내리기·올리기 (공중 게이트) |
| - = | 작게·크게 |
| x | 삭제 |
| s | 코스 저장 (`--course` 파일, 없으면 courses/my_course.json) |

### 코스 파일 (courses/*.json)
```json
{
  "markers": [{"id": 0, "size": 0.20, "pos": [0, 0, 0], "plane": "floor", "yaw": 0}],
  "gates":   [{"pos": [0.75, 0.6], "yaw": 0, "w": 0.5, "h": 0.5, "z0": 0.2}]
}
```
- 단위 m. x 오른쪽, y 앞, z 위. `plane`: `floor`(눕힘) 또는 `wall`(세움, 카메라 쪽을 봄).
- 마커는 여러 장 넣을수록 넓은 공간에서 안정적이다. 보이는 마커 전부로 위치를 계산하고, 하나만 보여도 된다.
- 마커는 인쇄한 실제 크기(`size`)를 정확히 적고, 바닥에 놓은 위치를 줄자로 맞춘다.

### 카메라 보정 (FPV 광각 카메라)
```bash
python tools/calibrate.py --print-board      # charuco_board.png 를 A4로 인쇄, 한 칸 크기를 자로 재기
python tools/calibrate.py --camera 1 --square 0.035   # 여러 각도로 보여주고 space 12번 이상, c 로 저장
python mr_gates.py --camera 1 --calib calib.json
```

### 테스트 (웹캠 없이)
```bash
pip install pytest && python -m pytest -q tests
```
가상 카메라로 마커를 그려서 위치 추정(마커 1장·4장·세운 마커), 흔들림 필터, 게이트 통과, 편집·저장, 보정까지 확인한다.

![가상 카메라로 그린 방 코스: 마커 4장 인식, 공중 게이트](docs/synthetic-room.jpg)

## 로드맵

- [x] 웹캠 + 마커 1장 + 가상 게이트, 고글2 출력 (12/04)
- [x] 코스 파일, 마커 여러 장, 흔들림 필터, 게이트 편집기, 공중 게이트, 카메라 보정 도구 (12/05)
- [x] 웹 버전 (GitHub Pages, 설치 없이 브라우저에서) (12/05)
- [x] 코스 17개 (책상·세운 마커·방, 입문~상급), 가까운 게이트 잘림 없이 그리기 (12/05)
- [ ] **드론 영상 입력**: 아날로그 타이니훕 + 5.8GHz UVC 수신기 (웹은 꽂으면 자동 인식) → 장비·마커 크기: [docs/HARDWARE.ko.md](docs/HARDWARE.ko.md)
- [ ] 빠른 비행: 드론 자이로(ELRS 텔레메트리) 합치기
- [ ] 지연 측정 (카메라 → 고글 end-to-end)
- [x] **휴대폰 앱 버전**(고글2 브리지): 게이트 키트, 레이싱 라인, 게임 OSD·미니맵, 레이스 모드, Room Circuit 01 (12/06)
- [x] 웹 버전에도 게이트 키트·게임 OSD·레이스 모드 (12/06)
- [ ] 게임: 베스트랩 저장, 동호회 리더보드, 고스트
- [ ] 드론에듀패스 웹 시뮬레이터와 코스 공유

## 비슷한 프로젝트 (2026-12 조사)

| 프로젝트 | 방식 | 우리와 차이 |
|---|---|---|
| [Edgybees Drone Prix AR](https://www.dji.com/newsroom/news/edgybees-launches-the-first-augmented-reality-game-for-dji-drone-users) (2017) | DJI Mobile SDK, 폰 화면에 가상 장애물 | 팬텀/매빅용 폰 앱, FPV 고글 아님, 현재 사실상 중단 |
| [Parrot AR.Race 2](https://apps.apple.com/us/app/id547160291) | AR.Drone 2.0, 바닥 태그로 코스 | 장난감 드론 전용, 구형 |
| [Mixed Reality Drone Racing (Hackaday)](https://hackaday.io/project/186632) | Unity + ROS, 드론 위치추정으로 가상 게이트 | 연구용 커스텀 드론, 고글 출력 없음 |
| [Quadditch (Virginia Tech)](https://par.nsf.gov//servlets/purl/10389306) | AR/FPV 멀티플레이 게임 | 연구·교육용 |
| [Drone Sim XR](https://www.meta.com/experiences/drone-sim-xr/23919242984379524/), Liftoff XR, Sky Runner, DVR Simulator MR | Meta Quest 3 패스스루 | **가상 드론**을 내 방에서 날림 (실제 드론 아님) |
| saqoosha OVX (인스타 릴스) | 아날로그 FPV 프레임에서 게이트 코너 인식 | 자율비행 연구 데모 |

**우리 차별점**: 실제 드론 + **DJI 고글(Goggles 2/3) 안에서** MR + 저가 장비(웹캠/아날로그 수신기 + 노트북) + 한국 드론 교육(드론에듀패스, 동호회) 연계. 같은 조합의 공개 프로젝트는 찾지 못했다.
