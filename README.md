---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-19T22:49:26-06:00"
---
# Night Drive

Native Pebble watchface for Time 2 (Emery, 200×228) and Round 2 (Gabbro, 260×260). Version 0.1.0 is [available in the Pebble Appstore](https://apps.repebble.com/35f8525f8370470fb53e7179).

Choose watch-default, 12-hour, or 24-hour time. Four clock colors are available. Date options are Off, ISO, US, and EU. Settings persist on the watch. Artwork is original AI-generated pixel art converted to Pebble's 64-color palette. Clock digits are drawn by the watch.

## Build and native QA

Run `python3 execution/build.py --fixture`, then `python3 execution/capture_native.py`. The capture driver uses private emulator flash files and ports for sequential Emery and Gabbro runs. Run `python3 execution/build.py` last to produce a clean PBW in `dist/`. Production verification rejects fixture symbols and compares payload bytes with the SDK output. `node execution/test_settings.js` checks Save, Cancel, reload, and invalid choices. See `.tmp/native/verification.json` for native results and `media/` for approved captures.

Native emulator tests use fixture readings. Physical-watch battery life and paired-phone weather delivery require device checks.
