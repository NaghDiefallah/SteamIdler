Write-Host "Starting Clean Build..."
Remove-Item -Recurse -Force dist, build
pip install -r requirements.txt
pyinstaller --onefile --windowed --add-data "steam_api64.dll;." main.py
Write-Host "Build Complete: Check the /dist folder"