# WallpaperManager.py
import ctypes
import os
import tempfile
from ctypes import wintypes
from PIL import Image

SPI_SETDESKWALLPAPER = 20
SPI_GETDESKWALLPAPER = 0x0073
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDWININICHANGE = 0x02
SPIF_FLAGS = SPIF_UPDATEINIFILE | SPIF_SENDWININICHANGE


class WallpaperManager:
    def __init__(self):
        self._original_path = None        # original path returned by SPI_GETDESKWALLPAPER
        self._original_bmp_fallback = None
        self._black_bmp = os.path.abspath(".__black_wallpaper.bmp")  # small temp bmp in cwd

    def _get_current_wallpaper(self):
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.user32.SystemParametersInfoW(
            SPI_GETDESKWALLPAPER, ctypes.sizeof(buf), buf, 0
        )
        return buf.value

    def _apply_wallpaper(self, path):
        # Use SystemParametersInfoW to apply wallpaper (path should point to a file Windows accepts)
        return ctypes.windll.user32.SystemParametersInfoW(
            SPI_SETDESKWALLPAPER, 0, path, SPIF_FLAGS
        )

    def _ensure_black_bmp(self):
        # create a 1x1 black BMP if it does not exist
        if os.path.exists(self._black_bmp):
            return self._black_bmp
        img = Image.new("RGB", (1, 1), (0, 0, 0))
        img.save(self._black_bmp, "BMP")
        return self._black_bmp

    def _convert_to_bmp(self, src_path):
        # convert image to BMP and return path to the bmp (saved in temp)
        if not src_path or not os.path.exists(src_path):
            return None
        ext = os.path.splitext(src_path)[1].lower()
        if ext == ".bmp":
            return src_path
        try:
            img = Image.open(src_path)
            tmp = os.path.join(tempfile.gettempdir(), f"orig_wallpaper_{os.getpid()}.bmp")
            img.save(tmp, "BMP")
            return tmp
        except Exception:
            return None

    # ------------------------
    # Public method: set black wallpaper
    # ------------------------
    def set_black_background(self):
        # read and save the currently applied wallpaper (Windows' current choice)
        if self._original_path is None:
            self._original_path = self._get_current_wallpaper()

        black_bmp = self._ensure_black_bmp()

        ok = self._apply_wallpaper(black_bmp)
        if not ok:
            raise RuntimeError("Failed to set black wallpaper using SystemParametersInfoW().")
        return True

    # ------------------------
    # Public method: restore original
    # ------------------------
    def restore_original_background(self):
        if not self._original_path:
            # nothing saved
            return False

        # Fast path: try to apply exactly the saved path first
        tried_paths = []

        try_path = self._original_path
        tried_paths.append(try_path)
        ok = False
        if try_path and os.path.exists(try_path):
            ok = self._apply_wallpaper(try_path)

        # If that failed (or the file doesn't exist), try TranscodedWallpaper location used by Windows
        if not ok:
            appdata = os.getenv("APPDATA")
            if appdata:
                trans = os.path.join(appdata, r"Microsoft\Windows\Themes\TranscodedWallpaper")
                tried_paths.append(trans)
                if os.path.exists(trans):
                    ok = self._apply_wallpaper(trans)

        # If still not OK, convert original (if available) to BMP and try that (fallback)
        if not ok and os.path.exists(self._original_path):
            bmp = self._convert_to_bmp(self._original_path)
            tried_paths.append(bmp)
            if bmp and os.path.exists(bmp):
                ok = self._apply_wallpaper(bmp)
                if ok:
                    # remember bmp so user can restore again if needed
                    self._original_bmp_fallback = bmp

        # Final fallback: just restore a system default BMP (very unlikely)
        if not ok:
            # try a known Windows wallpaper location: usually exists on Windows installations
            sys_bmp = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), r"Web\Wallpaper\Windows\img0.bmp")
            tried_paths.append(sys_bmp)
            if os.path.exists(sys_bmp):
                ok = self._apply_wallpaper(sys_bmp)

        if not ok:
            # we failed to restore; report what we tried
            raise RuntimeError(f"Failed to restore wallpaper. Tried: {tried_paths}")

        return True
