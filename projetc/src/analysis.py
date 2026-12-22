from collections import defaultdict
from datetime import datetime
from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from load_data import load_rows

def number(row, key):
    value = row.get(key)

    if value is None or str(value).strip() == "":
        return 0.0

    return float(str(value).replace(",", "").replace("$", "").strip())

def total(values):
    return sum(values)

def average(values):
    return total(values) / len(values) if values else 0

def aggregate(rows, category_key, value_key):
    result = defaultdict(float)

    for row in rows:
        category = row.get(category_key)

        if category is None or str(category).strip() == "":
            category = "Не указана"

        result[str(category).strip()] += number(row, value_key)

    return dict(result)

def parse_date(value):
    if value is None or str(value).strip() == "":
        return None

    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            pass

    return None

def main():
    rows = load_rows()
    required = {"Order Date", "Category", "Region", "Sales", "Quantity"}
    missing = required - set(rows[0])
    if missing:
        raise ValueError(f"В CSV отсутствуют столбцы: {missing}")

    sales = [number(r, "Sales") for r in rows]
    quantities = [number(r, "Quantity") for r in rows]
    dates = [parse_date(r["Order Date"]) for r in rows]

    by_category = aggregate(rows, "Category", "Sales")
    by_region = aggregate(rows, "Region", "Sales")
    by_month = defaultdict(float)
    for row, date in zip(rows, dates):
        if date is None:
            continue

        by_month[date.strftime("%Y-%m")] += number(row, "Sales")

    # Две сравниваемые группы — регионы с максимальными и минимальными продажами.
    region_sorted = sorted(by_region.items(), key=lambda item: item[1], reverse=True)
    top_region = region_sorted[0]
    low_region = region_sorted[-1]

    # Производный показатель: средняя выручка на одну проданную единицу.
    revenue_per_unit = [s / q for s, q in zip(sales, quantities) if q != 0]

    lines = [
        f"Строк в файле: {len(rows)}",
        f"Общая выручка: ${total(sales):,.2f}",
        f"Средняя продажа в строке: ${average(sales):,.2f}",
        f"Категория с максимальной выручкой: {max(by_category, key=by_category.get)} "
        f"(${max(by_category.values()):,.2f})",
        f"Месяц с максимальной выручкой: {max(by_month, key=by_month.get)} "
        f"(${max(by_month.values()):,.2f})",
        f"Регион-лидер: {top_region[0]} (${top_region[1]:,.2f})",
        f"Регион с минимальной выручкой: {low_region[0]} (${low_region[1]:,.2f})",
        f"Разница между регионами: ${top_region[1] - low_region[1]:,.2f}",
        f"Средняя выручка на единицу товара (Sales / Quantity): "
        f"${average(revenue_per_unit):,.2f}",
    ]

    values = np.array(sales, dtype=float)
    table = np.array([[s, q] for s, q in zip(sales, quantities)], dtype=float)
    lines += [
        "",
        "NUMPY",
        f"Форма массива продаж: {values.shape}",
        f"Среднее значение: {values.mean():.2f}",
        f"Максимум: {values.max():.2f}",
        f"Количество значений выше среднего: {len(values[values > values.mean()])}",
        f"Форма таблицы Sales/Quantity: {table.shape}",
        f"Первые три строки и два столбца:\n{table[:3, :2]}",
    ]

    result_path = ROOT / "results" / "answers.txt"
    result_path.parent.mkdir(exist_ok=True)
    result_path.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    chart_dir = ROOT / "charts"
    chart_dir.mkdir(exist_ok=True)

    months = sorted(by_month)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(months, [by_month[m] for m in months], marker="o")
    ax.set(title="Выручка по месяцам", xlabel="Месяц", ylabel="Выручка, $")
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(chart_dir / "by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    cats = sorted(by_category, key=by_category.get, reverse=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(cats, [by_category[c] for c in cats])
    ax.set(title="Выручка по категориям", xlabel="Категория", ylabel="Выручка, $")
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(chart_dir / "by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(values, bins=30, edgecolor="black")
    ax.set(title="Распределение продаж", xlabel="Продажи, $", ylabel="Частота")
    fig.tight_layout()
    fig.savefig(chart_dir / "sales_histogram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(quantities, sales, alpha=0.45)
    ax.set(title="Связь количества и суммы продажи",
           xlabel="Количество товаров", ylabel="Продажи, $")
    fig.tight_layout()
    fig.savefig(chart_dir / "sales_vs_quantity.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    main()
