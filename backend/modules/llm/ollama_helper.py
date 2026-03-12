import requests

def ask_ollama(prompt, model="llama3.2:1b", url="http://localhost:11434"):
    try:
        res = requests.post(f"{url}/api/chat", json={
            "model": model, "messages": [{"role": "user", "content": prompt}], "stream": False
        }, timeout=30)
        res.raise_for_status()
        return res.json().get("message", {}).get("content", "")
    except Exception as e:
        return f"Error calling Ollama: {e}"