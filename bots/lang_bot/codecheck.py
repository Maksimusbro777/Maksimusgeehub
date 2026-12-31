"""Проверка кода: локальная статика (без запуска) + разбор нейросетью.

Локально: баланс скобок, синтаксис Python через compile(), поиск console.log/print-отладки,
отсутствие точки с запятой в C-подобных языках, todo/фиксми.
ИИ-разбор — через providers.ask (с профилем пользователя).
"""
import ast
import re

import providers
import store


def _strip_code_fence(text):
    text = text.strip()
    m = re.match(r"```(?:\w*)\n?(.*?)```", text, re.S)
    return m.group(1) if m else text


def local_checks(code, lang_hint=""):
    issues = []
    # Баланс скобок (игнорируем строки грубо — для быстрой проверки ок)
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    in_str = None
    for ch in code:
        if in_str:
            if ch == in_str:
                in_str = None
            continue
        if ch in "'\"`":
            in_str = ch
        elif ch in "([{":
            stack.append(ch)
        elif ch in ")]}" and stack and stack[-1] == pairs[ch]:
            stack.pop()
    if stack:
        issues.append(f"Не закрыты скобки: {''.join(stack)} — {len(stack)} шт.")
    if "TODO" in code.upper() or "FIXME" in code.upper():
        issues.append("Есть TODO/FIXME — недописанный код.")
    if re.search(r"\bconsole\.log\(", code):
        issues.append("Остальные console.log — убери перед продом (или оставь осознанно).")
    if re.search(r"^\s*print\(", code, re.M) and lang_hint not in ("python", ""):
        issues.append("print() есть не во всех языках — проверь, что ты не ошибся языком.")
    # Python-синтаксис на месте, без запуска
    if lang_hint == "python" or (not lang_hint and re.search(r"(def |import |print\()", code)):
        try:
            compile(code, "<user-code>", "exec")
            ast.parse(code)
        except SyntaxError as e:
            issues.append(f"Python SyntaxError: строка {e.lineno}: {e.msg}")
    # C-подобные: нет ; в конце строк с присваиванием
    if lang_hint in ("c", "cpp", "java", "go", "rust", "kotlin", "javascript"):
        bad = [i + 1 for i, ln in enumerate(code.splitlines())
               if re.match(r"\s*(int|float|double|char|var|let|const|String|auto)\b.*[=;]\s*$", ln)
               and not ln.rstrip().endswith(";") and "=" in ln]
        if bad and lang_hint != "go":  # в Go ; не обязательны
            issues.append(f"Возможно пропущена ';' в строках: {bad}")
    return issues


def check_code(user_id, raw_text):
    """raw_text: либо код целиком, либо сообщение с кодом в ```-блоке."""
    code = _strip_code_fence(raw_text)
    lang_hint = ""
    m = re.match(r"```(\w+)", raw_text.strip())
    if m:
        lang_hint = m.group(1).lower()
    issues = local_checks(code, lang_hint)
    profile = store.profile_for_ai(user_id)
    system = (
        "Ты senior-разработчик и репетитор. Проверяешь код ученика: ошибки, стиль, безопасность. "
        "Отвечай на русском, коротко и по делу: 1) что не так (если всё ок — скажи), "
        "2) как исправить с примером, 3) одна главная мысль на будущее. "
        + (f"Данные ученика: {profile}" if profile else "")
    )
    reply, provider, model = providers.ask(
        f"Проверь этот код (язык: {lang_hint or 'определи сам'}):\n\n{code[:4000]}",
        system=system,
    )
    local_txt = "\n".join(f"• {i}" for i in issues) if issues else "• Локальные проверки пройдены ✓"
    if reply:
        import html as _html

        safe_reply = _html.escape(reply)
        return f"🔍 <b>Локально:</b>\n{local_txt}\n\n🤖 <b>Разбор:</b>\n{safe_reply}" + providers.footer(provider, model)
    return (
        f"🔍 <b>Локально:</b>\n{local_txt}\n\n"
        "🤖 ИИ-разбор недоступен — все провайдеры легли или ключи недействительны. "
        "Локальные проверки выше работают без ИИ."
        + providers.footer(provider, model)
    )
