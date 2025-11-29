#!/bin/bash
# WeChat to reMarkable 2 PDF Converter
# Usage: ./wechat2rm.sh "https://mp.weixin.qq.com/s/xxxxx"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set library path for WeasyPrint on macOS
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"

# Run the CLI
python "$SCRIPT_DIR/cli.py" "$@"
