# Bangguseok Drone AR Simulator (bangguseok-drone-ar)

*"Bangguseok" (방구석) means "the corner of your room" in Korean.* [한국어 README](README.ko.md)

A mixed-reality FPV trainer: the **real camera picture** of your drone with **virtual race gates** drawn on top,
watched **inside your DJI goggles**. Your room stays real, only the gates are virtual: no gates to buy,
set up or break.

**Open source (MIT), and anyone is welcome to develop it.** Fork it, add courses, improve tracking,
port it to new goggles or receivers, and send a pull request. See [Contributing](#contributing).

Started by the Cheonan-Asan drone club AeroRush FPV (Korea) / DroneEduPass.

## Try it now (web, no install)

**https://devilcg.github.io/bangguseok-drone-ar/** — open in Chrome, Edge or Safari.

- **No start button**: plug in a USB 5.8 GHz FPV receiver and the picture comes up by itself. Built-in laptop
  cameras are skipped (a "test with laptop camera" button is there for testing without a drone).
- **Gate kit, game OSD and race mode** (the same picture as the phone app): ring, checker ring, cube, double, flag
  and LED gates, a racing line on the floor, gold lap time, minimap and lap board; **Mode**: practice or a race of
  3 / 5 laps (3-2-1 countdown, FALSE START, result card).
- 23 built-in courses (including a **Big markers** set for fast analog flying), a gate editor (buttons or keyboard), your own courses saved in the browser,
  course JSON download / upload.
- **Print markers** at their true size (mm) straight from the page — print at 100 %. Markers wider than A4
  are split into A4 tiles to tape together, or download PNGs for a print shop.
- **Printed marker size** option (10-100 cm): fast analog drones need 50 cm or bigger markers.
- Camera calibration (`calib.json`), field of view and course scale settings.
- Short tracking gaps (fast flight, motion blur) are bridged by predicting the camera's motion for 0.4 s.
- Press "full screen for goggles", then send the screen to the goggles (below).

## Phone app version (no computer, into Goggles 2)

The AR simulator now runs **inside the [Goggles 2 Android bridge](https://github.com/devilcg/goggles2-android-bridge)
app**: plug an analog receiver and DJI Goggles 2 into a phone and the phone finds the markers, draws the gates and
sends the picture to the goggles on its own. APK: [Releases](https://github.com/devilcg/goggles2-android-bridge/releases/latest).

<p align="center">
  <img src="docs/app-room-circuit-01-map.jpg" width="49%" alt="AERORUSH Room Circuit 01 course map">
  <img src="docs/app-room-circuit-01-fpv.jpg" width="49%" alt="Goggles view before the start">
</p>
<p align="center"><sub>AERORUSH Room Circuit 01: course map and the goggles view before the start (design renders)</sub></p>

- **Gate kit**: pole ring (start), checker ring, cube, double (take the top), flag (fly around it), LED hexagon and
  square. The next gate glows cyan with NEXT, passed gates turn green; a dotted racing line on the floor.
- **Game-style OSD**: gold lap time, BEST, minimap with your drone, lap and gate pills, a lap board over the start
  gate, GO! / BEST LAP.
- **Practice or race**: a race (3 or 5 laps) has a 3-2-1 countdown, FALSE START, FINAL LAP and a result card.
- **Courses**: default **AERORUSH Room Circuit 01** (15.4 m, 7 gates, six 20 cm markers) plus the 22 courses of this
  repository. Print its markers here: *Print markers* on the web version (group "AERORUSH gate kit") or
  `python mr_gates.py --course courses/aerorush_room01.json --print-markers`.
- **The web version draws the same gates, OSD and race mode** (below: the web version running real marker detection on
  a synthetic video).
- Same course files, with `type` (ring, small, cube, double, flag, hex, square), `zc`, `size`, `take` per gate and a
  racing `line`. The PC version (`mr_gates.py`) still ignores them and draws square frames.

<p align="center">
  <img src="docs/web-gate-kit-practice.png" width="49%" alt="Web version, practice: GO! after the start gate">
  <img src="docs/web-gate-kit-race.png" width="49%" alt="Web version, race: FALSE START during the countdown">
</p>
<p align="center">
  <img src="docs/web-kit-room.png" width="49%" alt="Room basic with the gate kit">
  <img src="docs/web-kit-desk.png" width="49%" alt="Desk basic, small gate kit">
</p>

**All 23 courses use the gate kit**: gate 1 a pole ring START, floating gates hexagon / cube / ring / LED, floor gates
cube / checker ring / LED, each opening the size and place of the old square frame (desk courses get small gates).
Every course has a racing line; one-way courses swing round behind the start, so a lap ends back through it.

<p align="center"><sub>Web version running: the gates come from real marker detection on the floor markers (practice just after the start gate / race countdown with a false start). The phone app does the same, and the gates appear over the drone video.</sub></p>

## How it works

```
[camera]                      [PC / Mac / browser]                         [goggles]
webcam (testing)       ─┐   ArUco markers → camera pose (PnP + smoothing)
5.8 GHz USB receiver   ─┼─▶ virtual gates + pass detection + lap timer  ─▶  screen sent over USB
(analog whoop)         ─┘   1920x1080 full-screen picture                   Goggles 2 / Integra: bridge_goggles2.py
                                                                             Goggles 3: shramko-goggles-link
```

- Printed **ArUco markers** (4x4_50) lie on the floor (or stand on a wall). Every visible marker of the course
  gives the camera pose; one is enough, more give a steadier picture over a bigger area.
- Gates live in a **course file** in world coordinates (metres, x right, y forward, z up, floor z = 0).
- The picture reaches the goggles through **[shramko-goggles-link](https://github.com/AndriiShramko/shramko-goggles-link)**:
  its Goggles 3 path, or the Goggles 2 / Integra path ([PR #134](https://github.com/AndriiShramko/shramko-goggles-link/pull/134), Virtual Flight mode, ~50 fps live).

## Status (2026-12-05)

- Webcam + markers + virtual gates, pass detection, lap and best-lap times — **seen live inside DJI Goggles 2**
  (Intel Mac, macOS 26.5.2, Goggles 2 firmware 01.11, 47-52 fps, no stutter).
- Course files and gate editor, several markers for big areas, jitter filter, outlier rejection, near-plane clipping.
- Camera calibration tool (ChArUco) for wide FPV lenses.
- Web version (GitHub Pages) and Python version share the same course files.
- **Not yet flown with a real drone camera.** Parts list with prices: [docs/PARTS.md](docs/PARTS.md); background and
  marker-size tests: [docs/HARDWARE.md](docs/HARDWARE.md).

![Webcam test: virtual gates on a marker shown on a phone](docs/test-2026-12-04-webcam.jpg)

## Courses (22)

![All courses from above](docs/courses.png)

Magenta = gate on the floor, blue = raised up to 50 cm, yellow = higher. White squares are markers.

| Setup | Course | Level | Gates | Description |
|---|---|---|---|---|
| Desk | desk | starter | 4 | Marker 0 (10 cm) flat on the desk, four gates straight ahead |
| Desk | desk_slalom | easy | 6 | Left-right slalom |
| Desk | desk_tunnel | easy | 5 | Five close gates in a straight line |
| Desk | desk_figure8 | medium | 12 | Figure eight around the marker |
| Desk | desk_stairs | medium | 6 | Each gate a step higher |
| Desk | desk_spiral | hard | 8 | Outward spiral around the marker |
| Upright marker | desk_wall | starter | 3 | Marker 0 (10 cm) upright (phone screen, wall, monitor); gates stand toward the camera |
| Upright marker | wall_zigzag | easy | 5 | Zigzag toward the marker |
| Upright marker | wall_ladder | medium | 6 | Heights go up and down on the way in |
| Room | room | starter | 4 | Four 20 cm markers on the floor in a 1.5 m square (0 start, 1 right, 2 ahead, 3 right-ahead) |
| Room | room_oval | easy | 8 | Oval race track around the marker square |
| Room | room_slalom | easy | 6 | Slalom going forward |
| Room | room_chicane | medium | 6 | Four tight S-bends |
| Room | room_figure8 | medium | 12 | Figure eight over the markers |
| Room | room_climb | medium | 12 | Two laps, climbing |
| Room | room_dive | hard | 5 | High gate, then straight down to a floor gate |
| Room | room_hairpin | hard | 7 | Two 180-degree turns |
| Big markers | big_oval | starter | 6 | Six 50 cm markers, 2 columns x 3 rows, 1.2 m apart; easy oval |
| Big markers | big_slalom | easy | 7 | Slalom up the marker strip |
| Big markers | big_sprint | medium | 8 | Long straights, wide gates: fly fast |
| Big markers | big_figure8 | medium | 10 | Long figure eight over the grid |
| Big markers | big_dive | hard | 8 | Oval with high and low gates in turn |

Courses that share a marker layout (desk, upright, room, big) can be switched without moving markers.
**Fast analog drones lose small markers to motion blur**: use the Big markers set (six 50 cm markers) or
pick a bigger "Printed marker size". Numbers and parts: [docs/PARTS.md](docs/PARTS.md).

### Setting up the Big markers courses (fast analog flying)

1. Pick a Big course, then **Print markers (A4)** (each 50 cm marker = 6 A4 pages: trim on the dashed lines,
   tape in order) or **Marker images (PNG)** for a print shop (A1 or 60 × 60 cm, matte; A2 is too small).
2. Check with a ruler that each black square is 50 cm, and glue it to foam board.
3. Lay them on the floor in 2 columns x 3 rows, 1.2 m apart: 0-1 front row, 2-3 middle, 4-5 back.
4. Light the room as brightly as you can (less motion blur), then fly. All five Big courses use the same layout.

If the page still shows an old version after an update, reload with Cmd+Shift+R (Mac) or Ctrl+Shift+R.

## Python version

```bash
pip install opencv-contrib-python numpy
python mr_gates.py --print-markers                      # marker PNGs for the course
python mr_gates.py --fullscreen                         # courses/desk.json by default
python mr_gates.py --course courses/desk_wall.json      # upright marker
python mr_gates.py --course courses/room.json --camera 1 --calib calib.json --fullscreen
python mr_gates.py --course courses/big_sprint.json --camera 1 --fullscreen   # six 50 cm markers
python mr_gates.py --course courses/aerorush_room01.json --print-markers   # AERORUSH Room Circuit 01: six 20 cm markers (gate kit in the goggles bridge app)
python mr_gates.py --marker-cm 50 --print-markers       # any course with 50 cm markers
```

Options: `--camera N` (USB FPV receivers show up as a camera), `--calib calib.json`, `--scale 2`
(bigger course, markers keep their printed size), `--hfov 70` (field of view without calibration), `--marker-cm 50` (printed marker size; a one-marker
course grows its gates with it), `--edit`.

Keys: `q` quit, `r` restart lap, `f` full screen, `e` edit mode.

### Gate editor (`e`)

Point the camera at the floor and place gates.

| Key | Action |
|---|---|
| g | Add a gate where the centre of the picture meets the floor (facing the camera) |
| n | Select next gate (selected gate is blue) |
| [ ] | Turn 15 degrees |
| i k j l | Move 5 cm forward / back / left / right |
| u o | Lower / raise (floating gates) |
| - = | Smaller / bigger |
| x | Delete |
| s | Save the course (`--course` file, or `courses/my_course.json`) |

### Course file

```json
{
  "markers": [{"id": 0, "size": 0.20, "pos": [0, 0, 0], "plane": "floor", "yaw": 0}],
  "gates":   [{"pos": [0.75, 0.6], "yaw": 0, "w": 0.5, "h": 0.5, "z0": 0.2}]
}
```
Metres. `plane`: `floor` (lying flat) or `wall` (upright, facing the camera). Write the true printed `size`
and place markers with a tape measure. New courses: place them in the editor, or add a path to
`tools/make_courses.py` and run `python tools/make_courses.py && python tools/course_sheet.py`
(checks for overlapping gates and that every gate can be flown in order).

### Camera calibration (wide FPV lenses)

```bash
python tools/calibrate.py --print-board                 # charuco_board.png on A4, measure one square
python tools/calibrate.py --camera 1 --square 0.035     # 12+ views (space), then c to save calib.json
```

## Sending the picture to the goggles

1. Full screen the simulator window (web: "full screen for goggles", Python: `--fullscreen` or `f`).
2. DJI Goggles 3: run [shramko-goggles-link](https://github.com/AndriiShramko/shramko-goggles-link).
3. DJI Goggles 2 / Integra: `python orchestrator/bridge_goggles2.py` from shramko-goggles-link
   ([PR #134](https://github.com/AndriiShramko/shramko-goggles-link/pull/134)), then on the goggles open More > DJI Virtual Flight.
4. HDMI-input goggles or a monitor work too: just show the window.

## Tests (no camera needed)

```bash
pip install pytest && python -m pytest -q tests        # Python: pose (1 / 4 / upright markers), filter, gates, editor, calibration
node web/test_arcore.js                                  # Web core: pose, filter, prediction, clipping, editor
python tools/detect_range.py                             # how far a 640x480 analog picture sees a marker
```

## Roadmap

- [x] Webcam + marker + virtual gates, live in Goggles 2 (2026-12-04)
- [x] Course files, several markers, jitter filter, gate editor, floating gates, calibration tool (2026-12-05)
- [x] Web version on GitHub Pages, 17 courses, receiver auto-detect, motion prediction (2026-12-05)
- [ ] **Real drone camera**: analog whoop + 5.8 GHz UVC receiver ([docs/HARDWARE.md](docs/HARDWARE.md))
- [ ] Measure end-to-end latency (camera to goggles)
- [ ] Fast flight: fuse the drone's gyro (ELRS telemetry) between marker sightings
- [x] **Phone app version** (Goggles 2 bridge): gate kit, racing line, game OSD and minimap, race mode, Room Circuit 01 (2026-12-06)
- [x] Web version: the same gate kit, game OSD and race mode (2026-12-06)
- [ ] Game: saved best laps, club leaderboard, multiplayer ghosts
- [ ] English / multi-language UI

## Contributing

Anyone can develop this project — pilots, students, programmers, and people driving an AI coding agent.

- **Fork, branch, pull request.** Small, focused PRs with a short note on how you tested them (camera, receiver,
  goggles, OS) are easiest to merge.
- **Good first contributions**: new courses (JSON), English translations of the UI and course notes, test reports
  with your receiver / camera / goggles, marker-size measurements from real flights.
- **Bigger ones**: better tracking for fast flight (gyro fusion, optical flow), fisheye calibration, a 3D gate
  renderer, other goggles and video systems (HDZero, Walksnail, OpenIPC), multiplayer.
- Run the tests above before sending a PR. Keep the course file format compatible between web and Python.
- Questions and ideas: open an issue.

## Similar projects (survey, 2026-12)

| Project | Approach | Difference |
|---|---|---|
| Edgybees Drone Prix AR (2017) | DJI Mobile SDK, virtual obstacles on the phone screen | Phantom/Mavic phone app, not FPV goggles, inactive |
| Parrot AR.Race 2 | AR.Drone 2.0, floor tags as course | Toy drone only, discontinued |
| Mixed Reality Drone Racing (Hackaday) | Unity + ROS, gates from the drone's position estimate | Custom research drone, no goggles output |
| Quadditch (Virginia Tech) | AR/FPV multiplayer game | Research / education |
| Drone Sim XR, Liftoff XR, Sky Runner, DVR Simulator MR | Meta Quest 3 passthrough | Virtual drone in your room, not a real one |

What is different here: a **real drone**, mixed reality **inside DJI goggles** (2 / Integra / 3), **cheap parts**
(webcam or analog receiver + laptop), and a **browser version** anyone can open.

## License and credits

- MIT — see [LICENSE](LICENSE).
- Marker detection on the web: [js-aruco2](https://github.com/damianofalcioni/js-aruco2) (MIT), loaded from jsDelivr.
- Python version: OpenCV (Apache-2.0).
- Goggles transport: [shramko-goggles-link](https://github.com/AndriiShramko/shramko-goggles-link) (AGPL-3.0) by Andrii Shramko and contributors,
  and [goggles-bridge](https://github.com/Ammaar-Alam/goggles-bridge) (GPL-3.0) by Ammaar Alam; used as separate programs, not bundled here.
