import json
import os
import requests
import time

class PostsProvider:
    def __init__(self, filename="data.json", max_retries=1, delay=1):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self._file_path = os.path.join(desktop, filename)
        self._cache = None
        self.max_retries = max_retries
        self.delay = delay
        self._load_and_cache_posts()

    def _load_from_api(self):
        for attempt in range(1, self.max_retries + 1):
            print(f"[PostsProvider] Attempt {attempt} to contact server...")
            try:
                response = requests.get(
                    "https://jsonplaceholder.typicode.com/posts",
                    timeout=3
                )
                response.raise_for_status()
                print(f"[PostsProvider] Success on attempt {attempt}!")
                return response.json()[:10]
            except Exception as e:
                print(f"[PostsProvider] Attempt {attempt} failed: {e}")
                if attempt < self.max_retries:
                    print(f"[PostsProvider] Retrying in {self.delay}s...")
                    time.sleep(self.delay)
        print("[PostsProvider] All attempts failed. Switching to local storage...")
        return None

    def _load_from_file(self):
        try:
            print(f"[PostsProvider] Loading posts from local file: {self._file_path}")
            with open(self._file_path, "r", encoding="utf-8") as f:
                posts = json.load(f)
            print("[PostsProvider] Successfully loaded posts from local file.")
            return posts[:10]
        except Exception as e:
            print(f"[PostsProvider] Failed to load local file: {e}")
            return []

    def _load_and_cache_posts(self):
        if self._cache is None:
            posts = self._load_from_api()
            if posts is None:
                posts = self._load_from_file()
            self._cache = posts

    def _get_first_ten_posts(self):
        return self._cache

    def get_posts_for_processing(self):
        return self._get_first_ten_posts()
