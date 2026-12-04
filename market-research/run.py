"""
run.py — Launcher for the Intelligent Market Research Assistant

Modes:
  python run.py flask       → starts the Flask API server (port 5000)
  python run.py streamlit   → starts the Streamlit UI (port 8501)
  python run.py both        → starts both simultaneously (default)
"""

import sys
import subprocess
import os
import threading
import time


def run_flask():
    print("🚀 Starting Flask API on http://localhost:5000 ...")
    subprocess.run(
        [sys.executable, "app.py"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )


def run_streamlit():
    print("🌐 Starting Streamlit UI on http://localhost:8501 ...")
    subprocess.run(
        [
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.headless", "false",
            "--browser.gatherUsageStats", "false",
        ],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )


def main():
    mode = sys.argv[1].lower() if len(sys.argv) > 1 else "both"

    if mode == "flask":
        run_flask()

    elif mode == "streamlit":
        run_streamlit()

    elif mode == "both":
        print("=" * 60)
        print("  Intelligent Market Research Assistant")
        print("  Powered by IBM watsonx.ai · Granite 3.3")
        print("=" * 60)
        print()

        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()

        time.sleep(2)  # Give Flask a moment to start before Streamlit
        run_streamlit()  # This blocks until Streamlit is closed

    else:
        print(f"Unknown mode: {mode!r}. Use: flask | streamlit | both")
        sys.exit(1)


if __name__ == "__main__":
    main()
