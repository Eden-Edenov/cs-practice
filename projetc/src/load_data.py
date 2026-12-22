"""Загрузка CSV Superstore. Если файла нет, скачивает открытый исходник."""
import csv
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "source.csv"

def load_rows(path=DATA_PATH):
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
    if not rows:
        raise ValueError("CSV пустой или имеет неправильный формат.")
    return rows

if __name__ == "__main__":
    data = load_rows()
    print(f"Прочитано строк: {len(data)}")
    print("Столбцы:", ", ".join(data[0].keys()))