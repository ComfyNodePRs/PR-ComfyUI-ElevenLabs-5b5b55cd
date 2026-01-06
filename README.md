# ComfyUI ElevenLabs TTS Node

A custom node for ComfyUI that integrates ElevenLabs' text-to-speech API, enabling high-quality voice synthesis within your ComfyUI workflows.

## Features

- Pulls your ElevenLabs voices on demand (cached for 1 hour) and maps names → IDs automatically
- Built-in support for the shipped models: `eleven_multilingual_v2`, `eleven_english_sts_v2`, `eleven_turbo_v2`
- Voice tuning controls: stability, similarity boost, style, and speaker boost
- Text input flexibility: type in the node UI or feed text from another node (`input_text` override)
- Returns a ComfyUI `AUDIO` dict with waveform tensor + sample rate decoded from ElevenLabs MP3 responses

## Installation

1. Clone this repository into your ComfyUI `custom_nodes` folder:
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/yourusername/ComfyUI-ElevenLabs
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Restart ComfyUI.

## Setup

You'll need an ElevenLabs API key (`ELEVENLABS_API_KEY`) set in your environment. Example for a shell session:
```bash
export ELEVENLABS_API_KEY=your_key
```
The node reads this variable automatically; there is no API key input inside the UI.

## Usage

### Basic Text-to-Speech

1. Add the "ElevenLabs TTS Node" to your workflow.
2. Type text in the node or wire a string input into `input_text` (wired input takes priority).
3. Pick a voice from the dropdown (list is fetched from your ElevenLabs account and cached).
4. Choose a model (defaults to multilingual v2).
5. Adjust stability, similarity boost, style, and speaker boost as desired.
6. Connect the audio output to preview or save nodes.

### Inputs

- **text**: Text box content to synthesize.
- **input_text** (optional): Upstream string input; overrides the text box when connected.
- **voice**: Dropdown of your ElevenLabs voices (deduped names, numbered when repeated).
- **model**: One of `eleven_multilingual_v2`, `eleven_english_sts_v2`, `eleven_turbo_v2`.
- **stability**: 0.0–1.0.
- **similarity_boost**: 0.0–1.0.
- **style**: 0.0–1.0.
- **use_speaker_boost**: Boolean toggle.

### Output

- **AUDIO**: `{"waveform": torch.Tensor(shape: 1 x channels x samples), "sample_rate": int}`

## Notes & Troubleshooting

- Voices are fetched from `https://api.elevenlabs.io/v1/voices` and cached for 1 hour. Missing/expired API keys log an error and return a silent placeholder waveform.
- Failures in TTS requests or MP3 decoding also return a 1-sample silent waveform and log the error.
- Some voices or models may depend on your ElevenLabs subscription tier.

## Requirements

- ComfyUI
- Python packages: requests, torch, numpy
- ElevenLabs API key
- Internet connection for API calls

## License

MIT License

Copyright (c) 2024 

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
