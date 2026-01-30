
# 📜 Change Log (2026-01-31)

## [1.2.0] - 2026-01-31
### Added
- 新增雙軌字幕比對功能：同時產生 _whisper.srt 與 _gemini.srt。
- 新增 --remux_only 模式：支援手動修改字幕後直接壓制影片，無需重新辨識。
- 新增自動重試機制：針對網路波動 (Errno 11001) 與 API 配額 (429) 自動重試。

### Fixed
- 修復 google-generativeai 廢棄導致的 404 錯誤，全面遷移至 2026 最新 google-genai SDK。
- 修正 API 版本路徑，強制鎖定 1 正式版以確保模型可用性。
- 優化模型選擇邏輯，優先使用 gemini-2.5-flash 進行台灣繁體校正。

### Changed
- 重構 gemini_correct_text 函式，提升強健性與錯誤處理。
- 更新專案說明文件 README.md，提供完整操作流程。

