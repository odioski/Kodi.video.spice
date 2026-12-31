# Kodi Video Spice

The Kodi service add-on lives in `service.video.spice-1.0.0/`. Its add-on ID is `service.video.spice`. ELVIRA_ADD is Video Spice #1 and the bundled fullscreen overlay.

## Update the ELVIRA_ADD overlay

1. Use the approved animated GIF as the source. Check that it has multiple frames and the intended loop. The 1.0.7 overlay came from the `VS-idea-animated.gif` draft, now in `images/spices/`. Preserve a prior version in `images/` when requested.
2. Copy the approved GIF to `service.video.spice-1.0.0/resources/media/ELVIRA_ADD.gif`. Keep this filename and capitalization for future artwork updates. `resources/lib/overlay.py` loads it, and `tools/build-release.sh` bundles it under `resources/media/` in the add-on.
3. For an installable update, update the version and release notes in `service.video.spice-1.0.0/addon.xml` and the ZIP name in its `README.md`. Build the package from the repository root.

   ```bash
   ./service.video.spice-1.0.0/tools/build-release.sh
   ```

4. Check the ZIP in `service.video.spice-1.0.0/dist/`. It should contain `service.video.spice/resources/media/ELVIRA_ADD.gif`, and the entry should match the source GIF byte for byte. Test fullscreen playback in Kodi when available. Verify that ELVIRA_ADD animates, the existing **Enable overlay** setting controls it, and it clears when playback stops.
