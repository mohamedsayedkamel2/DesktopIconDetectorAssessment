from PostsProvider import PostsProvider
from DataProcessor import DataProcessor
from DesktopIconFinder import DesktopIconFinder
from AppConfigManager import AppConfigManager
import pyautogui
import argparse

def main(app_name="notepad"):

    print("[Main] Fetching posts from provider...")
    provider = PostsProvider()
    posts = provider.get_posts_for_processing()
    if not posts:
        print("[Main] No posts available. Exiting.")
        return
    print(f"[Main] {len(posts)} posts fetched successfully.")

    print("[Main] Checking screen resolution...")
    screen_width, screen_height = pyautogui.size()
    if screen_height != 1080 or screen_width != 1920:
        raise Exception(f"Unsupported screen resolution: {screen_width}x{screen_height}. Expected 1920x1080.")
    print(f"[Main] Screen resolution OK: {screen_width}x{screen_height}")

    print(f"[Main] Loading configuration for '{app_name}'...")
    config_manager = AppConfigManager("apps_config.json")
    config = config_manager.get_app_config(app_name)
    print("[Main] Configuration loaded.")

    print("[Main] Locating app icon on desktop...")
    finder = DesktopIconFinder(
        template_path=config["template_path"],
        ocr_keywords=config.get("ocr_keywords", []),
        is_text_app=config.get("is_text_app", False)
    )
    app_coords = finder.get_icon_coords()
    print(f"[Main] App icon found at coordinates: {app_coords}")

    print("[Main] Preparing data processor...")
    processor = DataProcessor(
        app_icon_coords=app_coords,
        window_title=config["window_title"],
        is_text_app=config.get("is_text_app", False)
    )
    print("[Main] Data processor ready.")

    if processor.is_text_app:
        print("[Main] Processing posts in text app...")
        def formatter(post):
            return config["text_format"].format(**post)

        processor.process_items(
            items=posts,
            filename_func=lambda p: config["filename_template"].format(**p),
            formatter=formatter
        )
        print("[Main] All posts processed successfully.")
    else:
        print("[Main] Launching non-text app...")
        processor.process_items()
        print("[Main] App interaction completed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", default="notepad")
    args = parser.parse_args()
    main(app_name=args.app)
