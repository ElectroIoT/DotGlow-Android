"""Renders every card to renders/<name>.mp4 (1920x1080, 30 fps). Usage: python scripts/render_all.py [name ...]"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NAMES = ["title", "mistake1", "mistake2", "lesson", "end"]

(HERE / "renders").mkdir(exist_ok=True)
for name in sys.argv[1:] or NAMES:
    cmd = ["npx", "--yes", "hyperframes@0.8.140", "render", "-c", "." if name == "title" else f"compositions/{name}.html", "-o", f"renders/{name}.mp4",
           "--quality", "delivery"]
    print(" ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=HERE, check=True, shell=True)
