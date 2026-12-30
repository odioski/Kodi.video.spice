import xbmc
import xbmcgui
import xbmcvfs

from resources.lib.overlay import FULLSCREEN_VIDEO_WINDOW_ID, GIF_PATH, OverlayController


def run():
    if not xbmcvfs.exists(GIF_PATH):
        xbmc.log(f"Video Spice: could not find overlay GIF at {GIF_PATH}", xbmc.LOGERROR)
        return

    monitor = xbmc.Monitor()
    controller = OverlayController()
    player = xbmc.Player()

    xbmc.log("Video Spice: playback overlay service started", xbmc.LOGINFO)

    # Update the overlay from one loop so playback callbacks cannot race with GUI changes.
    try:
        while not monitor.abortRequested():
            if (
                player.isPlayingVideo()
                and xbmcgui.getCurrentWindowId() == FULLSCREEN_VIDEO_WINDOW_ID
            ):
                controller.show()
            else:
                controller.hide()
            if monitor.waitForAbort(0.25):
                break
    finally:
        controller.hide()
        xbmc.log("Video Spice: playback overlay service stopped", xbmc.LOGINFO)


if __name__ == "__main__":
    run()
