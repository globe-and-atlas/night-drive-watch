---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-19T22:56:10-06:00"
---
# Night Drive release

Goal: publish 0.1.0 with an animated first preview and native screenshots for Time 2 and Round 2.
Agent: OpenAI Codex
Handoff-from: OpenAI Codex
Handoff-type: continuation
Status: public release verified.

Store: https://apps.repebble.com/35f8525f8370470fb53e7179
Production SHA-256: 9e8f0e65911c2bd3d7ad5487e7e319c57682f962ede26d1fc4d001639e51870e

The public download exactly matches the approved PBW. Both selected-device galleries begin with the scene/color GIF and contain four lossless native stills. All ten public media files match the staged bytes. The six covers across this release batch loop at 1.1 seconds per frame. After Hours has eight scene/color frames, Night Drive and Pocket Arcade each have five. Native round previews retain transparent corners without changing interior pixels. Independent media-input review passed. The public pages show version 0.1.0, both model targets, and the saved watchface-specific description.

Proof: release/public-proof.json. Pipeline: execution/prepare_store_media.py then execution/publish_store.py validate, publish, verify using installed Pebble tool authentication. Publication uses a write guard and never retries POST blindly. Gallery order comes from the public UI in .tmp/store/ui-gallery.json. No source repository was pushed during this release.

S.D.G.: Gives Pebble owners a readable night drive clock with an accurate preview before install.
Feynman gap: Public release assets and native emulator behavior are verified. Physical-watch battery life and paired-phone weather remain unverified.

## Legacy compatibility preview — 2026-11-22
Agent: OpenAI Codex
Handoff-from: OpenAI Codex
Handoff-type: continuation
Verdict: kept — Looks good, ship all five verified updates
Status: Local PBW adds chalk. Native screenshots and independent review passed. Evidence is in the workspace .tmp/compat-next directory. Store publication is pending.
S.D.G.: More Pebble owners can preview a layout verified at their watch resolution.
Feynman gap: Physical-watch behavior remains untested.

## 0.1.1 store release — 2026-11-22
Agent: OpenAI Codex
Handoff-from: OpenAI Codex
Handoff-type: continuation
Verdict: kept — Looks good, ship all five verified updates
Status: Public version 0.1.1 verified at https://apps.repebble.com/35f8525f8370470fb53e7179. Added 2 native screenshots for chalk. Existing leads retained their positions and bytes. See release/0.1.1/public-proof.json.
S.D.G.: Owners of the approved older machines can install this face and preview it at native resolution.
Feynman gap: Physical-watch behavior remains untested. The public listing API verified the new package and gallery assets.

## Legacy display fit preview — 2026-11-22
Agent: OpenAI Codex
Handoff-from: OpenAI Codex
Handoff-type: continuation
Verdict: kept — Looks good, ship all four verified updates
Status: Pebble Time and Time Steel passed both clock formats with complete bottom dates. Clean production bundle and independent review passed. Evidence is in the workspace .tmp/compat-four directory. Store publication is pending.
S.D.G.: Owners of the verified models can preview the watchface at its native size.
Feynman gap: Physical-watch use remains untested.

## 0.1.2 store release — 2026-11-22
Agent: OpenAI Codex
Handoff-from: OpenAI Codex
Handoff-type: continuation
Verdict: kept — Looks good, ship all four verified updates
Status: Public version 0.1.2 verified at https://apps.repebble.com/35f8525f8370470fb53e7179. The public bundle matches release bytes. Added 3 native screenshots across basalt. Existing leads retained position and bytes. Evidence: release/0.1.2/public-proof.json.
S.D.G.: Owners of the added watch models can install the face and preview it at native resolution.
Feynman gap: Physical-watch use remains untested. Store downloads and galleries were independently verified.

## Checkpoint Log

- 2026-12-09 06:55 — commit: feat: Night Drive source, store media and release records | README.md,assets/source/scene.png,execution/build.py,execution/capture_native.py,execution/prepare_art.py
