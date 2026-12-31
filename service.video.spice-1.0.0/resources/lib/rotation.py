import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import xbmc
import xbmcvfs


STARTUP = 1
TIMED = 2


def filename_key(filename):
    return filename.casefold(), filename


def next_gif(folder, previous):
    try:
        _, files = xbmcvfs.listdir(folder)
    except (OSError, RuntimeError):
        xbmc.log("Video Spice: could not read the selected GIF folder", xbmc.LOGDEBUG)
        return None

    gifs = sorted((name for name in files if name.lower().endswith(".gif")), key=filename_key)
    if not gifs:
        return None
    if previous is None:
        return gifs[0]

    previous_key = filename_key(previous)
    return next((name for name in gifs if filename_key(name) > previous_key), gifs[0])


class GifRotation:
    def __init__(self, default_gif, profile):
        self.default_gif = default_gif
        self.state_path = Path(profile) / "gif-rotation.json"
        self.mode = 0
        self.folder = ""
        self.interval = 30
        self.filename = None
        self.elapsed = 0.0
        self.last_visible_at = None

    def configure(self, mode, folder, interval):
        interval = max(1, min(interval, 3600))
        if (mode, folder, interval) == (self.mode, self.folder, self.interval):
            return

        self.interval = interval
        self.elapsed = 0.0
        self.last_visible_at = None
        if (mode, folder) == (self.mode, self.folder):
            return

        self.mode, self.folder = mode, folder
        self.filename = None
        if not folder or mode not in (STARTUP, TIMED):
            return

        previous = self._read_last_selection() if mode == STARTUP else None
        self.filename = next_gif(folder, previous)
        if mode == STARTUP and self.filename is not None:
            self._save_selection()

    def advance(self):
        if not self.folder or self.mode not in (STARTUP, TIMED):
            return False

        self.filename = next_gif(self.folder, self.filename)
        self.elapsed = 0.0
        self.last_visible_at = None
        if self.mode == STARTUP and self.filename is not None:
            self._save_selection()
        return self.filename is not None

    def update(self, visible):
        if visible and self.mode == TIMED and self.folder:
            now = monotonic()
            if self.last_visible_at is not None:
                self.elapsed += now - self.last_visible_at
                if self.elapsed >= self.interval:
                    self.filename = next_gif(self.folder, self.filename)
                    self.elapsed %= self.interval
                    now = monotonic()
            self.last_visible_at = now
        else:
            self.last_visible_at = None

        if self.filename is None:
            return self.default_gif
        if "://" in self.folder:
            return self.folder.rstrip("/") + "/" + self.filename
        return os.path.join(self.folder, self.filename)

    def _read_last_selection(self):
        try:
            previous = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if isinstance(previous, dict) and previous.get("folder") == self.folder:
            filename = previous.get("filename")
            if isinstance(filename, str):
                return filename
        return None

    def _save_selection(self):
        selection = {"folder": self.folder, "filename": self.filename}
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=self.state_path.parent) as temp_dir:
                staged = Path(temp_dir) / self.state_path.name
                staged.write_text(json.dumps(selection), encoding="utf-8")
                staged.replace(self.state_path)
        except OSError:
            xbmc.log("Video Spice: could not save the startup GIF selection", xbmc.LOGDEBUG)
