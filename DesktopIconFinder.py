import cv2
import pytesseract
import pyautogui
import time
import os
from WallpaperManager import WallpaperManager

class DesktopIconFinder:
    def __init__(self, template_path="app_icon.png",
                 match_threshold=0.80,
                 ocr_keywords=("app",),
                 is_text_app=True):

        self.template = cv2.imread(template_path, cv2.IMREAD_COLOR)
        if self.template is None:
            raise Exception(f"Template not found: {template_path}")

        self.match_threshold = match_threshold
        self.ocr_keywords = [k.lower() for k in ocr_keywords]
        self.is_text_app = is_text_app

        self.tH, self.tW = self.template.shape[:2]

        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    def capture_desktop(self, filename="desktop.png"):
        pyautogui.hotkey("win", "d")
        time.sleep(1.0)

        abs_path = os.path.abspath(filename)
        
        wm = WallpaperManager()
        wm.set_black_background()
        img = pyautogui.screenshot()
        wm.restore_original_background()
        
        img.save(abs_path)
        return abs_path

    def _get_label_text(self, img, icon_center, crop_h_ratio=0.25):
        cx, cy = icon_center

        crop_h = int(self.tH * crop_h_ratio)
        x1 = max(cx - self.tW // 2, 0)
        x2 = min(cx + self.tW // 2, img.shape[1])
        y1 = min(cy + self.tH // 2, img.shape[0])
        y2 = min(y1 + crop_h, img.shape[0])

        crop = img[y1:y2, x1:x2]
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        gray = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY)[1]

        return pytesseract.image_to_string(gray).lower().strip()

    def find_icon(self, screenshot_path):
        img = cv2.imread(screenshot_path)
        if img is None:
            raise Exception(f"Could not load screenshot: {screenshot_path}")

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        tpl_gray = cv2.cvtColor(self.template, cv2.COLOR_BGR2GRAY)

        result = cv2.matchTemplate(gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val < self.match_threshold:
            raise Exception("No such icon was found!")

        cx = max_loc[0] + self.tW // 2
        cy = max_loc[1] + self.tH // 2

        if self.is_text_app:
            label = self._get_label_text(img, (cx, cy))
            for kw in self.ocr_keywords:
                if kw in label:
                    return (cx, cy)
            print("OCR detected:", label)
            raise Exception("Icon found but OCR text didn't match expected keywords.")
        else:
            return (cx, cy)

    def get_icon_coords(self):
        screenshot = self.capture_desktop()
        return self.find_icon(screenshot)
