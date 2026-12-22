# Анализ продаж Superstore

**Автор:** Лапетв Игорь Вадимович.

## Исследовательский вопрос
Какие категории товаров и регионы приносят наибольшую выручку, как меняются продажи по месяцам и как связаны количество проданных товаров и сумма продаж?

## Данные
Открытый набор Superstore Sales Dataset, CSV `data/source.csv`.
Источник: https://github.com/larryt2003/Superstore-Sales-Dataset-2015-2018
Файл автоматически скачивается при первом запуске `src/load_data.py`, если его ещё нет.

Одна строка соответствует товарной позиции заказа. Основные поля: Order Date, Category, Region, Sales, Quantity, Profit.

## Запуск
python src/load_data.py
python src/analysis.py

Результаты появятся в `results/answers.txt`, графики — в `charts/`.

## NumPy
Массив `values` создаётся из столбца Sales; таблица `table` — из Sales и Quantity. В программе выводятся форма, среднее, максимум, количество значений выше среднего и срез первых трёх строк.

## DataLens
Ссылка на опубликованный дашборд: `dashboard/LINK.txt` 