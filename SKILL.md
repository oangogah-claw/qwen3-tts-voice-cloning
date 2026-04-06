# Qwen3-TTS Voice Cloning Skill

## 概述

這個技能提供 Qwen3-TTS Voice Cloning（聲音克隆）功能，讓 OpenClaw agents 能夠使用參考音訊生成指定文字的語音。

## 功能

- **Voice Cloning**：使用參考音訊克隆聲音
- **多語言支援**：支援中文、英文、日文、韓文
- **分段生成**：支援長文本分段生成，避免品質下降
- **Apple Silicon 優化**：針對 Apple Silicon GPU 加速優化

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

## 使用方式

### 基本使用

```python
import os
import sys
sys.path.insert(0, '/Users/m1/.openclaw/workspace/qwen3-tts-apple-silicon')

from mlx_audio.tts.utils import load_model
from mlx_audio.tts.generate import generate_audio

# 設定環境變數
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

# 模型路徑
model_path = '/Users/m1/.openclaw/workspace/qwen3-tts-apple-silicon/models/Qwen3-TTS-12Hz-1.7B-Base-8bit'

# 參考音訊（6-10 秒為佳）
ref_audio = '/path/to/reference.wav'
ref_text = '這是參考音訊的文字內容'

# 要生成的文字
text = '要生成的文字內容'

# 載入模型
model = load_model(model_path)

# 生成音訊
generate_audio(
    model=model,
    text=text,
    ref_audio=ref_audio,
    ref_text=ref_text,
    lang_code='zh',  # 語言代碼：zh（中文）、en（英文）、ja（日文）、ko（韓文）
    output_path='/path/to/output'
)
```

### 分段生成（長文本）

對於長文本，建議分段生成以保持品質：

```python
# 將長文本分成多段
segments = [
    '第一段文字...',
    '第二段文字...',
    '第三段文字...'
]

for i, text in enumerate(segments):
    output_path = f'/path/to/output/segment_{i:02d}'
    generate_audio(
        model=model,
        text=text,
        ref_audio=ref_audio,
        ref_text=ref_text,
        lang_code='zh',
        output_path=output_path
    )
```

### 合併音訊

使用 ffmpeg 合併多段音訊：

```bash
# 合併每個段落內的音訊
for i in {00..07}; do
    cd /path/to/segment_$i
    ffmpeg -f concat -safe 0 -i <(for f in audio_*.wav; do echo "file '$PWD/$f'"; done | sort) -c copy /tmp/segment_${i}_combined.wav -y
done

# 合併所有段落
cd /tmp
for i in {00..07}; do
    echo "file '$PWD/segment_${i}_combined.wav'"
done > /tmp/all_segments_list.txt
ffmpeg -f concat -safe 0 -i /tmp/all_segments_list.txt -c copy /tmp/final.wav -y
```

## 參數說明

### generate_audio 參數

- `model`: 已載入的模型物件
- `text`: 要生成的文字
- `ref_audio`: 參考音訊檔案路徑（6-10 秒為佳）
- `ref_text`: 參考音訊的文字內容
- `lang_code`: 語言代碼（zh、en、ja、ko）
- `output_path`: 輸出目錄路徑
- `temperature`: 溫度參數（預設 0.7）
- `cfg_scale`: CFG scale（預設 None）
- `ddpm_steps`: DDPM steps（預設 None）

## 語言代碼

- `zh`: 中文
- `en`: 英文
- `ja`: 日文
- `ko`: 韓文

## 注意事項

1. **參考音訊**：建議使用 6-10 秒的清晰音訊
2. **參考文字**：必須準確對應參考音訊的內容
3. **長文本**：建議分段生成，每段不超過 200 字
4. **記憶體**：需要約 5-6GB 記憶體
5. **Apple Silicon**：此技能針對 Apple Silicon 優化

## 隱私保護

⚠️ **重要**：使用此技能時，請確保：

1. **參考音訊**：不要使用包含個人資訊的音訊
2. **生成內容**：不要生成包含個人資訊的內容
3. **輸出檔案**：妥善保管生成的音訊檔案
4. **公開發布**：發布前請確認不包含個人資訊

## 範例

### 範例 1：生成短文本

```python
text = '天地有正氣，雜然賦流形。'
generate_audio(
    model=model,
    text=text,
    ref_audio=ref_audio,
    ref_text=ref_text,
    lang_code='zh',
    output_path='/tmp/output'
)
```

### 範例 2：生成長文本（分段）

```python
segments = [
    '天地有正氣，雜然賦流形。下則為河嶽，上則為日星。',
    '於人曰浩然，沛乎塞蒼冥。皇路當清夷，含和吐明庭。',
    '時窮節乃見，一一垂丹青。'
]

for i, text in enumerate(segments):
    output_path = f'/tmp/output/segment_{i:02d}'
    generate_audio(
        model=model,
        text=text,
        ref_audio=ref_audio,
        ref_text=ref_text,
        lang_code='zh',
        output_path=output_path
    )
```

## 技術規格

- **模型**：Qwen3-TTS-12Hz-1.7B-Base-8bit
- **取樣率**：24000 Hz
- **即時生成速度**：約 0.76x
- **記憶體使用**：約 5-6GB
- **支援平台**：Apple Silicon (M1/M2/M3)

## 授權

此技能基於 Qwen3-TTS 模型，請遵守相關授權條款。

## 相關連結

- [Qwen3-TTS GitHub](https://github.com/ml-explore/mlx-audio)
- [MLX Audio 文檔](https://ml-explore.github.io/mlx-audio/)

## 更新日誌

- 2026-04-06: 初始版本，支援 Voice Cloning 功能
