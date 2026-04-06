#!/usr/bin/env python3
"""
Qwen3-TTS Voice Cloning Skill

這個腳本提供 Qwen3-TTS Voice Cloning 功能，讓 OpenClaw agents 能夠使用參考音訊生成指定文字的語音。
"""

import os
import sys
import shutil
import time
import gc
import subprocess

# 設定環境變數
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

# 導入 mlx_audio 模組
try:
    from mlx_audio.tts.utils import load_model
    from mlx_audio.tts.generate import generate_audio
except ImportError:
    print("Error: 'mlx_audio' library not found.")
    print("Please install Qwen3-TTS first:")
    print("  cd ~/.openclaw/workspace/qwen3-tts-apple-silicon")
    print("  source .venv/bin/activate")
    print("  pip install -r requirements.txt")
    sys.exit(1)

# 配置
MODEL_PATH = '/Users/m1/.openclaw/workspace/qwen3-tts-apple-silicon/models/Qwen3-TTS-12Hz-1.7B-Base-8bit'
SAMPLE_RATE = 24000


def load_tts_model():
    """載入 TTS 模型"""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    return load_model(MODEL_PATH)


def generate_speech(
    model,
    text,
    ref_audio,
    ref_text,
    lang_code='zh',
    output_path=None,
    temperature=0.7,
    cfg_scale=None,
    ddpm_steps=None
):
    """
    生成語音

    參數:
        model: 已載入的模型物件
        text: 要生成的文字
        ref_audio: 參考音訊檔案路徑（6-10 秒為佳）
        ref_text: 參考音訊的文字內容
        lang_code: 語言代碼（zh、en、ja、ko）
        output_path: 輸出目錄路徑
        temperature: 溫度參數（預設 0.7）
        cfg_scale: CFG scale（預設 None）
        ddpm_steps: DDPM steps（預設 None）

    返回:
        輸出目錄路徑
    """
    if output_path is None:
        output_path = f"/tmp/qwen3_tts_{int(time.time())}"

    os.makedirs(output_path, exist_ok=True)

    generate_audio(
        model=model,
        text=text,
        ref_audio=ref_audio,
        ref_text=ref_text,
        lang_code=lang_code,
        output_path=output_path,
        temperature=temperature,
        cfg_scale=cfg_scale,
        ddpm_steps=ddpm_steps
    )

    # 清理記憶體
    gc.collect()

    return output_path


def generate_speech_segments(
    model,
    segments,
    ref_audio,
    ref_text,
    lang_code='zh',
    output_dir=None,
    temperature=0.7,
    cfg_scale=None,
    ddpm_steps=None
):
    """
    分段生成語音（適用於長文本）

    參數:
        model: 已載入的模型物件
        segments: 文字段落列表
        ref_audio: 參考音訊檔案路徑
        ref_text: 參考音訊的文字內容
        lang_code: 語言代碼（zh、en、ja、ko）
        output_dir: 輸出目錄路徑
        temperature: 溫度參數（預設 0.7）
        cfg_scale: CFG scale（預設 None）
        ddpm_steps: DDPM steps（預設 None）

    返回:
        輸出目錄路徑
    """
    if output_dir is None:
        output_dir = f"/tmp/qwen3_tts_segments_{int(time.time())}"

    os.makedirs(output_dir, exist_ok=True)

    for i, text in enumerate(segments):
        print(f"Generating segment {i+1}/{len(segments)}...")
        output_path = os.path.join(output_dir, f"segment_{i:02d}")

        generate_audio(
            model=model,
            text=text,
            ref_audio=ref_audio,
            ref_text=ref_text,
            lang_code=lang_code,
            output_path=output_path,
            temperature=temperature,
            cfg_scale=cfg_scale,
            ddpm_steps=ddpm_steps
        )

        # 清理記憶體
        gc.collect()

    return output_dir


def merge_audio_files(input_dir, output_path):
    """
    合併音訊檔案

    參數:
        input_dir: 輸入目錄（包含多個子目錄，每個子目錄包含 audio_*.wav）
        output_path: 輸出檔案路徑

    返回:
        輸出檔案路徑
    """
    # 合併每個段落內的音訊
    segment_dirs = sorted([d for d in os.listdir(input_dir) if d.startswith('segment_')])

    for segment_dir in segment_dirs:
        segment_path = os.path.join(input_dir, segment_dir)
        audio_files = sorted([f for f in os.listdir(segment_path) if f.startswith('audio_') and f.endswith('.wav')])

        if not audio_files:
            continue

        # 建立合併列表
        list_file = f"/tmp/segment_{segment_dir}_list.txt"
        with open(list_file, 'w') as f:
            for audio_file in audio_files:
                f.write(f"file '{os.path.join(segment_path, audio_file)}'\n")

        # 合併
        combined_path = f"/tmp/segment_{segment_dir}_combined.wav"
        subprocess.run([
            'ffmpeg', '-f', 'concat', '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            combined_path,
            '-y'
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    # 合併所有段落
    all_segments_list = "/tmp/all_segments_list.txt"
    with open(all_segments_list, 'w') as f:
        for segment_dir in segment_dirs:
            combined_path = f"/tmp/segment_{segment_dir}_combined.wav"
            if os.path.exists(combined_path):
                f.write(f"file '{combined_path}'\n")

    subprocess.run([
        'ffmpeg', '-f', 'concat', '-safe', '0',
        '-i', all_segments_list,
        '-c', 'copy',
        output_path,
        '-y'
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    return output_path


def convert_audio(input_path, output_path, format='mp3', bitrate='128k'):
    """
    轉換音訊格式

    參數:
        input_path: 輸入檔案路徑
        output_path: 輸出檔案路徑
        format: 輸出格式（mp3、wav 等）
        bitrate: 比特率（預設 128k）

    返回:
        輸出檔案路徑
    """
    subprocess.run([
        'ffmpeg', '-i', input_path,
        '-codec:a', f'lib{format}lame' if format == 'mp3' else 'pcm_s16le',
        '-b:a', bitrate,
        output_path,
        '-y'
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    return output_path


def main():
    """主函數（用於測試）"""
    import argparse

    parser = argparse.ArgumentParser(description='Qwen3-TTS Voice Cloning')
    parser.add_argument('--text', required=True, help='要生成的文字')
    parser.add_argument('--ref-audio', required=True, help='參考音訊檔案路徑')
    parser.add_argument('--ref-text', required=True, help='參考音訊的文字內容')
    parser.add_argument('--lang', default='zh', help='語言代碼（zh、en、ja、ko）')
    parser.add_argument('--output', help='輸出目錄路徑')
    parser.add_argument('--segments', action='store_true', help='分段生成（長文本）')
    parser.add_argument('--merge', action='store_true', help='合併音訊檔案')
    parser.add_argument('--convert', help='轉換音訊格式（mp3、wav）')

    args = parser.parse_args()

    # 載入模型
    print("Loading model...")
    model = load_tts_model()

    # 生成音訊
    if args.segments:
        # 分段生成
        segments = [line.strip() for line in args.text.split('\n') if line.strip()]
        print(f"Generating {len(segments)} segments...")
        output_dir = generate_speech_segments(
            model=model,
            segments=segments,
            ref_audio=args.ref_audio,
            ref_text=args.ref_text,
            lang_code=args.lang,
            output_dir=args.output
        )

        if args.merge:
            # 合併音訊
            print("Merging audio files...")
            output_path = f"/tmp/qwen3_tts_final_{int(time.time())}.wav"
            merge_audio_files(output_dir, output_path)
            print(f"Final audio: {output_path}")

            if args.convert:
                # 轉換格式
                print(f"Converting to {args.convert}...")
                converted_path = output_path.replace('.wav', f'.{args.convert}')
                convert_audio(output_path, converted_path, args.convert)
                print(f"Converted audio: {converted_path}")
    else:
        # 單次生成
        print("Generating audio...")
        output_dir = generate_speech(
            model=model,
            text=args.text,
            ref_audio=args.ref_audio,
            ref_text=args.ref_text,
            lang_code=args.lang,
            output_path=args.output
        )
        print(f"Output: {output_dir}")

    print("Done!")


if __name__ == '__main__':
    main()
