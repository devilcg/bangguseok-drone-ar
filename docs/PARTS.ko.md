# 부품 리스트 (방구석 드론 AR 시뮬레이터)

[English](PARTS.md) · 배경 설명과 테스트 수치: [HARDWARE.ko.md](HARDWARE.ko.md)

2026-12-05 확인. 가격은 그때 해외 쇼핑몰 표시가(1달러 ≈ 1,450원)이고 자주 바뀐다. 배송비·관세·국내 판매처
가격은 따로다. **아날로그 영상만 된다:** 디지털(DJI O4, Walksnail, HDZero)은 아래 USB 수신기로 못 받는다.

## A. 최소 구성 (휘프 한 대로 가상 게이트 통과)

| # | 부품 | 추천 (택1) | 확인 가격 | 메모 |
|---|---|---|---|---|
| 1 | 아날로그 타이니훕 65mm, 1S, ELRS 내장 | **BetaFPV Air65 II** (Champion / Racing / Freestyle) | 약 $130~142 | VTX 25~400mW, ELRS 2.4GHz, C03 카메라. 실내 연습은 Freestyle이 가장 순함 |
|   |  | **Happymodel Mobula6 2024 V3** (아날로그, ELRS) | 약 $128 | Nano5 1200TVL 카메라, ELRS + OpenVTX |
| 2 | 웹캠으로 잡히는 5.8GHz USB 수신기 (UVC) | **Eachine ROTG02** (150채널, 안테나 2개 다이버시티) | 약 £26 | 판매처 표기 지연 약 100ms. 안드로이드용이지만 PC/Mac에서는 일반 UVC 카메라 |
|   |  | **Skydroid 5.8G 150CH UVC** (싱글 또는 트루 다이버시티) | 약 $40 | Type-C·OTG 케이블 포함, PC 카메라 앱에서 동작 |
| 3 | ELRS 조종기 | **RadioMaster Pocket ELRS** | 약 $55~80 | 홀 짐벌, EdgeTX. 시뮬레이터용 USB 조이스틱으로도 쓰임 |
| 4 | 1S 배터리 | 휘프 커넥터에 맞는 것 8개 (두 추천 기체 모두 BT2.0). 예: **BetaFPV BT2.0 300mAh 1S 30C ×8** | 약 $24 | 1개당 2~4분 비행. Air65 II 권장 배터리는 LAVA II 1S 280/320mAh |
| 5 | 1S 충전기 | **BetaFPV BT2.0 충전기·전압 테스터 V2** (2구, Type-C) | 약 $7~11 | 300mAh 약 20분 충전. 동호회 비행이면 2개 |
| 6 | 마커 | B 항목 참고 | 2만원 이하 | |
| 7 | 고글 | 갖고 있는 DJI Goggles 2 / Integra / Goggles 3 + USB 케이블 | — | 고글2: `bridge_goggles2.py`, 고글3: shramko-goggles-link |

고글·노트북 빼고 **약 $250~330 (36만~48만원)**.

수신기를 먼저 사서 컴퓨터가 카메라로 인식하는지 확인한 뒤 나머지를 사는 걸 추천한다. 일부 제품은 단종·품절일 수
있다. "UVC" 또는 "OTG"로 파는 5.8GHz 수신기는 대체로 같은 방식으로 동작한다.

## B. 빠른 아날로그 비행용 마커

아날로그 드론은 빠르니까 **마커를 크게** 해야 한다. 시뮬레이션 수치(640x480, 카메라 높이 60cm, 마커가 잡히는 수평 거리):

| 렌즈 | 비행 | 30cm | 50cm | 80cm | 100cm |
|---|---|---|---|---|---|
| 150° (대부분 휘프) | 천천히 | 0.8m | 1.2m | 1.5m | 1.8m |
| 150° | 빠르게 (모션 블러) | — | 0.3m | 0.5m | 0.7m |
| 120° | 천천히 | 1.4m | 1.9m | 2.4m | 2.9m |
| 120° | 빠르게 (모션 블러) | 0.4m | 0.9m | 1.2m | 1.4m |

결론: **50cm 이상 마커**를 바닥에 약 1.2m 간격으로 여러 장 깔아서 늘 한 장은 화면에 들어오게 하고, 조명을 밝게.
웹의 "Big markers" 코스 묶음이 50cm 마커 6장 기준이다.

| 부품 | 준비 방법 | 대략 비용 | 메모 |
|---|---|---|---|
| 50cm 마커 6장 (Big 코스) | 인쇄소: 웹에서 "Marker images (PNG)" 받아서 무광지, **A1 또는 60×60cm 맞춤** 출력 | 장당 5천~1만원 | A2(폭 42cm)는 40cm 마커까지만 들어감 |
|  | 집 프린터: "Print markers (A4)"가 50cm 마커 1장을 **A4 6장**으로 나눠 인쇄 (6장이면 36장) | 종이 + 테이프 | 점선대로 자르고 순서대로 붙인 뒤 검은 사각형이 50cm인지 자로 확인 |
| 받침판 | 5mm 폼보드 또는 단프라 (60×60cm 또는 A1 2장) | 장당 3~5천원 | 마커가 휘지 않게. 밝은 바닥에 두거나 흰 테두리를 남길 것 |
| 고정 | 모서리에 양면테이프·마스킹테이프 | 3천원 | 프롭 바람에 종이가 들림 |
| 조명 | 가장 밝은 공간, LED 투광등 추가하면 더 좋음 | — | 셔터가 빨라져 블러가 줄고 인식이 잘 됨 |

마커 크기는 자유: 웹의 "Printed marker size" 또는 Python `--marker-cm`으로 지정. 코스 간격에 비해 마커가 너무 커서
겹치면 웹 화면이 알려준다.

## C. 선택 업그레이드

| 부품 | 이유 |
|---|---|
| 화각이 좁은 카메라 (약 120°) | 마커를 더 멀리서 잡음 (위 표) |
| AV 출력 수신기 + USB 캡처 동글 (MS2109 계열) | 캡처 설정 선택지가 많음, 지연은 측정 필요 |
| 예비 프롭·캐노피·휘프 케이스 | 실내 충돌 대비 |
| 충전기·배터리 추가 | 여러 명이 비행하는 동호회 세션 |

## 비행 전에

- 5.8GHz 영상송신기는 전파법 대상: 실내는 25mW로 쓰고, 구매 전 국립전파연구원·전파관리소 기준(KC 인증, 신고 여부)을 확인.
- 프롭가드 있는 휘프만, 사람·애완동물 없는 공간에서.

## 가격 출처

- BetaFPV Air65 II (아날로그, ELRS): https://pyrodrone.com/products/betafpv-air65-ii-1s-65mm-analog-400mw-elrs-2-4g-brushless-whoop-quadcopter-5in1-choose-version · https://www.getfpv.com/micro-quadcopters/micro-rtf-bnf/betafpv-air65-ii-brushless-whoop-champion.html
- Happymodel Mobula6 2024 V3 (아날로그, ELRS): https://www.racedayquads.com/products/happymodel-mobula6-2024-v3-drone-analog-1s-elrs-2-4ghz
- Eachine ROTG02: https://www.unmannedtechshop.co.uk/products/android-compatible-150ch-5-8ghz-otg-diversity-fpv-receiver-rotg02
- Skydroid UVC 수신기: https://rcdrone.top/products/skydroid-receiver-otg
- RadioMaster Pocket ELRS: https://diyfpv.com/catalog/radiomaster-pocket-radio-controller
- BetaFPV BT2.0 300mAh ×8: https://betafpv.com/products/bt2-0-300mah-1s-30c-battery-8pcs
- BetaFPV BT2.0 충전기 V2: https://betafpv.com/collections/components/products/bt2-0-battery-charger-and-voltage-tester-v2
- 마커 인식 수치: `python tools/detect_range.py 30 50 80 100`
