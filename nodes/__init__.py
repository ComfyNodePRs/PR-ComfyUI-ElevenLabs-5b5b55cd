from .tts import ElevenLabsTTSNode
from .voice_changer import ElevenLabsVoiceChangerNode

NODE_CLASS_MAPPINGS = {
    "ElevenLabsTTSNode": ElevenLabsTTSNode,
    "ElevenLabsVoiceChangerNode": ElevenLabsVoiceChangerNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ElevenLabsTTSNode": "ElevenLabs TTS",
    "ElevenLabsVoiceChangerNode": "ElevenLabs Voice Changer",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
