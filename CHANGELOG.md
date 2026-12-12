# Changelog

## 1.1.2 (versionCode 9), 2026-12-12
- Updates page: **What's new** for a new clock firmware, the **firmware changelog** and the **app changelog**.
- Updates over Bluetooth: no longer offers to install older firmware when the clock is newer than the app's list.

## 1.1.1 (versionCode 8), 2026-12-09

### Added
- Stopwatch page: **Back to the clock**: choose when a stopped stopwatch goes back to the clock by itself (10 s,
  30 s, 1 min, 5 min, 30 min, never). Needs firmware 0.4.2; hidden on older clocks.
- A picture of the DotGlow V1 board on the Install firmware page and in the Setup guide.

## 1.1.0 (versionCode 7), 2026-11-28

### Fixed
- Confirm buttons forgot what had been chosen: deleting a special day or an alarm did nothing, a new module count or
  type was not applied, and "Factory reset" only restarted the clock.
- When the clock's settings do not arrive, the app asks again and says so, and the Updates page still works.
  (Firmware 0.4.0 loses long replies; the fix is firmware 0.4.1.)

### Added
- For clocks with firmware 0.4.1+ and a speaker: **Alarms** (6, weekdays or once, own sound, snooze, stop),
  **Timer** (countdown with a live preview and its own sound) and **Sounds** (volume, timer sound, stopwatch sounds,
  play any sound on the clock). A ringing alarm or finished timer shows on the home screen.
- Stopwatch page: choose the start / pause / reset sound.
- The demo clock has alarms, the timer and the sound lists.

## 1.0.3 (versionCode 6), 2026-10-18

### Changed
- Rebuild of 1.0.2 with a new version code for the next closed-test upload (no functional changes).

## 1.0.2 (versionCode 5), 2026-10-06

### Changed
- Setup guide: new Troubleshooting section, 15 common problems in 5 groups (power and ground, display and wiring,
  Bluetooth and the app, WiFi and time, installing firmware); tap a problem to see numbered steps. Includes
  "board light is on but the app doesn't see the clock" (join the grounds).

## 1.0.1 (versionCode 4), 2026-10-05

### Fixed
- Crash on "Allow Bluetooth" after a fresh install: biometric 1.1.0 pulled androidx.fragment 1.2.5, which rejects
  the Activity Result API's request codes. fragment-ktx 1.8.5 is now a direct dependency.
- The first screen scrolls, so the permission button and "New here?" stay reachable in landscape.

## 1.0.0 (versionCode 3), 2026-10-04

- First closed-testing release on Google Play (R8 shrinking on).

## Unreleased (0.1.0, versionCode 1)

### Added
- Rotate 180° (upside down): switch on the Display page and a one-tap button on the dashboard.
- Setup guide: "Important: power" (5 V / 1 A charger required, capacitor, separate supply for 8+ modules),
  ESP32 DevKit flash-pin warning, IN-side hint, new troubleshooting rows.
- LED matrix previews drawn like the real display: live clock mirror on the dashboard, digit styles, effects,
  message, display layout, stopwatch.
- Stopwatch page; optional stopwatch button in the setup guide.
- Demo clock: try every screen without hardware.
- About DotGlow and About the developer (links from `about.json`), privacy policy and terms.
- Install firmware over USB-OTG: ESP32, ESP32-S3 (DotGlow) and ESP8266 NodeMCU (Matrix Clock), or a .bin file.
- Firmware updates over Bluetooth (about 30 s for 1.2 MB).
- Setup guide: wiring for ESP32-S3, ESP32 DevKit and ESP8266, chaining and power, light sensor, USB-OTG, video link.
- All settings, WiFi setup over Bluetooth, special days, messages, app PIN lock with fingerprint.
- Scan and PIN pairing, dashboard.

### Fixed (found on a real phone)
- Reconnect after the app was killed: shorter first attempt, failed connects close their GATT client.
- A clock that was reset or reflashed: the old pairing is removed and the app pairs again by itself.
- GATT cache refreshed on connect, so new firmware features are seen.

