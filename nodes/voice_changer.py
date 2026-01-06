import io
import json
import logging
import wave
from typing import Optional
import numpy as np

import requests
import torch

from .base import ElevenLabsBase


class ElevenLabsVoiceChangerNode(ElevenLabsBase):
    sts_models_cache = None
    last_sts_fetch_time = 0
    output_format_choices = [
        "mp3_44100_128",
        "mp3_44100_96",
        "mp3_44100_64",
        "mp3_24000_48",
        "mp3_22050_32",
    ]

    @classmethod
    def fetch_speech_to_speech_models(cls):
        current_time = cls.last_voice_fetch_time
        if cls.sts_models_cache is None or (
            current_time - cls.last_sts_fetch_time > cls.cache_duration
        ):
            cls.sts_models_cache = [
                "eleven_english_sts_v2",
                "eleven_multilingual_sts_v2",
            ]
            cls.last_sts_fetch_time = current_time
        return cls.sts_models_cache

    @classmethod
    def INPUT_TYPES(cls):
        voices = cls.fetch_elevenlabs_voices()
        models = cls.fetch_speech_to_speech_models()
        return {
            "required": {
                "audio": ("AUDIO",),
                "voice": (voices,),
                "model": (models,),
                "stability": (
                    "FLOAT",
                    {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.1},
                ),
                "similarity_boost": (
                    "FLOAT",
                    {"default": 0.8, "min": 0.0, "max": 1.0, "step": 0.1},
                ),
                "style": (
                    "FLOAT",
                    {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.1},
                ),
                "speed": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.25, "max": 4.0, "step": 0.05},
                ),
                "use_speaker_boost": ("BOOLEAN", {"default": True}),
                "remove_background_noise": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 4294967295, "step": 1}),
                "output_format": (cls.output_format_choices,),
            },
        }

    RETURN_TYPES = ("AUDIO",)
    FUNCTION = "convert_voice"
    CATEGORY = "ElevenLabs"

    def __init__(self):
        super().__init__()

    def _audio_to_wav_bytes(self, audio_dict):
        """Convert ComfyUI AUDIO dict to WAV bytes."""
        waveform = audio_dict.get("waveform")
        sample_rate = int(audio_dict.get("sample_rate", 44100))
        if waveform is None:
            logging.error("Audio input missing waveform.")
            return None

        waveform = self.ensure_3d_tensor(waveform)
        waveform = waveform.squeeze(0)  # channels x samples
        if waveform.dim() == 1:
            waveform = waveform.unsqueeze(0)

        np_wave = waveform.detach().cpu().numpy()
        np_wave = np.clip(np_wave, -1.0, 1.0)
        pcm = (np_wave * 32767.0).astype(np.int16)
        pcm = pcm.T.reshape(-1)

        buffer = io.BytesIO()
        try:
            with wave.open(buffer, "wb") as wf:
                wf.setnchannels(waveform.shape[0])
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(pcm.tobytes())
            buffer.seek(0)
            return buffer
        except Exception as e:
            logging.error(f"Error encoding WAV audio: {e}")
            return None

    def convert_voice(
        self,
        audio,
        voice,
        model,
        stability,
        similarity_boost,
        style,
        speed,
        use_speaker_boost,
        remove_background_noise,
        seed: int = 0,
        output_format: str = "mp3_44100_128",
    ):
        voice_id = self.voices_map.get(voice)
        if not voice_id:
            logging.error(
                f"Voice ID not found for selection '{voice}'. Refreshing voices cache."
            )
            self.fetch_elevenlabs_voices()
            voice_id = self.voices_map.get(voice)
            if not voice_id:
                return (
                    {"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},
                )

        api_key = self._get_api_key()
        if api_key is None:
            return ({"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},)

        audio_buffer = self._audio_to_wav_bytes(audio)
        if audio_buffer is None:
            return ({"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},)

        headers = {
            "Accept": "audio/mpeg",
            "xi-api-key": api_key,
        }

        url = f"https://api.elevenlabs.io/v1/speech-to-speech/{voice_id}"
        voice_settings = {
            "stability": stability,
            "similarity_boost": similarity_boost,
            "style": style,
            "speed": speed,
            "use_speaker_boost": use_speaker_boost,
        }

        data = {
            "model_id": model,
            "voice_settings": json.dumps(voice_settings),
            "remove_background_noise": json.dumps(remove_background_noise),
        }
        if seed and seed > 0:
            data["seed"] = str(int(seed))
        if output_format:
            data["output_format"] = output_format

        files = {"audio": ("input.wav", audio_buffer.getvalue(), "audio/wav")}

        try:
            response = requests.post(url, headers=headers, data=data, files=files)
        except requests.exceptions.RequestException as e:
            logging.error(f"Error in speech-to-speech: {str(e)}")
            return ({"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},)

        if response.status_code == 200:
            waveform, sample_rate = self._load_audio_from_bytes(response.content)
            if waveform is None or sample_rate is None:
                return (
                    {"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},
                )
            if waveform.dim() != 3:
                waveform = self.ensure_3d_tensor(waveform)
            return ({"waveform": waveform, "sample_rate": sample_rate},)
        else:
            logging.error(f"API Error: {response.status_code} - {response.text}")
            return ({"waveform": torch.zeros(1, 1, 1).float(), "sample_rate": 44100},)

    @classmethod
    def IS_CHANGED(
        cls,
        audio,
        voice,
        model,
        stability,
        similarity_boost,
        style,
        speed,
        use_speaker_boost,
        remove_background_noise,
        seed: int = 0,
        output_format: str = "mp3_44100_128",
    ):
        return (
            audio,
            voice,
            model,
            stability,
            similarity_boost,
            style,
            speed,
            use_speaker_boost,
            remove_background_noise,
            seed,
            output_format,
        )
