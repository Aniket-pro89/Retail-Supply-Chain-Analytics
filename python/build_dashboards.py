"""Use the interactive dashboard instead of stale static previews."""
from pathlib import Path
import subprocess, sys
if __name__ == "__main__":
    root=Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable,"-m","streamlit","run",str(root/"dashboard/app.py")],cwd=root,check=True)
