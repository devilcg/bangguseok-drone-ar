# 방구석 드론 AR 시뮬레이터 (bangguseok-drone-ar)

실제 FPV 카메라 영상 위에 **가상 게이트**를 합성해서 **DJI 고글 안에서** 보며 비행 연습하는 MR(혼합현실) 시뮬레이터.
배경은 내 방 그대로, 게이트만 가상. 게이트를 사서 세울 필요도, 부딪혀서 부서질 것도 없다.

천안·아산 드론동호회 에어로러쉬FPV / 드론에듀패스 프로젝트.

## 지금 되는 것 (2026-12-04)

- 웹캠 영상 + ArUco 마커 기준 가상 게이트 4개 합성, 통과 판정, 랩타임 (`mr_gates.py`)
- 화면을 DJI Goggles 2로 전송해 **고글 안에서 MR 화면 확인 완료** (Intel Mac, macOS 26.5.2, Goggles 2 fw 01.11)
  - 전송: [shramko-goggles-link](https://github.com/AndriiShramko/shramko-goggles-link) PR #134의 Goggles 2 / Integra 경로 (Virtual Flight, 약 50 fps)
  - Goggles 3는 shramko-goggles-link 본체로 같은 화면을 보낼 수 있다

## 테스트 기록

### 2026-12-04 웹캠 + 고글2 (성공)

![웹캠 MR 테스트: 폰 화면의 마커 위에 가상 게이트 합성](docs/test-2026-12-04-webcam.jpg)

| 항목 | 내용 |
|---|---|
| 장비 | Intel MacBook Pro 내장 웹캠, 폰 화면에 띄운 ArUco 마커 0번, DJI Goggles 2 (fw 01.11) |
| 결과 | 마커 인식(MARKER OK) 유지, 가상 게이트 4개가 마커를 따라 움직임, **고글2 안에서 MR 화면 정상 표시** |
| 전송 | bridge_goggles2.py, 약 47~52 fps, 끊김·멈춤 없음 |
| 발견 | 마커를 세워 들면 게이트가 위로 쌓여 보임 → `--wall` 모드 추가 |

하드웨어 다음 단계: [docs/HARDWARE.md](docs/HARDWARE.md)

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
python mr_gates.py --print-marker      # marker_0.png 를 10cm로 인쇄 (폰 화면에 띄워도 됨)
python mr_gates.py --fullscreen        # 마커를 책상/바닥에 눕혀서
python mr_gates.py --wall --fullscreen # 마커를 세워서 (폰을 들거나 벽에 붙여서)
```

다른 터미널에서 고글로 전송 (Goggles 2, shramko-goggles-link 폴더에서):
```bash
python orchestrator/bridge_goggles2.py     # 고글에서 More > DJI Virtual Flight
```

옵션: `--camera 1` (USB FPV 수신기), `--marker-size 0.2` (인쇄 크기 m), `--scale 10` (방 크기 코스), `--hfov 70` (카메라 화각).
키: q 종료, r 랩 리셋, f 전체화면.

## 로드맵

1. **드론 영상 입력**: 아날로그 타이니훕 + 5.8GHz UVC 수신기 (`--camera 1`), 화각·렌즈 왜곡 보정(카메라 캘리브레이션). 장비 목록: [docs/HARDWARE.md](docs/HARDWARE.md)
2. **추적 안정화**: 바닥 마커 여러 개(마커 맵), 마커가 안 보일 때 보간, 게이트 흔들림 필터
3. **코스**: 코스 파일(JSON) 저장/불러오기, 코스 편집기, 드론에듀패스 웹 시뮬레이터와 코스 공유
4. **게임**: 체크포인트, 베스트랩, 기록 저장, 동호회 리더보드
5. **지연 측정**: 카메라 → 고글까지 end-to-end 지연 측정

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
