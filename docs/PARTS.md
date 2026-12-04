# Parts list (Bangguseok Drone AR Simulator)

[한국어](PARTS.ko.md) · Background and test numbers: [HARDWARE.md](HARDWARE.md)

Checked 2026-12-05. Prices are what overseas shops listed at that time (1 USD ≈ 1,450 KRW). They change
often, and shipping, customs and Korean resellers add to them. **Analog video only:** digital systems
(DJI O4, Walksnail, HDZero) cannot be received by the USB receivers below.

## A. Minimum kit (fly one whoop through virtual gates)

| # | Part | Pick (one of) | Price seen | Notes |
|---|---|---|---|---|
| 1 | Analog tiny whoop, 65 mm, 1S, ELRS built in | **BetaFPV Air65 II** (Champion / Racing / Freestyle) | about $130-142 | 25-400 mW VTX, ELRS 2.4 GHz, C03 camera. Freestyle version is the calmest for indoor practice |
|   |  | **Happymodel Mobula6 2024 V3** (analog, ELRS) | about $128 | 1200TVL Nano5 camera, ELRS + OpenVTX |
| 2 | 5.8 GHz USB receiver that shows up as a webcam (UVC) | **Eachine ROTG02** (150 ch, two antennas, diversity) | about £26 | Seller says about 100 ms delay. Made for Android but is a plain UVC camera on PC/Mac |
|   |  | **Skydroid 5.8G 150CH UVC** (single or true diversity) | about $40 | Comes with Type-C and OTG cables; works with a PC camera app |
| 3 | ELRS radio | **RadioMaster Pocket ELRS** | about $55-80 | Hall gimbals, EdgeTX. Also works as a USB joystick for simulators |
| 4 | 1S batteries | 8 packs matching the whoop's plug (BT2.0 for both picks), e.g. **BetaFPV BT2.0 300 mAh 1S 30C ×8** | about $24 | 2-4 minutes per pack. Air65 II lists LAVA II 1S 280/320 mAh as its recommended battery |
| 5 | 1S charger | **BetaFPV BT2.0 Charger and Voltage Tester V2** (two ports, Type-C) | about $7-11 | 300 mAh charges in about 20 minutes. Buy two for a club session |
| 6 | Markers | see section B | under 20k KRW | |
| 7 | Goggles | DJI Goggles 2 / Integra / Goggles 3 you already own + USB cable | — | Goggles 2: `bridge_goggles2.py`; Goggles 3: shramko-goggles-link |

About **$250-330** (roughly 360-480k KRW) on top of goggles and a laptop you already have.

Buy the receiver first and check that your computer lists it as a camera before buying the rest.
Some receivers on the market can't be bought anymore or are sold out; any 5.8 GHz receiver sold as "UVC"
or "OTG" generally works the same way.

## B. Markers for fast analog flying

Fast analog flying needs **big markers**. Simulation numbers (640x480, camera 60 cm high; horizontal
distance at which marker 0 is still found):

| Lens | Flying | 30 cm | 50 cm | 80 cm | 100 cm |
|---|---|---|---|---|---|
| 150° (most whoops) | slow | 0.8 m | 1.2 m | 1.5 m | 1.8 m |
| 150° | fast (motion blur) | — | 0.3 m | 0.5 m | 0.7 m |
| 120° | slow | 1.4 m | 1.9 m | 2.4 m | 2.9 m |
| 120° | fast (motion blur) | 0.4 m | 0.9 m | 1.2 m | 1.4 m |

What this means: use **50 cm markers or bigger**, put several on the floor about 1.2 m apart so one is
always in view, and make the room bright. The "Big markers" course group is built for six 50 cm markers.

| Part | What to get | Approx. | Notes |
|---|---|---|---|
| Six 50 cm markers (Big courses) | Print shop: PNG from the web page ("Marker images (PNG)"), matte paper, **A1 or a custom 60 × 60 cm** sheet | 5-10k KRW each | A2 (42 cm wide) only fits up to a 40 cm marker |
|  | Home printer: "Print markers (A4)" splits each 50 cm marker into **6 A4 pages** (36 for six markers) | paper + tape | Trim on the dashed lines, tape in order, check the black square is 50 cm |
| Backing board | 5 mm foam board or corrugated plastic (60 × 60 cm or two A1) | 3-5k KRW each | Keeps markers flat; lay them on a light floor or keep the white edge |
| Fixing | Double-sided tape or masking tape at the corners | 3k KRW | Prop wash lifts loose paper |
| Light | The brightest room available; extra LED floodlights help | — | Faster shutter = less blur = more detections |

Any marker size works: pick it in the web page ("Printed marker size") or `--marker-cm` in Python.
The page warns when big markers would overlap at the course's spacing.

## C. Optional upgrades

| Part | Why |
|---|---|
| Whoop camera with a narrower lens (about 120°) | Sees markers farther away (table above) |
| Receiver with AV out + USB capture dongle (MS2109 family) | More choice of capture settings; measure the delay |
| Spare props, canopies, a whoop case | Indoor crashes |
| Second charger and more packs | Club sessions with several pilots |

## Before you fly

- 5.8 GHz video transmitters are radio equipment: indoors use 25 mW, and check the rules in your country
  (Korea: National Radio Research Agency / Central Radio Management Service) before buying.
- Prop-guarded whoops only, no people or pets in the area.

## Where the prices came from

- BetaFPV Air65 II (analog, ELRS): https://pyrodrone.com/products/betafpv-air65-ii-1s-65mm-analog-400mw-elrs-2-4g-brushless-whoop-quadcopter-5in1-choose-version · https://www.getfpv.com/micro-quadcopters/micro-rtf-bnf/betafpv-air65-ii-brushless-whoop-champion.html
- Happymodel Mobula6 2024 V3 (analog, ELRS): https://www.racedayquads.com/products/happymodel-mobula6-2024-v3-drone-analog-1s-elrs-2-4ghz
- Eachine ROTG02: https://www.unmannedtechshop.co.uk/products/android-compatible-150ch-5-8ghz-otg-diversity-fpv-receiver-rotg02
- Skydroid UVC receiver: https://rcdrone.top/products/skydroid-receiver-otg
- RadioMaster Pocket ELRS: https://diyfpv.com/catalog/radiomaster-pocket-radio-controller
- BetaFPV BT2.0 300 mAh ×8: https://betafpv.com/products/bt2-0-300mah-1s-30c-battery-8pcs
- BetaFPV BT2.0 charger V2: https://betafpv.com/collections/components/products/bt2-0-battery-charger-and-voltage-tester-v2
- Marker detection numbers: `python tools/detect_range.py 30 50 80 100`
