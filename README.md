# Qwen3-TTS Voice Cloning Skill for OpenClaw

[![OpenClaw Skill](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://clawhub.ai)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

這是一個 OpenClaw 技能，提供 Qwen3-TTS Voice Cloning（聲音克隆）功能，讓 OpenClaw agents 能夠使用參考音訊生成指定文字的語音。

## 功能特色

- ✅ **Voice Cloning**：使用參考音訊克隆聲音
- ✅ **多語言支援**：支援中文、英文、日文、韓文
- ✅ **分段生成**：支援長文本分段生成，避免品質下降
- ✅ **Apple Silicon 優化**：針對 Apple Silicon GPU 加速優化
- ✅ **簡單易用**：提供 Python API 和命令列介面

## 安裝

### 1. 安裝 Qwen3-TTS

```bash
cd ~/.openclaw/workspace
git clone https://github.com/ml-explore/mlx-audio.git qwen3-tts-apple-silicon
cd qwen3-tts-apple-silicon
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 下載模型

```bash
cd ~/.openclaw/workspace/qwen3-tts-apple-silicon
mkdir -p models
cd models
# 下載 Qwen3-TTS-12Hz-1.7B-Base-8bit 模型
# 請參考官方文檔下載模型
```

### 3. 安裝此技能

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/your-username/qwen3-tts-voice-cloning.git
```

## 使用方式

### Python API

```python
from qwen3_tts import load_tts_model, generate_speech

# 載入模型
model = load_tts_model()

# 生成音訊
output_dir = generate_speech(
    model=model,
    text='天地有正氣，雜然賦流形。',
    ref_audio='/path/to/reference.wav',
    ref_text='這是參考音訊的文字內容',
    lang_code='zh'
)

print(f"Output: {output_dir}")
```

### 分段生成（長文本）

```python
from qwen3_tts import load_tts_model, generate_speech_segments, merge_audio_files

# 載入模型
model = load_tts_model()

# 分段生成
segments = [
    '天地有正氣，雜然賦流形。下則為河嶽，上則為日星。',
    '於人曰浩然，沛乎塞蒼冥。皇路當清夷，含和吐明庭。',
    '時窮節乃見，一一垂丹青。'
]

output_dir = generate_speech_segments(
    model=model,
    segments=segments,
    ref_audio='/path/to/reference.wav',
    ref_text='這是參考音訊的文字內容',
    lang_code='zh'
)

# 合併音訊
final_audio = merge_audio_files(output_dir, '/tmp/final.wav')
print(f"Final audio: {final_audio}")
```

### 命令列介面

```bash
# 單次生成
python qwen3_tts.py \
    --text "天地有正氣，雜然賦流形。" \
    --ref-audio /path/to/reference.wav \
    --ref-text "這是參考音訊的文字內容" \
    --lang zh \
    --output /tmp/output

# 分段生成
python qwen3_tts.py \
    --text "第一段文字...\n第二段文字...\n第三段文字..." \
    --ref-audio /path/to/reference.wav \
    --ref-text "這是參考音訊的文字內容" \
    --lang zh \
    --segments \
    --merge \
    --convert mp3
```

## 參數說明

### generate_speech 參數

| 參數 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `model` | object | 必填 | 已載入的模型物件 |
| `text` | str | 必填 | 要生成的文字 |
| `ref_audio` | str | 必填 | 參考音訊檔案路徑（6-10 秒為佳） |
| `ref_text` | str | 必填 | 參考音訊的文字內容 |
| `lang_code` | str | 'zh' | 語言代碼（zh、en、ja、ko） |
| `output_path` | str | None | 輸出目錄路徑 |
| `temperature` | float | 0.7 | 溫度參數 |
| `cfg_scale` | float | None | CFG scale |
| `ddpm_steps` | int | None | DDPM steps |

## 語言代碼

| 代碼 | 語言 |
|------|------|
| `zh` | 中文 |
| `en` | 英文 |
| `ja` | 日文 |
| `ko` | 韓文 |

## 注意事項

⚠️ **重要**：使用此技能時，請確保：

1. **參考音訊**：建議使用 6-10 秒的清晰音訊
2. **參考文字**：必須準確對應參考音訊的內容
3. **長文本**：建議分段生成，每段不超過 200 字
4. **記憶體**：需要約 5-6GB 記憶體
5. **Apple Silicon**：此技能針對 Apple Silicon 優化
6. **隱私保護**：不要使用包含個人資訊的音訊或生成包含個人資訊的內容

## 技術規格

- **模型**：Qwen3-TTS-12Hz-1.7B-Base-8bit
- **取樣率**：24000 Hz
- **即時生成速度**：約 0.76x
- **記憶體使用**：約 5-6GB
- **支援平台**：Apple Silicon (M1/M2/M3)

## 範例

### 範例 1：生成短文本

```python
from qwen3_tts import load_tts_model, generate_speech

model = load_tts_model()

output_dir = generate_speech(
    model=model,
    text='天地有正氣，雜然賦流形。',
    ref_audio='/path/to/reference.wav',
    ref_text='這是參考音訊的文字內容',
    lang_code='zh'
)
```

### 範例 2：生成長文本（分段）

```python
from qwen3_tts import load_tts_model, generate_speech_segments, merge_audio_files

model = load_tts_model()

segments = [
    '天地有正氣，雜然賦流形。下則為河嶽，上則為日星。',
    '於人曰浩然，沛乎塞蒼冥。皇路當清夷，含和吐明庭。',
    '時窮節乃見，一一垂丹青。'
]

output_dir = generate_speech_segments(
    model=model,
    segments=segments,
    ref_audio='/path/to/reference.wav',
    ref_text='這是參考音訊的文字內容',
    lang_code='zh'
)

final_audio = merge_audio_files(output_dir, '/tmp/final.wav')
```

## 授權

此技能基於 Qwen3-TTS 模型，請遵守相關授權條款。

## 相關連結

- [Qwen3-TTS GitHub](https://github.com/ml-explore/mlx-audio)
- [MLX Audio 文檔](https://ml-explore.github.io/mlx-audio/)
- [OpenClaw 文檔](https://docs.openclaw.ai)
- [ClawHub](https://clawhub.ai)

## 貢獻

歡迎提交 Issue 和 Pull Request！

## 更新日誌

### 1.0.0 (2026-04-06)

- 初始版本
- 支援 Voice Cloning 功能
- 支援多語言
- 支援分段生成
- 支援音訊合併

## 作者

OpenClaw Community

## 許可證

MIT License
