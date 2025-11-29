"""Word document generator module optimized for reMarkable devices."""

from docx import Document
from docx.shared import Pt, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from bs4 import BeautifulSoup, NavigableString, Tag
from typing import Dict, Any, Optional
import os
import re
import requests
from io import BytesIO
from datetime import datetime


def set_run_font(run, western_font: str = "Georgia", chinese_font: str = "SimSun", size: Pt = None):
    """Set font for a run with proper Chinese support."""
    run.font.name = western_font
    if size:
        run.font.size = size

    # Set East Asian font for Chinese characters
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)

    rFonts.set(qn('w:ascii'), western_font)
    rFonts.set(qn('w:hAnsi'), western_font)
    rFonts.set(qn('w:eastAsia'), chinese_font)
    rFonts.set(qn('w:cs'), western_font)


# Device presets for Word
DEVICE_PRESETS = {
    "rm2": {
        "name": "reMarkable 2",
        "page_width": Mm(157),
        "page_height": Mm(209),
        "margin_top": Mm(15),
        "margin_bottom": Mm(15),
        "margin_left": Mm(12),
        "margin_right": Mm(12),
        "font_size": Pt(11),
        "title_size": Pt(18),
        "h1_size": Pt(16),
        "h2_size": Pt(14),
        "h3_size": Pt(12),
        "western_font": "Georgia",
        "chinese_font": "SimSun",  # 宋体
    },
    "paper_pro": {
        "name": "reMarkable Paper Pro",
        "page_width": Mm(196),
        "page_height": Mm(261),
        "margin_top": Mm(18),
        "margin_bottom": Mm(18),
        "margin_left": Mm(15),
        "margin_right": Mm(15),
        "font_size": Pt(12),
        "title_size": Pt(20),
        "h1_size": Pt(18),
        "h2_size": Pt(16),
        "h3_size": Pt(14),
        "western_font": "Georgia",
        "chinese_font": "SimSun",  # 宋体
    },
}


class DocxGenerator:
    """Generate Word documents optimized for reMarkable e-readers."""

    def __init__(self, output_dir: str = "./output", device: str = "paper_pro"):
        """Initialize Word document generator.

        Args:
            output_dir: Directory to save generated documents
            device: Device preset - "rm2" for reMarkable 2, "paper_pro" for Paper Pro
        """
        self.output_dir = output_dir
        self.device = device

        if device not in DEVICE_PRESETS:
            raise ValueError(f"Unknown device: {device}. Available: {list(DEVICE_PRESETS.keys())}")

        self.preset = DEVICE_PRESETS[device]
        os.makedirs(output_dir, exist_ok=True)

    def generate(
        self,
        article_data: Dict[str, Any],
        cleaned_html: str,
        output_filename: Optional[str] = None,
    ) -> str:
        """Generate Word document from article data and cleaned HTML.

        Args:
            article_data: Dictionary containing title, author, publish_time, url
            cleaned_html: Cleaned HTML content
            output_filename: Optional custom filename (without extension)

        Returns:
            Path to generated Word document
        """
        doc = Document()

        # Set page size and margins
        self._setup_page(doc)

        # Setup styles
        self._setup_styles(doc)

        # Add title
        title = article_data.get("title", "Untitled")
        title_para = doc.add_paragraph()
        title_run = title_para.add_run(title)
        title_run.bold = True
        set_run_font(
            title_run,
            western_font=self.preset["western_font"],
            chinese_font=self.preset["chinese_font"],
            size=self.preset["title_size"]
        )
        title_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        title_para.space_after = Pt(6)

        # Add meta info
        author = article_data.get("author", "")
        publish_time = article_data.get("publish_time", "")
        if author or publish_time:
            meta_para = doc.add_paragraph()
            meta_text = " | ".join(filter(None, [author, publish_time]))
            meta_run = meta_para.add_run(meta_text)
            meta_run.font.size = Pt(9)
            meta_run.font.color.rgb = RGBColor(128, 128, 128)
            meta_para.space_after = Pt(12)

        # Add separator line
        self._add_horizontal_line(doc)

        # Parse and add content
        self._parse_html_content(doc, cleaned_html)

        # Add footer
        self._add_footer(doc, article_data.get("url", ""))

        # Generate filename
        if not output_filename:
            safe_title = "".join(c for c in title if c.isalnum() or c in " -_").strip()
            safe_title = safe_title[:50]
            if not safe_title:
                safe_title = "article"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{safe_title}_{timestamp}"

        output_path = os.path.join(self.output_dir, f"{output_filename}.docx")
        doc.save(output_path)

        return output_path

    def _setup_page(self, doc: Document) -> None:
        """Setup page size and margins."""
        section = doc.sections[0]
        section.page_width = self.preset["page_width"]
        section.page_height = self.preset["page_height"]
        section.top_margin = self.preset["margin_top"]
        section.bottom_margin = self.preset["margin_bottom"]
        section.left_margin = self.preset["margin_left"]
        section.right_margin = self.preset["margin_right"]

    def _setup_styles(self, doc: Document) -> None:
        """Setup document styles with proper Chinese font support."""
        # Normal style
        style = doc.styles["Normal"]
        font = style.font
        font.name = self.preset["western_font"]
        font.size = self.preset["font_size"]

        # Set East Asian font
        rPr = style._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = OxmlElement('w:rFonts')
            rPr.insert(0, rFonts)

        rFonts.set(qn('w:ascii'), self.preset["western_font"])
        rFonts.set(qn('w:hAnsi'), self.preset["western_font"])
        rFonts.set(qn('w:eastAsia'), self.preset["chinese_font"])

        style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        style.paragraph_format.space_after = Pt(8)

    def _add_horizontal_line(self, doc: Document) -> None:
        """Add a horizontal line."""
        para = doc.add_paragraph()
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(12)

        # Create bottom border
        pPr = para._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '333333')
        pBdr.append(bottom)
        pPr.append(pBdr)

    def _parse_html_content(self, doc: Document, html: str) -> None:
        """Parse HTML and add content to document."""
        soup = BeautifulSoup(html, "lxml")
        body = soup.body if soup.body else soup

        current_para = None

        for element in body.children:
            if isinstance(element, NavigableString):
                text = str(element).strip()
                if text:
                    if current_para is None:
                        current_para = doc.add_paragraph()
                    current_para.add_run(text)
            elif isinstance(element, Tag):
                current_para = self._process_element(doc, element, current_para)

    def _process_element(
        self, doc: Document, element: Tag, current_para: Optional[Any] = None
    ) -> Optional[Any]:
        """Process an HTML element and add to document."""
        tag_name = element.name.lower() if element.name else ""

        # Headings
        if tag_name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            para = doc.add_paragraph()
            run = para.add_run(element.get_text(strip=True))
            run.bold = True

            size_map = {
                "h1": self.preset["h1_size"],
                "h2": self.preset["h2_size"],
                "h3": self.preset["h3_size"],
            }
            set_run_font(
                run,
                western_font=self.preset["western_font"],
                chinese_font=self.preset["chinese_font"],
                size=size_map.get(tag_name, self.preset["font_size"])
            )
            para.space_before = Pt(12)
            para.space_after = Pt(6)
            return None

        # Paragraphs
        elif tag_name == "p":
            para = doc.add_paragraph()
            self._add_inline_content(para, element)
            para.paragraph_format.first_line_indent = Pt(24)  # 2em indent
            return None

        # Lists
        elif tag_name in ["ul", "ol"]:
            for li in element.find_all("li", recursive=False):
                para = doc.add_paragraph(style="List Bullet" if tag_name == "ul" else "List Number")
                self._add_inline_content(para, li)
            return None

        # Blockquote
        elif tag_name == "blockquote":
            para = doc.add_paragraph()
            para.paragraph_format.left_indent = Pt(24)
            run = para.add_run(element.get_text(strip=True))
            run.italic = True
            set_run_font(
                run,
                western_font=self.preset["western_font"],
                chinese_font=self.preset["chinese_font"],
                size=self.preset["font_size"]
            )
            para.paragraph_format.space_before = Pt(6)
            para.paragraph_format.space_after = Pt(6)
            return None

        # Images
        elif tag_name == "img":
            src = element.get("src") or element.get("data-src")
            if src:
                self._add_image(doc, src)
            return None

        # Div/Section - process children
        elif tag_name in ["div", "section", "article", "span"]:
            for child in element.children:
                if isinstance(child, Tag):
                    current_para = self._process_element(doc, child, current_para)
                elif isinstance(child, NavigableString):
                    text = str(child).strip()
                    if text:
                        if current_para is None:
                            current_para = doc.add_paragraph()
                        current_para.add_run(text)
            return current_para

        # Pre/Code
        elif tag_name in ["pre", "code"]:
            para = doc.add_paragraph()
            run = para.add_run(element.get_text())
            run.font.name = "Courier New"
            run.font.size = Pt(9)
            return None

        # Break
        elif tag_name == "br":
            if current_para:
                current_para.add_run("\n")
            return current_para

        # Horizontal rule
        elif tag_name == "hr":
            self._add_horizontal_line(doc)
            return None

        # Default: try to get text
        else:
            text = element.get_text(strip=True)
            if text:
                para = doc.add_paragraph()
                para.add_run(text)
            return None

    def _add_inline_content(self, para: Any, element: Tag) -> None:
        """Add inline content with formatting and proper Chinese font support."""
        for child in element.children:
            if isinstance(child, NavigableString):
                text = str(child)
                if text.strip():
                    run = para.add_run(text)
                    set_run_font(
                        run,
                        western_font=self.preset["western_font"],
                        chinese_font=self.preset["chinese_font"]
                    )
            elif isinstance(child, Tag):
                tag_name = child.name.lower() if child.name else ""
                text = child.get_text()

                if tag_name in ["strong", "b"]:
                    run = para.add_run(text)
                    run.bold = True
                    set_run_font(
                        run,
                        western_font=self.preset["western_font"],
                        chinese_font=self.preset["chinese_font"]
                    )
                elif tag_name in ["em", "i"]:
                    run = para.add_run(text)
                    run.italic = True
                    set_run_font(
                        run,
                        western_font=self.preset["western_font"],
                        chinese_font=self.preset["chinese_font"]
                    )
                elif tag_name == "a":
                    run = para.add_run(text)
                    run.underline = True
                    set_run_font(
                        run,
                        western_font=self.preset["western_font"],
                        chinese_font=self.preset["chinese_font"]
                    )
                elif tag_name == "code":
                    run = para.add_run(text)
                    run.font.name = "Courier New"
                    run.font.size = Pt(9)
                elif tag_name == "br":
                    para.add_run("\n")
                elif tag_name == "img":
                    pass  # Skip inline images
                else:
                    # Recursively process nested elements
                    self._add_inline_content(para, child)

    def _add_image(self, doc: Document, src: str) -> None:
        """Download and add image to document."""
        try:
            # Download image
            headers = {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            }
            response = requests.get(src, headers=headers, timeout=10)
            response.raise_for_status()

            image_stream = BytesIO(response.content)

            # Add image with max width constraint
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Calculate max width based on page margins
            max_width = self.preset["page_width"] - self.preset["margin_left"] - self.preset["margin_right"]

            run = para.add_run()
            run.add_picture(image_stream, width=max_width)

        except Exception as e:
            # If image fails, add placeholder text
            para = doc.add_paragraph()
            run = para.add_run(f"[Image: {src[:50]}...]")
            run.font.color.rgb = RGBColor(128, 128, 128)
            run.font.size = Pt(9)

    def _add_footer(self, doc: Document, url: str) -> None:
        """Add footer with source info."""
        self._add_horizontal_line(doc)

        # Source
        if url:
            para = doc.add_paragraph()
            run = para.add_run(f"Source: {url}")
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(128, 128, 128)

        # Generated info
        para = doc.add_paragraph()
        run = para.add_run(
            f"Generated for {self.preset['name']} on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(128, 128, 128)
