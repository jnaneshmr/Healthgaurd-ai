import os
import sys
import time
import subprocess
import webbrowser

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(REPO_DIR)
PYTHON_EXE = sys.executable

def main():
    print("=" * 60)
    print("🏥 HealthGuard AI - Unified Application Launcher")
    print("=" * 60)
    print(f"Working Directory : {REPO_DIR}")
    print(f"Python Executable : {PYTHON_EXE}")
    print("-" * 60)

    # 1. Start FastAPI backend (which serves the modern React + Tailwind UI at /)
    print("\n[1/2] 🚀 Starting FastAPI Backend & React UI on http://127.0.0.1:8000 ...")
    backend_cmd = [
        PYTHON_EXE, "-m", "uvicorn", "backend.app.main:app",
        "--host", "127.0.0.1", "--port", "8000"
    ]
    backend_proc = subprocess.Popen(backend_cmd, cwd=REPO_DIR)
    time.sleep(2)

    # 2. Open Web Browser to the React UI
    target_url = "http://127.0.0.1:8000"
    print(f"\n[2/2] 🌐 Launching Modern React Clinical Dashboard on {target_url} ...")
    try:
        webbrowser.open(target_url)
    except Exception:
        pass

    # 3. Start Streamlit in foreground
    streamlit_cmd = [
        PYTHON_EXE, "-m", "streamlit", "run", "frontend/streamlit_app.py",
        "--server.port", "8501",
        "--server.address", "127.0.0.1",
        "--browser.serverAddress", "127.0.0.1",
        "--browser.gatherUsageStats", "false"
    ]

    try:
        subprocess.run(streamlit_cmd, cwd=REPO_DIR)
    except KeyboardInterrupt:
        print("\nStopping HealthGuard AI services...")
    finally:
        if backend_proc.poll() is None:
            backend_proc.terminate()
            backend_proc.wait()
        print("✅ Services stopped successfully.")

if __name__ == "__main__":
    main()
