@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo 開始批次處理 MP4 檔案...
echo ---------------------------------

for %%f in (*.mp4) do (
    echo 正在處理: %%f
    uv run transcribe.py "%%f"
)

echo ---------------------------------
echo 處理完畢！
pause