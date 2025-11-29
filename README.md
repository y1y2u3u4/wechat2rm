# WeChat to reMarkable Converter

Convert WeChat articles to PDF/Word documents optimized for reMarkable e-readers.

将微信公众号文章转换为适配 reMarkable 电子墨水屏的 PDF/Word 文档。

---

## Features / 功能特点

- **Auto-fetch**: Automatically fetch and parse WeChat articles / 自动抓取和解析微信文章
- **Clean content**: Remove ads, QR codes, and unnecessary elements / 清除广告、二维码和无关元素
- **Optimized layout**: Specially designed for e-ink displays / 专为电子墨水屏优化的排版
- **Multiple formats**: Support PDF and Word (.docx) output / 支持 PDF 和 Word 格式输出
- **Customizable**: Adjust font size, margins, page size / 可自定义字体大小、边距、页面尺寸
- **Device presets**: Built-in presets for reMarkable 2 and Paper Pro / 内置 reMarkable 2 和 Paper Pro 预设

---

## Installation / 安装

### Requirements / 系统要求

- Python 3.8+
- macOS / Linux / Windows

### Install dependencies / 安装依赖

```bash
# Clone the repository / 克隆仓库
git clone https://github.com/yourusername/wechat2rm.git
cd wechat2rm

# Install Python dependencies / 安装 Python 依赖
pip install -r requirements.txt
```

### macOS additional setup / macOS 额外设置

WeasyPrint requires Pango. Install via Homebrew:

WeasyPrint 需要 Pango 库，使用 Homebrew 安装：

```bash
brew install pango
```

---

## Usage / 使用方法

### Basic usage / 基本用法

```bash
# Using shell script / 使用脚本
./wechat2rm.sh "https://mp.weixin.qq.com/s/xxxxx"

# Or using Python directly / 或直接使用 Python
python cli.py "https://mp.weixin.qq.com/s/xxxxx"
```

### Output formats / 输出格式

```bash
# PDF (default) / PDF格式（默认）
./wechat2rm.sh "URL"

# Word document / Word文档
./wechat2rm.sh "URL" -f docx

# Both PDF and Word / 同时生成PDF和Word
./wechat2rm.sh "URL" -f both
```

### Device selection / 设备选择

```bash
# reMarkable Paper Pro (default) / Paper Pro（默认）
./wechat2rm.sh "URL" -d paper_pro

# reMarkable 2
./wechat2rm.sh "URL" -d rm2
```

### Custom filename and output directory / 自定义文件名和输出目录

```bash
# Custom filename / 自定义文件名
./wechat2rm.sh "URL" -n "my-article"

# Custom output directory / 自定义输出目录
./wechat2rm.sh "URL" -o ~/Downloads
```

---

## Customization / 自定义设置

### Font size / 字体大小

```bash
# Larger font (18pt) / 更大字体
./wechat2rm.sh "URL" --font-size 18

# Custom title size / 自定义标题大小
./wechat2rm.sh "URL" --font-size 16 --title-size 28
```

### Margins / 边距

```bash
# Smaller top/bottom margins for more content / 减小上下边距以显示更多内容
./wechat2rm.sh "URL" --margin-top 3 --margin-bottom 3

# Custom all margins (in mm) / 自定义所有边距（毫米）
./wechat2rm.sh "URL" --margin-top 5 --margin-bottom 5 --margin-left 8 --margin-right 8
```

### Page size / 页面尺寸

```bash
# Custom page dimensions (in mm) / 自定义页面尺寸（毫米）
./wechat2rm.sh "URL" --page-width 180 --page-height 240
```

### Full example / 完整示例

```bash
./wechat2rm.sh "https://mp.weixin.qq.com/s/xxxxx" \
  -d paper_pro \
  -f pdf \
  -n "my-article" \
  -o ~/Downloads \
  --font-size 16 \
  --margin-top 5 \
  --margin-bottom 5 \
  -v
```

---

## All Options / 所有选项

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output` | Output directory / 输出目录 | `./output` |
| `-n, --name` | Custom filename / 自定义文件名 | Auto from title |
| `-d, --device` | Device preset (`paper_pro`, `rm2`) / 设备预设 | `paper_pro` |
| `-f, --format` | Output format (`pdf`, `docx`, `both`) / 输出格式 | `pdf` |
| `--font-size` | Font size in pt / 字体大小(pt) | 16 (Paper Pro) |
| `--title-size` | Title font size in pt / 标题字体大小(pt) | 26 (Paper Pro) |
| `--margin-top` | Top margin in mm / 上边距(mm) | 5 |
| `--margin-bottom` | Bottom margin in mm / 下边距(mm) | 5 |
| `--margin-left` | Left margin in mm / 左边距(mm) | 10 |
| `--margin-right` | Right margin in mm / 右边距(mm) | 10 |
| `--page-width` | Page width in mm / 页面宽度(mm) | 180 |
| `--page-height` | Page height in mm / 页面高度(mm) | 240 |
| `-v, --verbose` | Show detailed output / 显示详细信息 | Off |

---

## Device Presets / 设备预设

### reMarkable Paper Pro (default)

| Parameter | Value |
|-----------|-------|
| Page size | 180mm × 240mm |
| Margins | 5mm (top/bottom), 10mm (left/right) |
| Font size | 16pt |
| Title size | 26pt |

### reMarkable 2

| Parameter | Value |
|-----------|-------|
| Page size | 157mm × 209mm |
| Margins | 15mm (top/bottom), 12mm (left/right) |
| Font size | 11pt |
| Title size | 18pt |

---

## Transfer to reMarkable / 传输到 reMarkable

After generating the PDF/Word file, transfer it to your device:

生成文件后，通过以下方式传输到设备：

1. **USB**: Connect device and drag files / USB连接后直接拖拽文件
2. **reMarkable App**: Sync via official app / 通过官方应用同步
3. **Email**: Send to your reMarkable email address / 发送到 reMarkable 邮箱
4. **Third-party tools**: rmapi, reMarkable Connection Utility / 第三方工具

---

## Troubleshooting / 故障排除

### WeasyPrint library error on macOS

If you see `cannot load library 'libgobject-2.0-0'`:

```bash
# Install pango
brew install pango

# Run with library path
DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH" python cli.py "URL"
```

### Chinese characters not displaying in Word

Word documents require proper fonts on the target device. For best Chinese support, use PDF format which embeds fonts.

Word 文档需要目标设备安装中文字体。建议使用 PDF 格式，字体会嵌入文档中。

---

## License / 许可证

MIT License

---

## Contributing / 贡献

Issues and Pull Requests are welcome!

欢迎提交 Issue 和 Pull Request！
