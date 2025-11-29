import os
import time
import pyautogui

class DataProcessor:
    def __init__(self, app_icon_coords, window_title, save_dir=None, is_text_app=False):
        if save_dir is None:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            save_dir = os.path.join(desktop, "tjm-project")

        save_dir = os.path.expanduser(save_dir)
        os.makedirs(save_dir, exist_ok=True)

        self.save_dir = save_dir
        self.app_icon_coords = app_icon_coords
        self.window_title = window_title
        self.is_text_app = is_text_app

    def _wait_for_window(self, timeout=2):
        start = time.time()
        while time.time() - start < timeout:
            wins = pyautogui.getWindowsWithTitle(self.window_title)
            if wins:
                return wins[0]
            time.sleep(0.2)
        raise TimeoutError(f"{self.window_title} window did not appear")

    def _open_app(self):
        pyautogui.doubleClick(self.app_icon_coords)
        time.sleep(0.7)
        win = self._wait_for_window()
        win.activate()
        time.sleep(0.3)
        return win

    def _type_and_save_text(self, text, filename):
        pyautogui.typewrite(text)
        time.sleep(0.5)
        pyautogui.hotkey("ctrl", "s")
        time.sleep(0.5)
        filepath = os.path.join(self.save_dir, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
        pyautogui.typewrite(filepath)
        pyautogui.press("enter")
        time.sleep(0.5)

    def _close_app(self):
        pyautogui.hotkey("alt", "f4")
        time.sleep(0.5)

    def process_items(self, items=None, filename_func=None, formatter=str):
        if not self.is_text_app:
            self._open_app()
            self._close_app()
            return

        # If it is a text app, process items normally
        if items is None or filename_func is None:
            raise ValueError("items and filename_func must be provided for text apps")

        for item in items:
            self._open_app()
            text = formatter(item)
            filename = filename_func(item)
            self._type_and_save_text(text, filename)
            self._close_app()
