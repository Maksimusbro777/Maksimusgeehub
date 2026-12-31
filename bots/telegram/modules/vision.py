import requests
import base64
import config

def analyze_image(image_path, prompt_text=None):
    """Анализирует любое изображение и дает подробный ответ"""
    try:
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
        # Если пользователь не задал свой вопрос, используем стандартный (экспертный)
        if not prompt_text:
            prompt_text = (
                "Ты профессиональный ИИ-эксперт по IT, играм и программам. "
                "Внимательно посмотри на это изображение. "
                "1. Если это ошибка или синий экран — объясни, что случилось и как это исправить пошагово. "
                "2. Если это интерфейс программы или игры — опиши, что происходит, где находится пользователь и что ему нужно нажать. "
                "3. Если это код — найди ошибки и предложи исправленный вариант. "
                "4. Если это просто картинка — опиши её детально. "
                "Отвечай на русском языке, четко и структурированно."
            )
            
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={config.GEMINI_API_KEY}"
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt_text},
                    {"inline_data": {"mime_type": "image/jpeg", "data": encoded_string}}
                ]
            }]
        }
        
        r = requests.post(url, json=payload, timeout=40)
        if r.status_code != 200:
            return f"❌ Ошибка Gemini: HTTP {r.status_code}"
            
        data = r.json()
        if "candidates" not in data:
            return "❌ Gemini не смог распознать картинку."
            
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"❌ Ошибка при анализе фото: {e}"
