from threading import Event

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from next_spice import HOME_WINDOW_ID, NEXT_SPICE_PROPERTY
from resources.lib.overlay import (
    BUILTIN_SPICE_PATHS,
    FULLSCREEN_VIDEO_WINDOW_ID,
    GIF_PATH,
    MEDIA_PATH,
    OverlayController,
)
from resources.lib.rotation import GifRotation


class OverlayMonitor(xbmc.Monitor):
    def __init__(self):
        self.settings_changed = Event()
        super().__init__()
        self.settings_changed.set()

    def onSettingsChanged(self):
        self.settings_changed.set()


def run():
    if not xbmcvfs.exists(GIF_PATH):
        xbmc.log(f"Video Spice: could not find overlay GIF at {GIF_PATH}", xbmc.LOGERROR)
        return

    monitor = OverlayMonitor()
    controller = OverlayController()
    player = xbmc.Player()
    addon = xbmcaddon.Addon()
    command_window = xbmcgui.Window(HOME_WINDOW_ID)
    last_request = command_window.getProperty(NEXT_SPICE_PROPERTY)
    rotation = GifRotation(GIF_PATH, xbmcvfs.translatePath(addon.getAddonInfo("profile")))
    overlay_enabled = True

    xbmc.log("Video Spice: playback overlay service started", xbmc.LOGINFO)

    # Update the overlay from one loop so playback callbacks cannot race with GUI changes.
    try:
        while not monitor.abortRequested():
            if monitor.settings_changed.is_set():
                monitor.settings_changed.clear()
                overlay_enabled = addon.getSettingBool("overlay_enabled")
                selected_spice = BUILTIN_SPICE_PATHS.get(addon.getSettingInt("builtin_spice"), GIF_PATH)
                rotation.default_gif = selected_spice if xbmcvfs.exists(selected_spice) else GIF_PATH
                rotation_folder = addon.getSettingString("rotation_folder") or MEDIA_PATH
                rotation.configure(
                    addon.getSettingInt("rotation_mode"),
                    rotation_folder,
                    addon.getSettingInt("rotation_interval"),
                )
            visible = (
                overlay_enabled
                and player.isPlayingVideo()
                and xbmcgui.getCurrentWindowId() == FULLSCREEN_VIDEO_WINDOW_ID
            )
            request = command_window.getProperty(NEXT_SPICE_PROPERTY)
            if request != last_request:
                last_request = request
                if visible and not rotation.advance():
                    selected = addon.getSettingInt("builtin_spice")
                    next_spice = (selected + 1) % len(BUILTIN_SPICE_PATHS)
                    next_path = BUILTIN_SPICE_PATHS[next_spice]
                    if xbmcvfs.exists(next_path) and addon.setSettingInt("builtin_spice", next_spice):
                        rotation.default_gif = next_path
            gif_path = rotation.update(visible)
            if visible:
                controller.show(gif_path)
            else:
                controller.hide()
            if monitor.waitForAbort(0.25):
                break
    finally:
        controller.hide()
        xbmc.log("Video Spice: playback overlay service stopped", xbmc.LOGINFO)


if __name__ == "__main__":
    run()
