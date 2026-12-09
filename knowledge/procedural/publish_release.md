---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-19T22:56:10-06:00"
---
# Publish a native release

1. Build with execution/build.py and inspect the native matrices before release.
2. Run execution/prepare_store_media.py. It preserves native colors with a fixed GIF palette and keeps round corners transparent. It produces one looping cover plus four stills per platform.
3. Run execution/publish_store.py validate using the installed pebble-tool Python environment.
4. With publication authorized, run execution/publish_store.py publish. It records a write guard before POST and a receipt after success. Reconcile an ambiguous guard against the account rather than repeating the upload.
5. Open the public listing and select Time 2 and Round 2. Save the observed ordered image URLs to .tmp/store/ui-gallery.json.
6. Run execution/publish_store.py verify. It checks the public PBW and all ten media files against local bytes. The durable proof is release/public-proof.json.

The SDK environment writes its settings on exit, including during validation. Use the authorized SDK execution environment. Empty screenshotResults on a successful new-app response does not mean images failed. Inspect the public galleries.
