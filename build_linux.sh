#!/bin/bash

# --- Steam Idler Pro: Linux Build Orchestrator ---

# 1. Configuration
APP_NAME="SteamIdlerPro"
MAIN_SCRIPT="main.py"
ICON_PATH="assets/icon.png" # PyInstaller on Linux uses this for window hints
OUTPUT_DIR="dist"

echo "------------------------------------------"
echo "🚀 Starting All-in-One Linux Build..."
echo "------------------------------------------"

# 2. Clean previous builds
echo "🧹 Cleaning workspace..."
rm -rf build dist *.spec

# 3. Ensure dependencies are installed
echo "📦 Checking dependencies..."
pip install -r requirements.txt --quiet
pip install pyinstaller --quiet

# 4. Run PyInstaller
# Note the use of ':' for Linux path mapping
echo "🔨 Compiling ELF binary..."
pyinstaller --noconfirm --onefile --windowed \
    --name "$APP_NAME" \
    --add-data "core:core/" \
    --add-data "ui:ui/" \
    --add-data "libsteam_api.so:." \
    --collect-all customtkinter \
    "$MAIN_SCRIPT"

# 5. Post-Build: Set Permissions
if [ -f "$OUTPUT_DIR/$APP_NAME" ]; then
    echo "✅ Build Successful!"
    echo "🔓 Setting executable permissions..."
    chmod +x "$OUTPUT_DIR/$APP_NAME"
    echo "------------------------------------------"
    echo "Location: $OUTPUT_DIR/$APP_NAME"
    echo "------------------------------------------"
else
    echo "❌ Build failed. Please check the logs above."
    exit 1
fi