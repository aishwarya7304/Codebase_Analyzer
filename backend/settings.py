import json, os
from pydantic import BaseModel

SETTINGS_FILE = "user_settings.json"

class AppSettings(BaseModel):
    current_project_path: str = "." 
    allowed_extensions: list[str] = [".py", ".js", ".jsx", ".ts", ".tsx", ".md", ".java", ".cpp", ".go", ".rs", ".css", ".html", ".json"]
    blacklist_dirs: list[str] = [".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build", ".DS_Store", "excalidraw", ".idea", ".vscode"]
    
    use_llm: bool = False
    llm_mode: str = "local" # local, cloud
    analysis_strategy: str = "smart" # smart, complete
    max_parallel: int = 3
    
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    cloud_provider: str = "google"
    cloud_api_key: str = ""
    cloud_model: str = "gemini-2.0-flash-exp"

def load_settings() -> AppSettings:
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f: return AppSettings(**json.load(f))
        except Exception as e:
            print(f"ERROR LOADING SETTINGS: {e}")
            pass
    print("Settings loaded.")
    return AppSettings()

def save_settings(settings: AppSettings):
    with open(SETTINGS_FILE, "w") as f: json.dump(settings.dict(), f, indent=2)


global_settings = load_settings()