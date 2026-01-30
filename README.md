# AI Video Transcriber: WhisperX + Gemini 2.5 Optimization

這是一個結合了 **WhisperX (本機高精度辨識)** 與 **Google Gemini 2.5 (雲端語義校正)** 的影片字幕自動化工具。專為台灣繁體中文環境優化，能有效修正語音轉文字中的同音錯字並符合在地用語習慣。

## ✨ 核心特色

- **WhisperX (large-v3)**: 採用目前最強大的開源語音模型，提供毫秒級時間軸對齊。
- **Gemini 2.5 Flash 校正**: 自動校正同音異義字，將「屏幕」轉為「螢幕」、「軟件」轉為「軟體」。
- **雙軌比對機制**: 同時輸出原始與校正後的 SRT 檔，方便人為核對。
- **Remux 模式**: 支援修改字幕後直接壓制，無需重新執行耗時的 AI 辨識。

## 🛠️ 系統需求

- **Python**: 3.10+
- **工具**: [uv](https://github.com/astral-sh/uv) (建議使用)
- **環境**: Windows / Linux / macOS (已針對 Intel CPU 優化)
- **API Key**: 需至 [Google AI Studio](https://aistudio.google.com/) 取得 Gemini API Key。


## 🛠️ 環境建置與安裝

本專案使用 [uv](https://github.com/astral-sh/uv) 作為封裝管理工具，它可以極速安裝所有相依套件並建立獨立虛擬環境。

### 1. 安裝 uv (若尚未安裝)
**Windows (PowerShell):**
```powershell
powershell -c "irm [https://astral.sh/uv/install.ps1](https://astral.sh/uv/install.ps1) | iex"
```
---

## 🚀 核心操作流程

### 1. 配置 API Key (重要)
為了安全起見，請將 API Key 設定為環境變數。
**Windows PowerShell:**
```powershell
$env:GEMINI_API_KEY = "你的_GEMINI_API_KEY"
```

**Linux / macOS**
```
export GEMINI_API_KEY="你的_GEMINI_API_KEY"
```
### 2. 執行轉錄與校正
執行以下指令，程式會自動完成語音辨識、時間軸對齊與 AI 繁體優化。

Bash
uv run transcribe.py "你的影片路徑.mp4"
完成後會產生兩個比對檔案：

影片名稱_whisper.srt (原始辨識)

影片名稱_gemini.srt (AI 優化版)

### 3. 人為微調後壓制影片
打開 _gemini.srt 進行最後的人工確認。修訂完成後，使用 --remux_only 指令直接合成影片：

```Bash
uv run transcribe.py "你的影片路徑.mp4" --remux_only
```
這將跳過轉錄流程，直接讀取現有的 SRT 檔並使用 FFmpeg 合成最終影片。