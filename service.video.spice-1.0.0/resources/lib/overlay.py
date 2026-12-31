import os

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs


ADDON = xbmcaddon.Addon()
ADDON_PATH = xbmcvfs.translatePath(ADDON.getAddonInfo("path"))
MEDIA_PATH = os.path.join(ADDON_PATH, "resources", "media")
GIF_PATH = os.path.join(MEDIA_PATH, "ELVIRA_ADD.gif")
BUILTIN_SPICE_PATHS = {
    0: GIF_PATH,
    1: os.path.join(MEDIA_PATH, "FILM_GATE.gif"),
}

FULLSCREEN_VIDEO_WINDOW_ID = 12005
# A scale of 1.0 gives the GIF the full player window as its drawing area.
OVERLAY_SCALE = 1.0


class OverlayController:
    def __init__(self):
        self.window = None
        self.image = None
        self.gif_path = None

    def show(self, gif_path=GIF_PATH):
        if self.image is not None:
            if gif_path != self.gif_path:
                self.image.setImage(gif_path)
                self.gif_path = gif_path
            return

        # Attach to the player window so Kodi keeps handling playback input.
        window = xbmcgui.Window(FULLSCREEN_VIDEO_WINDOW_ID)
        window_width = window.getWidth()
        window_height = window.getHeight()
        if window_width <= 0 or window_height <= 0:
            return

        width = round(window_width * OVERLAY_SCALE)
        height = round(window_height * OVERLAY_SCALE)
        image = xbmcgui.ControlImage(
            (window_width - width) // 2,
            (window_height - height) // 2,
            width,
            height,
            gif_path,
            aspectRatio=2,  # Scale to fit while preserving the GIF's proportions.
        )
        window.addControl(image)
        self.window = window
        self.image = image
        self.gif_path = gif_path

    def hide(self):
        if self.image is None:
            return

        try:
            self.window.removeControl(self.image)
        except RuntimeError as error:
            xbmc.log(f"Video Spice: could not remove overlay: {error}", xbmc.LOGDEBUG)
        finally:
            self.image = None
            self.window = None
            self.gif_path = None
