"""Copy the firmware's CHANGELOG.md into the app (the fallback of the Updates page when GitHub cannot be reached).

    python tools/sync_firmware_changelog.py [path-to-DotGlow-ESP32/CHANGELOG.md]

Run it for every app release. The app itself reads the newest changelog from GitHub when it is online.
"""
import shutil
import sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else 'D:/My Project/ElectroIoT/DotGlow-ESP32/CHANGELOG.md')
dst = Path(__file__).resolve().parent.parent / 'app' / 'src' / 'main' / 'assets' / 'firmware-changelog.md'
shutil.copyfile(src, dst)
print('copied', src, '->', dst)
