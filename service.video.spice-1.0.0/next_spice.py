from time import monotonic_ns

import xbmcgui


HOME_WINDOW_ID = 10000
NEXT_SPICE_PROPERTY = "service.video.spice.next_spice"


if __name__ == "__main__":
    xbmcgui.Window(HOME_WINDOW_ID).setProperty(NEXT_SPICE_PROPERTY, str(monotonic_ns()))
