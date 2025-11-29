"""PDF generator module optimized for reMarkable devices."""

from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
from typing import Dict, Any, Optional
import os
from datetime import datetime


# Device presets
DEVICE_PRESETS = {
    "rm2": {
        "name": "reMarkable 2",
        "screen_inches": 10.3,
        "resolution": (1872, 1404),
        "page_size": "157mm 209mm",
        "margin": "15mm 12mm 15mm 12mm",
        "content_width": "600px",
        "font_size": "11pt",
        "title_size": "18pt",
    },
    "paper_pro": {
        "name": "reMarkable Paper Pro",
        "screen_inches": 11.8,
        "resolution": (2160, 1620),
        "page_size": "180mm 240mm",
        "margin": "5mm 10mm 5mm 10mm",  # 上下边距极小(5mm)，左右保留(10mm)
        "content_width": "100%",
        "font_size": "16pt",  # 正文字体加大到16pt
        "title_size": "26pt",  # 标题字体加大
    },
}


class RM2PDFGenerator:
    """Generate PDF optimized for reMarkable e-readers.

    Supported devices:
    - reMarkable 2: 10.3 inch, 1872 x 1404 pixels, ~140 x 187 mm
    - reMarkable Paper Pro: 11.8 inch, 2160 x 1620 pixels, ~180 x 240 mm
    """

    # Base CSS template
    CSS_TEMPLATE = """
    @page {{
        size: {page_size};
        margin: {margin};
    }}

    * {{
        box-sizing: border-box;
    }}

    body {{
        font-family: "Georgia", "Noto Serif CJK SC", "Noto Serif SC", "Source Han Serif SC", "STSong", serif;
        font-size: {font_size};
        line-height: 1.7;
        color: #000;
        background: #fff;
        max-width: {content_width};
        margin: 0 auto;
        padding: 0;
        text-rendering: optimizeLegibility;
        -webkit-font-smoothing: antialiased;
    }}

    /* Article header */
    .article-header {{
        margin-bottom: 2em;
        padding-bottom: 1em;
        border-bottom: 1px solid #333;
    }}

    .article-title {{
        font-size: {title_size};
        font-weight: bold;
        line-height: 1.3;
        margin: 0 0 0.5em 0;
        color: #000;
    }}

    .article-meta {{
        font-size: 9pt;
        color: #555;
        margin: 0;
    }}

    .article-meta span {{
        margin-right: 1.5em;
    }}

    /* Main content */
    .article-content {{
        text-align: justify;
    }}

    /* Headings */
    h1, h2, h3, h4, h5, h6 {{
        font-weight: bold;
        line-height: 1.3;
        margin-top: 1.5em;
        margin-bottom: 0.5em;
        page-break-after: avoid;
    }}

    h1 {{ font-size: 16pt; }}
    h2 {{ font-size: 14pt; }}
    h3 {{ font-size: 12pt; }}
    h4, h5, h6 {{ font-size: 11pt; }}

    /* Paragraphs */
    p {{
        margin: 0 0 1em 0;
        text-indent: 2em;
        orphans: 3;
        widows: 3;
    }}

    p:first-of-type {{
        text-indent: 0;
    }}

    /* Lists */
    ul, ol {{
        margin: 1em 0;
        padding-left: 2em;
    }}

    li {{
        margin-bottom: 0.5em;
    }}

    /* Blockquotes */
    blockquote {{
        margin: 1em 0;
        padding: 0.5em 1em;
        border-left: 3px solid #333;
        background: #f9f9f9;
        font-style: italic;
    }}

    /* Code blocks */
    pre, code {{
        font-family: "Courier New", "Source Code Pro", monospace;
        font-size: 9pt;
        background: #f5f5f5;
    }}

    pre {{
        padding: 1em;
        overflow-x: auto;
        white-space: pre-wrap;
        word-wrap: break-word;
    }}

    code {{
        padding: 0.2em 0.4em;
    }}

    /* Images */
    img {{
        max-width: 100%;
        height: auto;
        display: block;
        margin: 1em auto;
        page-break-inside: avoid;
    }}

    /* Figure captions */
    figcaption {{
        font-size: 9pt;
        text-align: center;
        color: #555;
        margin-top: 0.5em;
    }}

    /* Tables */
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 1em 0;
        font-size: 10pt;
    }}

    th, td {{
        border: 1px solid #333;
        padding: 0.5em;
        text-align: left;
    }}

    th {{
        background: #f0f0f0;
        font-weight: bold;
    }}

    /* Links - for e-ink, underline is more visible than color */
    a {{
        color: #000;
        text-decoration: underline;
    }}

    /* Strong/Bold */
    strong, b {{
        font-weight: bold;
    }}

    /* Emphasis/Italic */
    em, i {{
        font-style: italic;
    }}

    /* Horizontal rule */
    hr {{
        border: none;
        border-top: 1px solid #333;
        margin: 2em 0;
    }}

    /* Footer */
    .article-footer {{
        margin-top: 3em;
        padding-top: 1em;
        border-top: 1px solid #333;
        font-size: 8pt;
        color: #666;
    }}

    /* Page breaks */
    .page-break {{
        page-break-before: always;
    }}

    /* Avoid breaks inside important elements */
    h1, h2, h3, h4, h5, h6,
    img, table, figure, blockquote {{
        page-break-inside: avoid;
    }}

    /* WeChat specific elements */
    section {{
        display: block;
    }}

    /* Remove WeChat specific styling artifacts */
    [data-tools], [data-id] {{
        all: unset;
        display: block;
    }}
    """

    def __init__(self, output_dir: str = "./output", device: str = "paper_pro", custom_options: dict = None):
        """Initialize PDF generator.

        Args:
            output_dir: Directory to save generated PDFs
            device: Device preset - "rm2" for reMarkable 2, "paper_pro" for Paper Pro
            custom_options: Optional dict to override preset values (font_size, title_size, margin, page_size)
        """
        self.output_dir = output_dir
        self.device = device
        self.font_config = FontConfiguration()

        # Get device preset
        if device not in DEVICE_PRESETS:
            raise ValueError(f"Unknown device: {device}. Available: {list(DEVICE_PRESETS.keys())}")

        self.preset = DEVICE_PRESETS[device].copy()

        # Apply custom options if provided
        if custom_options:
            self.preset.update(custom_options)

        # Generate CSS from template
        self.css = self.CSS_TEMPLATE.format(**self.preset)

        # Create output directory if not exists
        os.makedirs(output_dir, exist_ok=True)

    def generate(
        self,
        article_data: Dict[str, Any],
        cleaned_html: str,
        output_filename: Optional[str] = None,
    ) -> str:
        """Generate PDF from article data and cleaned HTML.

        Args:
            article_data: Dictionary containing title, author, publish_time, url
            cleaned_html: Cleaned HTML content
            output_filename: Optional custom filename (without extension)

        Returns:
            Path to generated PDF file
        """
        # Build complete HTML document
        html_content = self._build_html_document(article_data, cleaned_html)

        # Generate filename if not provided
        if not output_filename:
            title = article_data.get("title", "article")
            # Clean filename
            safe_title = "".join(c for c in title if c.isalnum() or c in " -_").strip()
            safe_title = safe_title[:50]  # Limit length
            if not safe_title:
                safe_title = "article"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{safe_title}_{timestamp}"

        output_path = os.path.join(self.output_dir, f"{output_filename}.pdf")

        # Generate PDF
        html = HTML(string=html_content)
        css = CSS(string=self.css, font_config=self.font_config)

        html.write_pdf(output_path, stylesheets=[css], font_config=self.font_config)

        return output_path

    def _build_html_document(
        self, article_data: Dict[str, Any], cleaned_html: str
    ) -> str:
        """Build complete HTML document with header and footer."""
        title = article_data.get("title", "Untitled")
        author = article_data.get("author", "")
        publish_time = article_data.get("publish_time", "")
        url = article_data.get("url", "")

        # Build meta info
        meta_parts = []
        if author:
            meta_parts.append(f'<span class="author">{author}</span>')
        if publish_time:
            meta_parts.append(f'<span class="date">{publish_time}</span>')

        meta_html = " ".join(meta_parts)

        # Build document
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
</head>
<body>
    <article>
        <header class="article-header">
            <h1 class="article-title">{title}</h1>
            <p class="article-meta">{meta_html}</p>
        </header>

        <div class="article-content">
            {cleaned_html}
        </div>

        <footer class="article-footer">
            <p>Source: {url}</p>
            <p>Generated for {self.preset['name']} on {datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
        </footer>
    </article>
</body>
</html>"""

        return html
