# Hardware (Bangguseok Drone AR Simulator)

[한국어](HARDWARE.ko.md) · **Shopping list with prices and links: [PARTS.md](PARTS.md)**

As of 2026-12. Prices are rough conversions of overseas shop prices (1 USD ≈ 1,450 KRW); local prices and shipping differ.

## Overview

```
 [analog tiny whoop]                     [laptop / PC]                        [goggles]
  camera → 5.8 GHz VTX  ))) radio )))  USB receiver (shows up as a webcam)   DJI Goggles 2 / Integra
  ELRS receiver  (((  ELRS radio         → simulator (web or mr_gates.py) ──▶ (bridge_goggles2.py, USB)
                                           markers + virtual gates            DJI Goggles 3
  floor: printed ArUco markers             1920x1080 full screen              (shramko-goggles-link, USB)
```

The control link (ELRS 2.4 GHz) goes straight between the radio and the drone; the computer only handles
**video**. If the computer stops, the drone is still under control.

## Stage 1: right now (webcam demo) — no extra cost

| Item | Note |
|---|---|
| Laptop webcam | "test with laptop camera" on the web, `--camera 0` in Python |
| ArUco marker 0 | Print from the web page or `python mr_gates.py --print-markers` (10 cm), or show it on a phone |
| DJI Goggles 2 (owned) | USB-A to USB-C cable, `bridge_goggles2.py` |

Done: 2026-12-04, mixed-reality picture seen inside Goggles 2.

## Stage 2: real drone video (minimum kit)

| # | Item | Suggested models | Approx. price | Why |
|---|---|---|---|---|
| 1 | Analog tiny whoop (65 mm, 1S, built-in ELRS) | BetaFPV Meteor65 Pro II / Air65 II, Happymodel Mobula6 2024 V3 | 150-200k KRW | Indoor, light, safe in a room. Analog video goes straight into a USB receiver |
| 2 | 5.8 GHz UVC USB receiver | Eachine ROTG02 / Skydroid 150CH dual-antenna UVC | 60-120k KRW | **Shows up as a webcam** on PC and Mac; the web version picks it up by itself |
| 3 | ELRS radio | RadioMaster Pocket ELRS (hall gimbals) | 80-120k KRW | The whoop has ELRS built in. A DJI FPV Remote Controller 3 does not bind to analog whoops |
| 4 | 1S batteries + charger | Whoop size (BT2.0 / PH2.0) 300-450 mAh ×6-8, 1S multi charger | 50-80k KRW | 2-4 minutes per pack |
| 5 | Floor markers | Several ArUco markers printed A3-A2, glued to foam board | under 10k KRW | Size them with the table below |

Total roughly **350-500k KRW** (about 240-340 USD), using goggles you already own.

### Choosing the receiver

- UVC receivers scan 150 channels over 5645-5945 MHz and appear as a UVC video device (webcam) over USB.
- The picture is usually **640x480 at 30 fps**; sellers state about **85-150 ms** latency. With the trip into the
  goggles the whole chain may be **around 200 ms**: start with slow indoor practice and measure.
- ROTG02 and the Skydroid dual-antenna UVC are essentially the same family. They are sold for Android, but
  work as webcams on Windows and Mac in user reports. Buy the first one where you can return it and check the
  Mac/PC sees it.
- Digital systems (DJI O4, Walksnail, HDZero) cannot be received with these. **Analog whoops only.**

## Marker size and fast flight (simulation, `tools/detect_range.py`)

How far a 640x480 analog picture still detects a marker, with a synthetic camera 60 cm above the floor.

| Lens FOV | State | 10 cm | 20 cm | 30 cm | 50 cm | 80 cm | 100 cm |
|---|---|---|---|---|---|---|---|
| 150° (typical whoop) | still / slow | no | 0.6 m | 0.8 m | 1.2 m | 1.5 m | 1.8 m |
| 150° | fast (motion blur) | no | no | no | 0.3 m | 0.5 m | 0.7 m |
| 120° | still / slow | 0.7 m | 1.0 m | 1.4 m | 1.9 m | 2.4 m | 2.9 m |
| 120° | fast (motion blur) | no | no | 0.4-0.5 m | 0.8-0.9 m | 1.2 m | 1.4 m |

- **10 cm desk markers are nearly invisible to a drone camera.** For fast analog flying use **50 cm or bigger markers**,
  several of them: the **Big markers** courses use six 50 cm markers 1.2 m apart. Pick any size with
  "Printed marker size" (web) or `--marker-cm` (Python); markers wider than A4 print as A4 tiles.
- **Fast flight loses markers to blur.** What helps:
  1. The web version predicts the camera's motion for 0.4 s after a marker is lost, and still counts gates passed in that gap.
  2. **Bright light**: faster shutter, less blur. A gym or a lit indoor flying field is much better than a dim room.
  3. **Big markers, about 1 m apart**, so one is always in view.
  4. A **narrower lens** (120° or less) sees markers better.
  5. Next step: fuse the drone's gyro (ELRS telemetry) between marker sightings.
- These are synthetic numbers; real cameras differ (fisheye, interlacing, exposure). Re-measure with recorded flight video.

## Stage 3: lower latency (optional)

| Approach | Parts | Expected gain |
|---|---|---|
| Receiver with AV out + USB capture | 5.8 GHz receiver with AV OUT (or analog goggles' AV OUT) + USB capture dongle (MS2109 family) | More resolution / frame-rate choices than an all-in-one UVC receiver; measure the dongle's delay |
| Digital low latency | HDZero / OpenIPC receiver with HDMI out + HDMI capture | Better picture, higher cost; after stage 2 works |
| Goggles 3 / N3 as receiver | Goggles 3 USB video out (dji-goggles-receiver approach) | Keeps O4 drones; 1080p25 output, low frame rate |

## Goggles (output)

| Goggles | How | Status |
|---|---|---|
| DJI Goggles 2 / Integra | `shramko-goggles-link/orchestrator/bridge_goggles2.py` (Virtual Flight, USB) | Goggles 2 live ~50 fps, PR #134 |
| DJI Goggles 3 | shramko-goggles-link (Windows verified, Mac in progress) | Supported by the upstream project |
| HDMI-input goggles / monitor | The computer's HDMI out | Simplest, lowest delay |

## Flying area

- Floor markers: 30 cm or larger (`size` in the course file), courses from `--scale 1` (room courses are already metre-sized).
- Light: matte prints so markers do not glare; avoid dim rooms (analog noise lowers detection).
- Safety: whoops with prop guards only, no people or pets in the area, low VTX power (25 mW).

## Regulations (check before buying)

- 5.8 GHz analog video transmitters are radio equipment. Use low power (25 mW) indoors and check your country's
  rules (in Korea: National Radio Research Agency / Central Radio Management Service) for licensing, registration
  and certification (KC) before buying.
- Indoor flights under 250 g are lightly regulated in most places; follow the rules of the venue you fly in.

## Shopping checklist

- [ ] Analog tiny whoop (ELRS version, same protocol as the radio)
- [ ] 5.8 GHz UVC receiver (check the computer sees it as a camera)
- [ ] ELRS radio (RadioMaster Pocket or similar) and binding phrase set
- [ ] 6+ 1S batteries and a charger
- [ ] Printed markers (10 cm for desk tests, 50 cm+ for flying; see [PARTS.md](PARTS.md))

## Links

- Eachine ROTG02 (UVC, 150 channels): https://www.unmannedtechshop.co.uk/blogs/knowledge-base/eachine-rotg02-android-fpv-receiver-setup-review
- Skydroid 150CH True Diversity UVC (640x480 30 fps, works on PC): https://sigmanortec.ro/en/fpv-receiver-otg-skydroid-58ghz-150ch-true-diversity-uvc-microusb
- BetaFPV Meteor65 Pro II (analog, ELRS): https://www.rotorama.com/product/betafpv-meteor-65-pro-ii-1s-elrs
- Best tiny whoops (Oscar Liang): https://oscarliang.com/best-tiny-whoop/
- RadioMaster Pocket ELRS: https://oscarliang.com/radiomaster-pocket
- Analog VTX/VRX latency (Oscar Liang): https://oscarliang.com/vtx-vrx-latency-analog/
