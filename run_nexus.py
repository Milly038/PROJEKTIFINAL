import subprocess, time, sys

def main():
    print("🚀 Initializing Nexus Core...")
    back = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8000"])
    time.sleep(2)
    front = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "frontend/app.py"])
    try: front.wait()
    except KeyboardInterrupt:
        back.terminate()
        front.terminate()

if __name__ == "__main__": main()