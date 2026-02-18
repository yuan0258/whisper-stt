import click
import os
import sys
import subprocess
import datetime
import static_ffmpeg
from google import genai
import whisperx
from faster_whisper import WhisperModel
import time
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

static_ffmpeg.add_paths()

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=genai.types.HttpOptions(api_version="v1")
)

def format_timestamp(seconds: float):
    td = datetime.timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int(td.microseconds / 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def save_srt(segments, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, 1):
            start = format_timestamp(seg['start'])
            end = format_timestamp(seg['end'])
            f.write(f"{i}\n{start} --> {end}\n{seg['text']}\n\n")
    click.echo(f"💾 已儲存字幕檔: {filename}")

def gemini_correct_text(segments):
    click.echo("🤖 Gemini 正在優化台灣繁體...")
    import copy
    new_segments = copy.deepcopy(segments) # 複製一份，不影響原始資料
    
    raw_text = "\n".join([f"[{i}] {s['text']}" for i, s in enumerate(new_segments)])
    prompt = f"請優化為台灣繁體，修正同音錯字，保持 [編號] 格式：\n{raw_text}"
    
    try:
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        for line in response.text.strip().split('\n'):
            if ']' in line:
                try:
                    idx_part, text_part = line.split(']', 1)
                    idx = int(idx_part.replace('[', '').strip())
                    if idx < len(new_segments):
                        new_segments[idx]['text'] = text_part.strip()
                except: continue
        return new_segments
    except Exception as e:
        click.echo(f"⚠️ Gemini 校正失敗: {e}")
        return None

@click.command()
@click.argument('video_path', type=click.Path(exists=True))
@click.option('--remux_only', is_flag=True, help="直接使用現有 SRT 合成影片，不重新轉錄")
def main(video_path, remux_only):
    video_path = os.path.abspath(video_path)
    base_name = os.path.splitext(video_path)[0]
    raw_srt = f"{base_name}_whisper.srt"
    fix_srt = f"{base_name}_gemini.srt"
    output_video = f"{base_name}_final.mp4"

    if not remux_only:
        # 1. Whisper 辨識
        click.echo("🎙️ 第一步：Whisper 原始辨識...")
        model = WhisperModel("large-v3", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(video_path, beam_size=5, language="zh")
        raw_data = [{"start": s.start, "end": s.end, "text": s.text} for s in segments]
        
        # 2. WhisperX 對齊 (原始)*
        model_a, metadata = whisperx.load_align_model(language_code="zh", device="cpu")
        audio = whisperx.load_audio(video_path)
        raw_aligned = whisperx.align(raw_data, model_a, metadata, audio, "cpu")["segments"]
        save_srt(raw_aligned, raw_srt)

        # 3. Gemini 校正
        gemini_data = gemini_correct_text(raw_aligned)
        if gemini_data:
            save_srt(gemini_data, fix_srt)
        # 如果是封裝後的環境，使用 sys.executable；否則使用 __file__
        if getattr(sys, 'frozen', False):
            script_name = Path(sys.executable).name
        else:
            script_name = Path(__file__).name
        click.echo("\n--- ✅ 字幕產生完成 ---")
        click.echo(f"請比對:\n1. {raw_srt} (原始)\n2. {fix_srt} (Gemini修正)")
        click.echo("您可以手動修改上述檔案。完成後，執行以下指令壓制影片：")
        click.echo(f"uv run {script_name} {video_path} --remux_only")
        return

    # 4. 壓制影片邏輯 (remux_only)
    final_srt = fix_srt if os.path.exists(fix_srt) else raw_srt
    click.echo(f"🎬 使用 {final_srt} 合成影片...")
    
    clean_srt = final_srt.replace("\\", "/").replace(":", "\\:")
    subprocess.run([
        'ffmpeg', '-y', '-i', video_path,
        '-vf', f"subtitles='{clean_srt}':force_style='FontSize=20,Outline=2'",
        '-c:a', 'copy', output_video
    ])
    click.echo(f"✨ 最終影片已完成: {output_video}")

if __name__ == "__main__":
    main()