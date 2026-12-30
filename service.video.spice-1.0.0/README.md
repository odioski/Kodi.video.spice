# Video Spice

Video Spice is a Kodi service add-on that displays `video.spice.gif` during fullscreen video playback. Kodi starts the service automatically so it can follow playback from any source.

## What it does

- Starts a background service when Kodi launches.
- Checks whether Kodi is playing a video in its fullscreen player.
- Centers the GIF over the video and fits it to the full player window while preserving its aspect ratio.
- Removes the overlay when playback stops or the player returns to Kodi's menus.
- Lets you turn off the overlay from the add-on settings.

## Files

- `addon.xml`: Kodi add-on manifest.
- `service.py`: background playback watcher.
- `resources/settings.xml`: Kodi settings for the overlay.
- `resources/lib/overlay.py`: overlay window and GIF loader.
- `video.spice.gif`: overlay asset used by the add-on.
- `tools/build-release.sh`: stages a Kodi-ready zip with the correct add-on id as the archive root.

## Install in Kodi

The install ZIP is at `service.video.spice-1.0.0/dist/service.video.spice-1.0.4.zip` from the repository root. If the ZIP is missing, [build it locally](#build-the-zip).

1. In Kodi, open **Add-ons > Install from zip file**.
2. Browse to `service.video.spice-1.0.0/dist/` in your checkout and select `service.video.spice-1.0.4.zip`.
3. Wait for Kodi to confirm the installation. Enable **Video Spice** if Kodi prompts you.
4. Play a video fullscreen to see the overlay.

## Turn the overlay off or on

The overlay is enabled by default.

1. Open **Add-ons > My add-ons > Services > Video Spice > Configure**.
2. Under **Playback**, switch **Enable overlay** off to hide it or on to show it during fullscreen playback.
3. Select **OK** to save. The change takes effect without restarting Kodi.

## Build the ZIP

From the repository root, run this command.

```bash
./service.video.spice-1.0.0/tools/build-release.sh
```

Use the ZIP produced in `service.video.spice-1.0.0/dist/`. The older `service.vide.spice.zip` at the repository root contains extra archive data before the ZIP header.

## Standards Notes

- The packaged release is built as a service add-on because that matches the runtime behavior.
- The build script excludes development clutter such as `__pycache__`, `.pyc`, and workspace files by staging only runtime files into the archive.
- The `language` metadata tag is intentionally omitted because this add-on does not provide media content.
- For official Kodi repository submission, you should still add `icon.png` and `fanart.jpg`, then declare them in `addon.xml` under an `<assets>` block.

## Tuning

Change `OVERLAY_SCALE` in `resources/lib/overlay.py` to adjust the overlay size.
