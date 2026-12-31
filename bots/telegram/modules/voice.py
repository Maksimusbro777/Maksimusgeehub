import asyncio
import os
import re
import uuid
import edge_tts

TTS_TMP_DIR = "tts_temp"
os.makedirs(TTS_TMP_DIR, exist_ok=True)


async def _synth_edge(text: str, voice: str, path: str):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(path)


def synthesize(text: str, gender: str = "male"):
    path = os.path.join(TTS_TMP_DIR, f"tts_{uuid.uuid4().hex}.mp3")
    text_clean = re.sub(r"[*_`#-]", "", text).strip()

    if gender in ("male", "stint"):
        voice_name = "ru-RU-DmitryNeural"
        display_name = "Дмитрий (Microsoft)"
    else:
        voice_name = "ru-RU-SvetlanaNeural"
        display_name = "Светлана (Microsoft)"

    last_err = None
    for _ in range(2):
        try:
            asyncio.run(_synth_edge(text_clean, voice_name, path))
            if os.path.exists(path) and os.path.getsize(path) > 0:
                return path, display_name
        except Exception as e:
            last_err = e

    raise RuntimeError(f"Microsoft Edge TTS не ответил: {last_err}")


def cleanup(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass
