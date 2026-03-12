import subprocess
import time
import os
import signal
import sys
from threading import Thread

# COLORS
GREEN = "\033[92m"
CYAN = "\033[96m"
RESET = "\033[0m"

def run_backend():
    print(f"{GREEN}[BACKEND] Starting FastAPI on port 8000...{RESET}")
    # Auto-detect venv
    venv_python = os.path.join(os.getcwd(), "venv", "bin", "python")
    python_cmd = venv_python if os.path.exists(venv_python) else sys.executable
    if os.path.exists(venv_python): print(f"{CYAN}[LAUNCHER] Using venv: {venv_python}{RESET}")
    
    subprocess.run([python_cmd, "-m", "uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

def run_frontend():
    print(f"{CYAN}[FRONTEND] Starting Vite on port 5173...{RESET}")
    # Change dir to frontend to run npm
    subprocess.run("npm run dev", shell=True, cwd="frontend")

if __name__ == "__main__":
    print("--- ARCHITECT LAUNCHER ---")
    
    # 1. Start Backend in a separate thread
    backend_thread = Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    time.sleep(2) # Give backend a moment
    
    # 2. Start Frontend (Blocking, so Ctrl+C works here)
    try:
        run_frontend()
    except KeyboardInterrupt:
        print("\nShutting down...")