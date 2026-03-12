import backend.settings as app_settings
from .ollama_helper import ask_ollama
from .cloud_helper import ask_cloud

def get_llm_response(prompt):
    settings = app_settings.global_settings
    if not settings.use_llm:
        return "LLM Analysis is disabled."

    mode = settings.llm_mode.lower()
    if mode == "local":
        return ask_ollama(prompt, settings.ollama_model, settings.ollama_url)
    elif mode == "cloud":
        return ask_cloud(prompt, settings.cloud_api_key, settings.cloud_model)
    return f"Error: Invalid LLM_MODE '{mode}'."