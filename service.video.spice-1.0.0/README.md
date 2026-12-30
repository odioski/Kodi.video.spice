# Video Spice

Video Spice is a Kodi service add-on that displays `video.spice.gif` during fullscreen video playback. Kodi starts the service automatically so it can follow playback from any source.

## What it does

- Starts a background service when Kodi launches.
- Checks whether Kodi is playing a video in its fullscreen player.
- Centers the GIF over the video and fits it to the full player window while preserving its aspect ratio.
- Removes the overlay when playback stops or the player returns to Kodi's menus.

## Files

- `addon.xml`: Kodi add-on manifest.
- `service.py`: background playback watcher.
- `resources/lib/overlay.py`: overlay window and GIF loader.
- `video.spice.gif`: overlay asset used by the add-on.
- `tools/build-release.sh`: stages a Kodi-ready zip with the correct add-on id as the archive root.

## Build

Run:

```bash
./tools/build-release.sh
```

The release zip is written to `dist/service.video.spice-1.0.3.zip`. Use this package for installation. The older `service.vide.spice.zip` at the repository root contains extra archive data before the ZIP header.

## Install

1. Build the release zip with `./tools/build-release.sh`.
2. Install `dist/service.video.spice-1.0.3.zip` from Kodi's **Add-ons > Install from zip file** screen.
3. Enable the add-on if Kodi prompts you.
4. Start a video and switch to the fullscreen player to see the overlay.

## Standards Notes

- The packaged release is built as a service add-on because that matches the runtime behavior.
- The build script excludes development clutter such as `__pycache__`, `.pyc`, and workspace files by staging only runtime files into the archive.
- The `language` metadata tag is intentionally omitted because this add-on does not provide media content.
- For official Kodi repository submission, you should still add `icon.png` and `fanart.jpg`, then declare them in `addon.xml` under an `<assets>` block.

## Tuning

Change `OVERLAY_SCALE` in `resources/lib/overlay.py` to adjust the overlay size.
