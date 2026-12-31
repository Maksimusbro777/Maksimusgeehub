import re
from core.ai_engine import get_ai_response

def split_items(text: str) -> list[str]:
    """Разбивает текст на пункты: по пустым строкам или строкам с '-', '1.', '•'."""
    raw = text.strip()
    if not raw:
        return []
    # если есть пустые строки — считаем их разделителями
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    if len(blocks) > 1:
        return blocks
    # иначе режем по строкам, начинающимся с маркера
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    items, cur = [], []
    for line in lines:
        if re.match(r"^(\d+[\.\)]|[-•*])\s+", line):
            if cur:
                items.append(" ".join(cur))
            cur = [re.sub(r"^(\d+[\.\)]|[-•*])\s+", "", line)]
        else:
            cur.append(line)
    if cur:
        items.append(" ".join(cur))
    return items or [raw]

def make_letter(description: str, index: int, total: int) -> str:
    prompt = (
        f"Пользователь описал задачу для письма №{index} из {total}.\\n"
        "Напиши одно готовое письмо: тема, приветствие, основной текст, подпись.\\n"
        "Не придумывай личные данные и факты. Если чего-то не хватает — "
        "оставляй заполнители в [квадратных скобках].\\n"
        "Пиши на языке пользователя. Письмо должно быть готово к копированию.\\n\\n"
        f"Описание:\\n{description}"
    )
    reply, _ = get_ai_response(prompt, role="letters")
    return reply.strip()
