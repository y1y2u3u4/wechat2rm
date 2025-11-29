#!/usr/bin/env python3
"""CLI interface for WeChat to reMarkable document converter."""

import click
import os
import sys

from fetcher import WeChatFetcher
from cleaner import ContentCleaner
from generator import RM2PDFGenerator, DEVICE_PRESETS
from docx_generator import DocxGenerator


@click.command()
@click.argument("url")
@click.option(
    "-o",
    "--output",
    default="./output",
    help="Output directory for generated files (default: ./output)",
)
@click.option(
    "-n",
    "--name",
    default=None,
    help="Custom output filename (without extension)",
)
@click.option(
    "-d",
    "--device",
    default="paper_pro",
    type=click.Choice(["rm2", "paper_pro"], case_sensitive=False),
    help="Target device: rm2 (reMarkable 2) or paper_pro (Paper Pro, default)",
)
@click.option(
    "-f",
    "--format",
    "output_format",
    default="pdf",
    type=click.Choice(["pdf", "docx", "both"], case_sensitive=False),
    help="Output format: pdf, docx, or both (default: pdf)",
)
@click.option(
    "--font-size",
    default=None,
    type=int,
    help="Custom font size in pt (e.g., 14, 16, 18)",
)
@click.option(
    "--title-size",
    default=None,
    type=int,
    help="Custom title font size in pt (e.g., 24, 26, 28)",
)
@click.option(
    "--margin-top",
    default=None,
    type=int,
    help="Top margin in mm (e.g., 5, 10, 15)",
)
@click.option(
    "--margin-bottom",
    default=None,
    type=int,
    help="Bottom margin in mm (e.g., 5, 10, 15)",
)
@click.option(
    "--margin-left",
    default=None,
    type=int,
    help="Left margin in mm (e.g., 10, 15, 20)",
)
@click.option(
    "--margin-right",
    default=None,
    type=int,
    help="Right margin in mm (e.g., 10, 15, 20)",
)
@click.option(
    "--page-width",
    default=None,
    type=int,
    help="Page width in mm (e.g., 180, 200)",
)
@click.option(
    "--page-height",
    default=None,
    type=int,
    help="Page height in mm (e.g., 240, 260)",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Enable verbose output",
)
def main(
    url: str,
    output: str,
    name: str,
    device: str,
    output_format: str,
    font_size: int,
    title_size: int,
    margin_top: int,
    margin_bottom: int,
    margin_left: int,
    margin_right: int,
    page_width: int,
    page_height: int,
    verbose: bool,
):
    """Convert WeChat article to reMarkable optimized PDF/Word document.

    URL: The WeChat article URL (mp.weixin.qq.com)

    \b
    Examples:
        # Basic usage
        python cli.py "https://mp.weixin.qq.com/s/xxxxx"

        # Custom font size
        python cli.py "https://mp.weixin.qq.com/s/xxxxx" --font-size 18

        # Custom margins (top/bottom 5mm, left/right 10mm)
        python cli.py "https://mp.weixin.qq.com/s/xxxxx" --margin-top 5 --margin-bottom 5

        # Custom page size
        python cli.py "https://mp.weixin.qq.com/s/xxxxx" --page-width 180 --page-height 240

        # Full customization
        python cli.py "https://mp.weixin.qq.com/s/xxxxx" --font-size 16 --margin-top 5 --margin-bottom 5
    """
    # Validate URL
    if "mp.weixin.qq.com" not in url and "weixin.qq.com" not in url:
        click.echo(
            click.style("Warning: ", fg="yellow")
            + "URL doesn't appear to be a WeChat article. Proceeding anyway..."
        )

    click.echo(f"Fetching article from: {url}")

    # Step 1: Fetch article
    fetcher = WeChatFetcher(url)
    if not fetcher.fetch():
        click.echo(click.style("Error: Failed to fetch article", fg="red"))
        sys.exit(1)

    article_data = fetcher.get_article_data()

    if verbose:
        click.echo(f"  Title: {article_data['title']}")
        click.echo(f"  Author: {article_data['author']}")
        click.echo(f"  Date: {article_data['publish_time']}")

    # Step 2: Clean content
    click.echo("Cleaning and formatting content...")
    cleaner = ContentCleaner(article_data["content_element"])
    cleaned_html = cleaner.clean()

    if not cleaned_html:
        click.echo(click.style("Error: No content found in article", fg="red"))
        sys.exit(1)

    if verbose:
        text_preview = cleaner.get_text_only()[:200]
        click.echo(f"  Preview: {text_preview}...")

    # Build custom options
    custom_options = {}
    if font_size:
        custom_options["font_size"] = f"{font_size}pt"
    if title_size:
        custom_options["title_size"] = f"{title_size}pt"
    if page_width and page_height:
        custom_options["page_size"] = f"{page_width}mm {page_height}mm"
    elif page_width:
        # Get default height from preset
        preset = DEVICE_PRESETS.get(device, {})
        default_size = preset.get("page_size", "180mm 240mm")
        default_height = default_size.split()[1]
        custom_options["page_size"] = f"{page_width}mm {default_height}"
    elif page_height:
        preset = DEVICE_PRESETS.get(device, {})
        default_size = preset.get("page_size", "180mm 240mm")
        default_width = default_size.split()[0]
        custom_options["page_size"] = f"{default_width} {page_height}mm"

    # Build margin string if any margin is customized
    if any([margin_top, margin_bottom, margin_left, margin_right]):
        preset = DEVICE_PRESETS.get(device, {})
        default_margin = preset.get("margin", "5mm 10mm 5mm 10mm").split()
        mt = f"{margin_top}mm" if margin_top else default_margin[0]
        mr = f"{margin_right}mm" if margin_right else default_margin[1]
        mb = f"{margin_bottom}mm" if margin_bottom else default_margin[2]
        ml = f"{margin_left}mm" if margin_left else default_margin[3]
        custom_options["margin"] = f"{mt} {mr} {mb} {ml}"

    # Step 3: Generate output
    device_name = "reMarkable 2" if device == "rm2" else "reMarkable Paper Pro"
    generated_files = []

    if verbose and custom_options:
        click.echo(f"  Custom options: {custom_options}")

    # Generate PDF
    if output_format in ["pdf", "both"]:
        click.echo(f"Generating PDF optimized for {device_name}...")
        try:
            pdf_generator = RM2PDFGenerator(
                output_dir=output, device=device, custom_options=custom_options
            )
            pdf_path = pdf_generator.generate(
                article_data=article_data,
                cleaned_html=cleaned_html,
                output_filename=name,
            )
            generated_files.append(("PDF", pdf_path))
            click.echo(click.style(f"  PDF saved to: {pdf_path}", fg="green"))
        except Exception as e:
            click.echo(click.style(f"Error generating PDF: {e}", fg="red"))
            if verbose:
                import traceback

                traceback.print_exc()

    # Generate Word document
    if output_format in ["docx", "both"]:
        click.echo(f"Generating Word document optimized for {device_name}...")
        try:
            docx_generator = DocxGenerator(output_dir=output, device=device)
            docx_path = docx_generator.generate(
                article_data=article_data,
                cleaned_html=cleaned_html,
                output_filename=name,
            )
            generated_files.append(("Word", docx_path))
            click.echo(click.style(f"  Word saved to: {docx_path}", fg="green"))
        except Exception as e:
            click.echo(click.style(f"Error generating Word document: {e}", fg="red"))
            if verbose:
                import traceback

                traceback.print_exc()

    # Summary
    if generated_files:
        click.echo(click.style("\nSuccess!", fg="green"))
        click.echo(f"Generated {len(generated_files)} file(s) for {device_name}:")
        for fmt, path in generated_files:
            click.echo(f"  - {fmt}: {path}")
        click.echo(f"\nTransfer to your reMarkable via USB, cloud, or email.")
    else:
        click.echo(click.style("Error: No files were generated", fg="red"))
        sys.exit(1)


if __name__ == "__main__":
    main()
