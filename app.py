import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# -----------------------------
# Заголовок приложения
# -----------------------------
st.title("Анализ данных о странах")

# -----------------------------
# Загрузка исходного датасета
# -----------------------------
df = pd.read_csv("countries.csv", sep=";", encoding="utf-8")

# -----------------------------
# Оставляем нужные столбцы
# -----------------------------
columns_needed = ["name", "area", "population", "continent", "currency_name"]
df = df[columns_needed]

# -----------------------------
# Преобразование типов
# -----------------------------
df["area"] = pd.to_numeric(df["area"], errors="coerce")
df["population"] = pd.to_numeric(df["population"], errors="coerce")

df["continent"] = df["continent"].astype(str)
df["currency_name"] = df["currency_name"].astype(str)
df["name"] = df["name"].astype(str)

# -----------------------------
# Очистка данных
# -----------------------------
df = df.dropna(subset=["area", "population", "continent", "currency_name", "name"])
df = df[(df["area"] > 0) & (df["population"] > 0)]

df = df.reset_index(drop=True)

# -----------------------------
# Новый признак: плотность населения
# -----------------------------
df["density"] = df["population"] / df["area"]

# -----------------------------
# Сохранение очищенного датасета
# -----------------------------
df.to_csv("clean.csv", index=False, sep=";", encoding="utf-8")

# -----------------------------
# Вывод таблицы
# -----------------------------
st.subheader("Первые строки датасета")
st.dataframe(df.head())

# =========================================================
# ГИПОТЕЗА 1
# =========================================================

st.subheader("Гипотеза 1: чем больше площадь страны, тем больше её население")

# Убираем страны с нулевой площадью или населением
df_plot = df[(df["area"] > 0) & (df["population"] > 0)]

fig1, ax1 = plt.subplots(figsize=(12, 6))

ax1.scatter(
    df_plot["area"],
    df_plot["population"],
    alpha=0.6,
    color="teal",
    edgecolor="k"
)

ax1.set_xscale("log")
ax1.set_yscale("log")

ax1.set_xlabel("Площадь страны, км²")
ax1.set_ylabel("Население, чел")
ax1.set_title("Зависимость населения от площади страны")

ax1.grid(True, which="both", linestyle="--", linewidth=0.5)

ax1.xaxis.set_major_formatter(
    mtick.FuncFormatter(lambda x, _: f"{int(x):,}")
)

ax1.yaxis.set_major_formatter(
    mtick.FuncFormatter(lambda y, _: f"{int(y):,}")
)

st.pyplot(fig1)

# Коэффициент корреляции
df_clean = df[(df["area"] > 0) & (df["population"] > 0)]

correlation = df_clean["area"].corr(df_clean["population"])

st.write(
    f"Коэффициент корреляции между площадью и населением: {correlation:.2f}"
)

# =========================================================
# ГИПОТЕЗА 2
# =========================================================

st.subheader("Гипотеза 2: маленькие страны имеют более высокую плотность населения")

# Подготовка данных
df_plot = df[(df["area"] > 0) & (df["population"] > 0)].copy()

# Плотность
df_plot["density"] = df_plot["population"] / df_plot["area"]

# Деление по медиане площади
median_area = df_plot["area"].median()

small = df_plot[df_plot["area"] <= median_area]
large = df_plot[df_plot["area"] > median_area]

# Средние значения
mean_small = small["density"].mean()
mean_large = large["density"].mean()

# -----------------------------
# Построение графика
# -----------------------------
fig2, ax2 = plt.subplots(figsize=(12, 6))

categories = ["Малые страны", "Большие страны"]
values = [mean_small, mean_large]

bars = ax2.bar(categories, values, edgecolor="black")

# Подписи значений на столбцах
for bar in bars:
    height = bar.get_height()

    ax2.text(
        bar.get_x() + bar.get_width()/2,
        height,
        f"{int(height):,}",
        ha='center',
        va='bottom'
    )

# Логарифмическая шкала
ax2.set_yscale("log")

# Оформление
ax2.set_ylabel("Средняя плотность населения (чел/км²)")
ax2.set_title("Сравнение средней плотности: малые и большие страны")

ax2.grid(True, which="both", linestyle="--", linewidth=0.5)

# Форматирование оси
ax2.yaxis.set_major_formatter(
    mtick.FuncFormatter(lambda y, _: f"{int(y):,}")
)

st.pyplot(fig2)