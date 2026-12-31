from providers import openrouter, deepseek, groq, gemini
from core.model_updater import load_registry

PROVIDER_MODULES = {
    "openrouter": openrouter,
    "groq": groq,
    "gemini": gemini,
    "deepseek": deepseek,
}


def smart_route(prompt, history=None):
    """
    Умный роутер: берет настройки и модели из models_registry.json,
    сначала пробует провайдеров с role='main', затем остальных включенных.
    """
    registry = load_registry()
    last_err = "Нет активных провайдеров"

    ordered_items = sorted(
        registry.items(),
        key=lambda item: 0 if item[1].get("role") == "main" else 1,
    )

    for name, cfg in ordered_items:
        if not cfg.get("enabled", True):
            continue
        module = PROVIDER_MODULES.get(name)
        if not module:
            continue

        model_name = cfg.get("model") or cfg.get("fallback")
        try:
            if name == "openrouter":
                reply, err = module.ask(prompt, model=model_name, history=history)
            elif name in ("groq", "gemini"):
                try:
                    reply, err = module.ask(prompt, model=model_name, history=history)
                except TypeError:
                    reply, err = module.ask(prompt, model=model_name)
            else:
                try:
                    reply, err = module.ask(prompt, history=history)
                except TypeError:
                    reply, err = module.ask(prompt)
        except Exception as e:
            reply, err = None, str(e)

        if reply:
            label = f"{name.capitalize()} ({model_name})" if model_name else name.capitalize()
            return reply, label

        last_err = err or "Пустой ответ"
        print(f"[-] {name} ({model_name}) упал: {last_err}")

    return f"⚠️ Все ИИ недоступны. Последняя ошибка: {last_err}", "None"
