"""Content cleaner module for WeChat articles."""

from bs4 import BeautifulSoup, Tag
from typing import Optional
import re


class ContentCleaner:
    """Clean and format WeChat article content for reMarkable 2."""

    # Elements to remove completely
    REMOVE_TAGS = [
        "script",
        "style",
        "iframe",
        "video",
        "audio",
        "svg",
        "canvas",
        "noscript",
        "form",
        "input",
        "button",
        "select",
        "textarea",
    ]

    # Classes that indicate ads or unwanted content
    REMOVE_CLASSES = [
        "qr_code",
        "reward",
        "like_btn",
        "share_btn",
        "comment",
        "advertisement",
        "ad-",
        "weui-btn",
        "weui-dialog",
        "original_panel",
        "reward_qrcode",
    ]

    # IDs to remove
    REMOVE_IDS = [
        "js_pc_qr_code",
        "js_sponsor_ad",
        "js_tags",
        "js_toobar",
        "js_reward_panel",
    ]

    def __init__(self, content_element: Optional[Tag]):
        self.content = content_element
        self.cleaned_html: str = ""

    def clean(self) -> str:
        """Clean the content and return formatted HTML."""
        if not self.content:
            return ""

        # Work on a copy
        soup = BeautifulSoup(str(self.content), "lxml")
        content = soup.body if soup.body else soup

        # Remove unwanted tags
        self._remove_tags(content)

        # Remove elements with unwanted classes
        self._remove_by_class(content)

        # Remove elements with unwanted IDs
        self._remove_by_id(content)

        # Clean inline styles but keep essential ones
        self._clean_styles(content)

        # Handle images
        self._process_images(content)

        # Clean empty elements
        self._remove_empty_elements(content)

        # Get cleaned HTML
        self.cleaned_html = str(content)

        return self.cleaned_html

    def _remove_tags(self, content: Tag) -> None:
        """Remove unwanted tags completely."""
        for tag_name in self.REMOVE_TAGS:
            for tag in content.find_all(tag_name):
                tag.decompose()

    def _remove_by_class(self, content: Tag) -> None:
        """Remove elements with unwanted classes."""
        for class_pattern in self.REMOVE_CLASSES:
            # Find elements containing the class pattern
            for element in content.find_all(class_=re.compile(class_pattern, re.I)):
                element.decompose()

    def _remove_by_id(self, content: Tag) -> None:
        """Remove elements with specific IDs."""
        for id_name in self.REMOVE_IDS:
            element = content.find(id=id_name)
            if element:
                element.decompose()

    def _clean_styles(self, content: Tag) -> None:
        """Clean inline styles, keeping only essential ones."""
        for element in content.find_all(True):
            if element.has_attr("style"):
                style = element["style"]
                # Keep only text alignment and basic formatting
                new_style_parts = []

                if "text-align" in style:
                    match = re.search(r"text-align:\s*([^;]+)", style)
                    if match:
                        new_style_parts.append(f"text-align: {match.group(1).strip()}")

                if "font-weight" in style and "bold" in style:
                    new_style_parts.append("font-weight: bold")

                if "font-style" in style and "italic" in style:
                    new_style_parts.append("font-style: italic")

                if new_style_parts:
                    element["style"] = "; ".join(new_style_parts)
                else:
                    del element["style"]

            # Remove other unnecessary attributes
            attrs_to_remove = [
                "data-src",
                "data-ratio",
                "data-type",
                "data-w",
                "data-s",
                "data-croporisrc",
                "data-cropx1",
                "data-cropx2",
                "data-cropy1",
                "data-cropy2",
                "data-backw",
                "data-backh",
            ]
            for attr in attrs_to_remove:
                if element.has_attr(attr):
                    del element[attr]

    def _process_images(self, content: Tag) -> None:
        """Process images - convert data-src to src, handle lazy loading."""
        for img in content.find_all("img"):
            # WeChat uses data-src for lazy loading
            if img.has_attr("data-src") and not img.get("src"):
                img["src"] = img["data-src"]

            # Remove width/height attributes for responsive images
            for attr in ["width", "height", "data-src"]:
                if img.has_attr(attr):
                    del img[attr]

            # Add alt text if missing
            if not img.get("alt"):
                img["alt"] = "Article image"

            # Add style for max-width
            img["style"] = "max-width: 100%; height: auto;"

    def _remove_empty_elements(self, content: Tag) -> None:
        """Remove empty paragraphs and divs."""
        for tag_name in ["p", "div", "span", "section"]:
            for element in content.find_all(tag_name):
                # Check if element is empty (no text, no images)
                if not element.get_text(strip=True) and not element.find("img"):
                    element.decompose()

    def get_text_only(self) -> str:
        """Get plain text content."""
        if not self.content:
            return ""

        return self.content.get_text(separator="\n", strip=True)
