# 하드웨어 구성 (방구석 드론 AR 시뮬레이터)

[English](HARDWARE.md) · **부품 리스트(가격·링크): [PARTS.ko.md](PARTS.ko.md)**

2026-12 기준. 가격은 해외 쇼핑몰 표시가를 원화로 대충 바꾼 값(1달러 ≈ 1,450원)이라, 국내 판매가와 배송비는 다를 수 있다.

## 전체 흐름

```
 [아날로그 타이니훕]                    [노트북 / PC]                         [고글]
  카메라 → 5.8GHz VTX  ))) 전파 )))  USB 수신기(웹캠으로 잡힘)            DJI Goggles 2 / Integra
  ELRS 수신기  (((  ELRS 조종기          → mr_gates.py                  ──▶  (bridge_goggles2.py, USB)
                                          마커 인식 + 가상 게이트 합성        DJI Goggles 3
  바닥: ArUco 마커 (인쇄)                 1920x1080 전체화면                   (shramko-goggles-link, USB)
```

조종 신호(ELRS 2.4GHz)는 드론과 조종기만 직접 오가고, PC는 **영상만** 다룬다. PC가 멈춰도 조종은 끊기지 않는다.

## 1단계: 지금 바로 (웹캠 데모) — 추가 비용 0원

| 품목 | 비고 |
|---|---|
| 노트북 웹캠 | `--camera 0` |
| ArUco 마커 0번 | `python mr_gates.py --print-marker` → 10cm로 인쇄, 폰 화면에 띄워도 됨 |
| DJI Goggles 2 (보유) | USB-A to C 케이블, `bridge_goggles2.py` |

완료: 2026-12-04 고글2 안에서 MR 화면 확인.

## 2단계: 실제 드론 영상 (최소 구성)

| # | 품목 | 추천 모델 | 대략 가격 | 왜 이걸로 |
|---|---|---|---|---|
| 1 | 아날로그 타이니훕 (65mm, 1S, ELRS 내장) | BetaFPV Meteor65 Pro II / Air65 II, Happymodel Mobula6 2024 V3 | 15~20만원 | 실내 비행용, 가볍고 부딪혀도 안전. 아날로그라 USB 수신기로 바로 받음 |
| 2 | 5.8GHz UVC USB 수신기 | Eachine ROTG02 / Skydroid 150CH 듀얼안테나 UVC | 6~12만원 | PC·Mac에 꽂으면 **웹캠으로 인식** → `--camera 1` 로 바로 사용 |
| 3 | ELRS 조종기 | RadioMaster Pocket ELRS (홀 짐벌) | 8~12만원 | 휘프는 ELRS 수신기 내장. 가지고 있는 DJI 조종기 3은 아날로그 휘프와 바인딩 안 됨 |
| 4 | 1S 배터리 + 충전기 | 휘프 규격(BT2.0 / PH2.0) 300~450mAh 6~8개 + 1S 멀티 충전기 | 5~8만원 | 1팩 비행 2~4분이라 여러 개 필요 |
| 5 | 바닥 마커 | A4~A3로 인쇄한 ArUco 마커 여러 장 (폼보드에 붙이기) | 1만원 이하 | 비행장 크기에 맞춰 `--marker-size` 지정 |

합계 대략 **35~50만원**. 고글은 이미 있는 고글2를 사용.

### 수신기 고를 때 알아둘 것

- UVC 수신기는 5645–5945MHz 대역 150채널을 스캔하고, USB OTG로 연결하면 UVC 영상장치(웹캠)로 잡힌다.
- 영상은 보통 **640x480, 30fps**. 지연은 판매처 표기 약 **85~150ms**. 고글2 전송까지 합치면 전체 지연이 **200ms 안팎**이 될 수 있다 → 저속 실내 연습용으로 시작하고, 지연을 측정한 다음 개선한다.
- ROTG02와 Skydroid UVC 듀얼안테나는 사실상 같은 계열 제품이다. 안드로이드용으로 팔지만 Windows·Mac에서도 웹캠으로 동작한 사례가 있다. 처음 하나는 반품 가능한 곳에서 사서 Mac 인식부터 확인하자.
- DJI O4·Walksnail·HDZero 같은 디지털 영상은 이 수신기로 못 받는다. **반드시 아날로그 휘프**.

## 3단계: 지연 줄이기 (선택)

| 방법 | 장비 | 기대 효과 |
|---|---|---|
| AV 출력 수신기 + USB 캡처 | AV OUT 있는 5.8GHz 수신기(또는 아날로그 고글의 AV OUT) + USB 캡처 동글(MS2109 계열) | UVC 일체형보다 해상도·프레임 선택 폭이 넓음. 캡처 동글 지연은 직접 측정 필요 |
| 디지털 저지연 | HDZero / OpenIPC 계열 VRX의 HDMI 출력 + HDMI 캡처 | 화질↑, 비용↑. 2단계가 안정된 뒤 검토 |
| 고글3 / N3 수신 | 고글3 USB 영상 출력 (dji-goggles-receiver 방식) | O4 드론을 그대로 쓰는 길. 1080p25 출력이라 프레임이 낮음 |

## 마커 크기와 빠른 비행 (시뮬레이션, `tools/detect_range.py`)

아날로그 수신기 화면(640x480)에서 마커가 몇 m까지 인식되는지 가상 카메라로 확인했다. 카메라는 바닥 위 60cm.

| 렌즈 화각 | 상태 | 10cm | 20cm | 30cm | 50cm | 80cm | 100cm |
|---|---|---|---|---|---|---|---|
| 150° (휘프 기본 광각) | 정지·천천히 | 안 됨 | 0.6m | 0.8m | 1.2m | 1.5m | 1.8m |
| 150° | 빠르게 (모션 블러) | 안 됨 | 안 됨 | 안 됨 | 0.3m | 0.5m | 0.7m |
| 120° | 정지·천천히 | 0.7m | 1.0m | 1.4m | 1.9m | 2.4m | 2.9m |
| 120° | 빠르게 (모션 블러) | 안 됨 | 안 됨 | 0.4~0.5m | 0.8~0.9m | 1.2m | 1.4m |

정리:
- **책상용 10cm 마커는 드론 카메라로는 거의 안 잡힌다.** 아날로그 드론은 빠르니까 **50cm 이상 마커**를 여러 장 깔아야 한다.
  웹의 **Big markers** 코스는 50cm 마커 6장을 1.2m 간격으로 쓴다. 크기는 웹 "Printed marker size" / 파이썬 `--marker-cm`으로 자유롭게, A4보다 크면 A4 여러 장으로 나눠 인쇄된다.
- **빠르게 날면 블러 때문에 마커를 자주 놓친다.** 대책:
  1. 웹 버전은 마커를 놓친 0.4초 동안 **직전 속도로 위치를 예측**해 게이트가 따라오고, 그 사이 게이트 통과도 판정한다.
  2. **조명을 밝게**: 밝을수록 카메라 셔터가 빨라져 블러가 준다. 체육관·실내 비행장 조명이면 훨씬 낫다.
  3. **마커를 크고 촘촘하게**: 바닥 1m 간격으로 깔면 늘 한 장은 화면에 들어온다.
  4. **좁은 화각 카메라**(120° 이하)가 마커 인식에 유리하다.
  5. 다음 단계: 드론 자이로(ELRS 텔레메트리)를 합쳐 마커 사이를 메우는 방식 검토.
- 실제 수치는 카메라마다 다르다. 수신기가 오면 녹화 영상으로 다시 측정한다.

## 고글 쪽 (출력)

| 고글 | 방법 | 상태 |
|---|---|---|
| DJI Goggles 2 / Integra | `shramko-goggles-link/orchestrator/bridge_goggles2.py` (Virtual Flight, USB) | Goggles 2 실측 약 50fps, PR #134 |
| DJI Goggles 3 | shramko-goggles-link 본체 (Windows 검증, Mac 진행 중) | 원작 프로젝트 지원 |
| HDMI 입력 고글 / 모니터 | PC HDMI 출력 그대로 | 가장 단순, 지연 최소 |

## 비행장 세팅 (방 크기)

- 바닥 마커: 빠른 비행은 50cm 이상 (웹 "Printed marker size", 파이썬 `--marker-cm 50`). 방 코스는 이미 m 단위라 `--scale 1`부터.
- 조명: 마커가 반사되지 않게 무광 인쇄. 너무 어두우면 아날로그 카메라 노이즈로 인식률이 떨어진다.
- 안전: 프롭가드 있는 휘프만, 사람·애완동물 없는 공간, VTX 출력은 낮게(25mW).

## 법규 메모 (확인 필요)

- 5.8GHz 아날로그 영상송신기는 전파법 대상이다. 실내 저출력(25mW)으로 쓰고, 고출력 사용이나 무선국 신고·자격(아마추어무선) 필요 여부는 **구매 전에 국립전파연구원·전파관리소 기준을 확인**한다. KC 인증 여부도 확인.
- 250g 미만 실내 비행이라 항공안전법상 부담은 적지만, 교육장·행사에서 쓸 때는 해당 시설 규정을 따른다.

## 구매 체크리스트

- [ ] 아날로그 타이니훕 (ELRS 버전, 프로토콜 조종기와 일치)
- [ ] UVC 5.8GHz 수신기 (Mac 웹캠 인식 확인)
- [ ] ELRS 조종기 (RadioMaster Pocket 등) + 바인딩 문구 설정
- [ ] 1S 배터리 6개 이상 + 충전기
- [ ] 마커 인쇄 (10cm 테스트용, 비행용은 50cm 이상 — [PARTS.ko.md](PARTS.ko.md))

## 참고 링크

- Eachine ROTG02 설명 (UVC, 150채널): https://www.unmannedtechshop.co.uk/blogs/knowledge-base/eachine-rotg02-android-fpv-receiver-setup-review
- Skydroid 150CH True Diversity UVC (640x480 30fps, PC 사용): https://sigmanortec.ro/en/fpv-receiver-otg-skydroid-58ghz-150ch-true-diversity-uvc-microusb
- BetaFPV Meteor65 Pro II (아날로그, ELRS): https://www.rotorama.com/product/betafpv-meteor-65-pro-ii-1s-elrs
- 추천 타이니훕 정리 (Oscar Liang): https://oscarliang.com/best-tiny-whoop/
- RadioMaster Pocket ELRS: https://oscarliang.com/radiomaster-pocket
- 아날로그 VTX/VRX 지연 측정 (Oscar Liang): https://oscarliang.com/vtx-vrx-latency-analog/
