"""WeChat article fetcher module."""

import requests
from bs4 import BeautifulSoup
import re
from typing import Optional, Dict, Any


class WeChatFetcher:
    """Fetch and parse WeChat articles."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    def __init__(self, url: str):
        self.url = url
        self.soup: Optional[BeautifulSoup] = None
        self.raw_html: str = ""

    def fetch(self) -> bool:
        """Fetch the article HTML content."""
        try:
            response = requests.get(self.url, headers=self.HEADERS, timeout=30)
            response.raise_for_status()
            response.encoding = "utf-8"
            self.raw_html = response.text
            self.soup = BeautifulSoup(self.raw_html, "lxml")
            return True
        except requests.RequestException as e:
            print(f"Failed to fetch article: {e}")
            return False

    def get_title(self) -> str:
        """Extract article title."""
        if not self.soup:
            return "Untitled"

        # Try multiple selectors for title
        selectors = [
            "h1.rich_media_title",
            "#activity-name",
            "h1",
            "title",
        ]

        for selector in selectors:
            element = self.soup.select_one(selector)
            if element:
                title = element.get_text(strip=True)
                if title:
                    return title

        return "Untitled"

    def get_author(self) -> str:
        """Extract article author."""
        if not self.soup:
            return ""

        selectors = [
            "#js_name",
            ".rich_media_meta_nickname",
            "a.weui-wa-hotarea",
        ]

        for selector in selectors:
            element = self.soup.select_one(selector)
            if element:
                author = element.get_text(strip=True)
                if author:
                    return author

        return ""

    def get_publish_time(self) -> str:
        """Extract publish time."""
        if not self.soup:
            return ""

        # Try to find publish time in script
        scripts = self.soup.find_all("script")
        for script in scripts:
            if script.string and "publish_time" in script.string:
                match = re.search(r'publish_time\s*=\s*"([^"]+)"', script.string)
                if match:
                    return match.group(1)

        # Try meta tag
        element = self.soup.select_one("#publish_time")
        if element:
            return element.get_text(strip=True)

        return ""

    def get_content_element(self) -> Optional[BeautifulSoup]:
        """Get the main content element."""
        if not self.soup:
            return None

        selectors = [
            "#js_content",
            ".rich_media_content",
            "div.rich_media_wrp",
        ]

        for selector in selectors:
            element = self.soup.select_one(selector)
            if element:
                return element

        return None

    def get_article_data(self) -> Dict[str, Any]:
        """Get all article data."""
        return {
            "title": self.get_title(),
            "author": self.get_author(),
            "publish_time": self.get_publish_time(),
            "content_element": self.get_content_element(),
            "url": self.url,
        }
