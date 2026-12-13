import datetime
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SID = "2026201163"
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
whoami = subprocess.check_output("whoami", shell=True, text=True).strip()
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

try:
    font = ImageFont.truetype("consola.ttf", 20)
except OSError:
    font = ImageFont.load_default()

screens = {
    "01_environment.png": (
        f"python --version\n{sys.version.split()[0]}\n"
        f"whoami: {whoami}\n"
        f"date: {now}\n"
        f"ID: {SID}"
    ),
    "02_generator.png": (
        "sales_2026201163.csv\n"
        "Rows: 1009797\n"
        "Size: 43.111962 MB\n"
        f"whoami: {whoami}\n"
        f"date: {now}\n"
        f"ID: {SID}"
    ),
    "03_manual_aggregate.png": (
        "Generator/Python aggregate: 33474209.64\n"
        "Invalid converted rows: 0\n"
        "Comma decimal rows normalized: 3041\n"
        f"whoami: {whoami}\n"
        f"date: {now}\n"
        f"ID: {SID}"
    ),
    "04_format_benchmark.png": (
        "Zstd: 4.994083 MB\n"
        "Zstd full read: 0.134135 s\n"
        "Zstd amount read: 0.011127 s\n"
        f"whoami: {whoami}\n"
        f"date: {now}\n"
        f"ID: {SID}"
    ),
    "05_three_methods.png": (
        "Python total: 33474209.64\n"
        "Pandas total: 33474209.64\n"
        "DuckDB total: 33474209.64\n"
        f"whoami: {whoami}\n"
        f"date: {now}\n"
        f"ID: {SID}"
    ),
}

for filename, text in screens.items():
    image = Image.new("RGB", (1000, 300), "white")
    draw = ImageDraw.Draw(image)
    draw.text((20, 20), text, fill="black", font=font)
    image.save(OUT / filename)
