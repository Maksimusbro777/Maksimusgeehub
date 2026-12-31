"""Озвучка: по умолчанию gTTS, Edge TTS — только при TTS_ENGINE=edge в .env.

Edge TTS (websockets) на телефоне в proot роняет процесс (SIGABRT, пустой
mp3), поэтому фолбэк внутри того же процесса не успевает сработать.
Возвращает (path, voice_name). Включение: config.TTS_ENABLED / TTS_ENGINE."""
import asyncio
import re
import uuid

import config

VOICES = {
    "male": ("ru-RU-DmitryNeural", "Дмитрий"),
    "female": ("ru-RU-SvetlanaNeural", "Светлана"),
}


def _clean(text):
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[*_`#>[]()", " ", text)
    return re.sub(r"\s+", " ", text).strip()[:1200]


async def _edge(text, voice, path):
    import edge_tts

    await edge_tts.Communicate(text, voice).save(path)


def synthesize(text, gender="male"):
    if not config.TTS_ENABLED:
        raise RuntimeError("Озвучка выключена (TTS_ENABLED=false в .env)")
    text = _clean(text)
    if not text:
        raise ValueError("Пустой текст для озвучки")
    voice, display = VOICES.get(gender, VOICES["male"])
    path = config.TTS_DIR / f"tts_{uuid.uuid4().hex}.mp3"
    # Порядок движков: только явно заданный. Edge при TTS_ENGINE=edge,
    # иначе gTTS — на телефоне Edge роняет процесс, фолбэк не успевает.
    engines = ["edge", "gtts"] if config.TTS_ENGINE == "edge" else ["gtts"]
    last = None
    for eng in engines:
        try:
            path.unlink(missing_ok=True)
            if eng == "edge":
                asyncio.run(_edge(text, voice, str(path)))
            else:
                from gtts import gTTS

                gTTS(text=text, lang="ru").save(str(path))
            if path.exists() and path.stat().st_size > 0:
                name = f"Microsoft Edge TTS · {display}" if eng == "edge" else "gTTS"
                return path, name
            raise RuntimeError(f"{eng} вернул пустой файл")
        except Exception as e:
            print(f"[tts {eng}] {e}")
            last = e
    raise RuntimeError(f"Озвучка не вышла: {last}")


def cleanup(path):
    try:
        if path:
            # path может быть Path или str
            import os

            p = str(path)
            if os.path.exists(p):
                os.remove(p)
    except Exception:
        pass
