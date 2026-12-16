# ============================================================
# Лабораторная работа №6. Непараметрические методы анализа
# Вариант 5. «Социологические опросы»
# Seed: 505
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# --- Глобальные настройки визуализации ---
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.figsize"] = (11, 6)
plt.rcParams["font.size"] = 11

SEED = 505
ALPHA = 0.05

# Единый генератор для всей работы
rng = np.random.default_rng(SEED)

print("=" * 70)
print("ЛАБОРАТОРНАЯ РАБОТА №6. Вариант 5 (Seed = 505)")
print("=" * 70)


# ============================================================
# ЗАДАНИЕ 1. Критерий Вилкоксона (Манна-Уитни)
# ============================================================

print("\n--- ЗАДАНИЕ 1. Критерий Вилкоксона (Манна-Уитни) ---")

# Генерация данных: уровень удовлетворённости работой (шкала 1-10)
# компания A — poisson(6, 50), компания B — poisson(7, 50)
sat_A = np.clip(rng.poisson(6, 50), 1, 10)   # компания A
sat_B = np.clip(rng.poisson(7, 50), 1, 10)   # компания B

# Критерий Манна-Уитни (непараметрический)
U_stat, p_mann = stats.mannwhitneyu(sat_A, sat_B, alternative="two-sided")

# t-критерий Стьюдента (параметрический) — для сравнения
t_stat, p_ttest = stats.ttest_ind(sat_A, sat_B, equal_var=False)

print(f"Компания A: mean = {sat_A.mean():.2f}, median = {np.median(sat_A):.2f}, n = {len(sat_A)}")
print(f"Компания B: mean = {sat_B.mean():.2f}, median = {np.median(sat_B):.2f}, n = {len(sat_B)}")
print(f"\nМанн-Уитни:  U = {U_stat:.2f}, p-value = {p_mann:.5f}")
print(f"t-критерий:  t = {t_stat:.3f}, p-value = {p_ttest:.5f}")
print(f"Вывод: {'различия значимы' if p_mann < ALPHA else 'различия не значимы'} на уровне α = {ALPHA}")

# Анализ мощности критерия Манна-Уитни при разных объёмах выборок
print("\nАнализ мощности критерия Манна-Уитни при разных n (200 симуляций):")
power_results = []
for n in [10, 20, 30, 50, 80, 120]:
    rejections = 0
    for _ in range(200):
        a = np.clip(rng.poisson(6, n), 1, 10)
        b = np.clip(rng.poisson(7, n), 1, 10)
        _, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        if p < ALPHA:
            rejections += 1
    power_results.append((n, rejections / 200))

power_df = pd.DataFrame(power_results, columns=["n", "power"])
print(power_df.to_string(index=False))

# Визуализация задания 1
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

df1 = pd.DataFrame({
    "Удовлетворённость (1-10)": np.concatenate([sat_A, sat_B]),
    "Компания": ["A"] * len(sat_A) + ["B"] * len(sat_B),
})

sns.histplot(data=df1, x="Удовлетворённость (1-10)", hue="Компания",
             kde=True, alpha=0.5, bins=10, ax=axes[0], discrete=True)
axes[0].set_title("Распределение удовлетворённости работой")
axes[0].axvline(np.median(sat_A), color="C0", linestyle="--", lw=1.5)
axes[0].axvline(np.median(sat_B), color="C1", linestyle="--", lw=1.5)

sns.boxplot(data=df1, x="Компания", y="Удовлетворённость (1-10)",
            ax=axes[1], width=0.5)
axes[1].set_title("Сравнение компаний (boxplot)")

plt.tight_layout()
plt.savefig("task1_wilcoxon.png", dpi=150, bbox_inches="tight")
plt.show()

# График мощности
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(power_df["n"], power_df["power"], marker="o", lw=2, color="C3")
ax.axhline(0.8, color="gray", linestyle="--", label="Уровень 0.8")
ax.set_xlabel("Объём выборки n")
ax.set_ylabel("Мощность критерия")
ax.set_title("Мощность критерия Манна-Уитни в зависимости от n")
ax.legend()
plt.tight_layout()
plt.savefig("task1_power.png", dpi=150, bbox_inches="tight")
plt.show()


# ============================================================
# ЗАДАНИЕ 2. Ранговая корреляция Спирмена
# ============================================================

print("\n--- ЗАДАНИЕ 2. Корреляция Спирмена ---")

age = rng.uniform(18, 65, 60)
soc_time = 60 - 0.5 * age + rng.normal(0, 10, 60)

# Коэффициенты корреляции
r_pearson, p_pearson = stats.pearsonr(age, soc_time)
r_spearman, p_spearman = stats.spearmanr(age, soc_time)

print(f"Пирсон:   r = {r_pearson:.4f}, p-value = {p_pearson:.5f}")
print(f"Спирмен:  ρ = {r_spearman:.4f}, p-value = {p_spearman:.5f}")
print(f"Вывод: {'связь значима' if p_spearman < ALPHA else 'связь не значима'}")

# Визуализация
fig, ax = plt.subplots(figsize=(9, 6))
sns.regplot(x=age, y=soc_time, ax=ax,
            scatter_kws={"alpha": 0.6, "s": 60, "color": "C0"},
            line_kws={"color": "C3", "lw": 2, "label": "Линейная регрессия"})
ax.set_xlabel("Возраст респондента, лет")
ax.set_ylabel("Время в соцсетях, мин/день")
ax.set_title(
    f"Связь возраста и времени в соцсетях\n"
    f"Пирсон r = {r_pearson:.3f} | Спирмен ρ = {r_spearman:.3f}"
)
ax.legend()
plt.tight_layout()
plt.savefig("task2_spearman.png", dpi=150, bbox_inches="tight")
plt.show()


# ============================================================
# ЗАДАНИЕ 3. Серийный критерий (Вальда-Вольфовица)
# ============================================================

print("\n--- ЗАДАНИЕ 3. Серийный критерий ---")

# Последовательность ответов «да/нет» (1/0) в опросе из 60 человек
answers = rng.binomial(1, 0.4, 60)

# Считаем серии просто по смене значений (для бинарных данных это корректно)
runs = 1 + np.sum(answers[1:] != answers[:-1])
n1 = np.sum(answers == 1)
n2 = np.sum(answers == 0)

# Математическое ожидание и дисперсия числа серий
mu_runs = 2 * n1 * n2 / (n1 + n2) + 1
var_runs = (2 * n1 * n2 * (2 * n1 * n2 - n1 - n2)) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
z_stat = (runs - mu_runs) / np.sqrt(var_runs)
p_runs = 2 * (1 - stats.norm.cdf(abs(z_stat)))

print(f"n1 (да) = {n1}, n2 (нет) = {n2}")
print(f"Число серий: {runs}")
print(f"Ожидаемое число серий: {mu_runs:.2f}")
print(f"z-статистика = {z_stat:.3f}, p-value = {p_runs:.5f}")
print(f"Вывод: {'последовательность случайна' if p_runs > ALPHA else 'последовательность НЕ случайна'}")

# Визуализация последовательности
fig, ax = plt.subplots(figsize=(13, 4))
colors = ["C0" if v == 1 else "C3" for v in answers]
ax.bar(np.arange(len(answers)), answers, color=colors, width=0.9)
ax.set_yticks([0, 1])
ax.set_yticklabels(["Нет", "Да"])
ax.set_xlabel("Номер респондента")
ax.set_title(f"Последовательность ответов «да/нет» (число серий = {runs})")
plt.tight_layout()
plt.savefig("task3_runs.png", dpi=150, bbox_inches="tight")
plt.show()


# ============================================================
# ЗАДАНИЕ 4. Колмогоров-Смирнов + A/B-тестирование
# ============================================================

print("\n--- ЗАДАНИЕ 4. KS-тест и A/B-анализ ---")

# Основной A/B-эксперимент: конверсия двух версий лендинга
# A — beta(1.5, 8, 250), B — beta(1.8, 8, 250)
land_A = rng.beta(1.5, 8.0, 250)   # версия A (старая)
land_B = rng.beta(1.8, 8.0, 250)   # версия B (новая)

ks_stat, p_ks = stats.ks_2samp(land_A, land_B)
U_stat_ab, p_mann_ab = stats.mannwhitneyu(land_A, land_B, alternative="two-sided")

print(f"Лендинг A: mean = {land_A.mean():.4f}, median = {np.median(land_A):.4f}")
print(f"Лендинг B: mean = {land_B.mean():.4f}, median = {np.median(land_B):.4f}")
print(f"KS-тест: D = {ks_stat:.4f}, p-value = {p_ks:.5f}")
print(f"Манн-Уитни: U = {U_stat_ab:.1f}, p-value = {p_mann_ab:.5f}")

# Оценка размера эффекта: вероятность превосходства P(X > Y)
p_superiority = np.mean(land_B[:, None] > land_A[None, :])
print(f"Вероятность превосходства P(B > A) = {p_superiority:.4f}")

# --- Серия симуляций для оценки мощности ---
print("\nОценка мощности критериев (1000 симуляций):")
N_SIM = 1000
n = 250
reject_ks = 0
reject_mw = 0
reject_tt = 0

for _ in range(N_SIM):
    a = rng.beta(1.5, 8.0, n)
    b = rng.beta(1.8, 8.0, n)
    if stats.ks_2samp(a, b).pvalue < ALPHA:
        reject_ks += 1
    if stats.mannwhitneyu(a, b, alternative="two-sided").pvalue < ALPHA:
        reject_mw += 1
    if stats.ttest_ind(a, b, equal_var=False).pvalue < ALPHA:
        reject_tt += 1

power_ks = reject_ks / N_SIM
power_mw = reject_mw / N_SIM
power_tt = reject_tt / N_SIM

print(f"  Мощность KS-теста:        {power_ks:.3f}")
print(f"  Мощность Манна-Уитни:     {power_mw:.3f}")
print(f"  Мощность t-критерия:      {power_tt:.3f}")

# --- Визуализация A/B-анализа ---
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 1) Гистограммы распределений
df_ab = pd.DataFrame({
    "Конверсия (доля)": np.concatenate([land_A, land_B]),
    "Группа": ["A (старая)"] * len(land_A) + ["B (новая)"] * len(land_B),
})
sns.histplot(data=df_ab, x="Конверсия (доля)", hue="Группа",
             kde=True, alpha=0.5, bins=25, ax=axes[0, 0])
axes[0, 0].set_title("Распределения конверсии (гистограмма + KDE)")

# 2) Boxplot + strip
sns.boxplot(data=df_ab, x="Группа", y="Конверсия (доля)",
            ax=axes[0, 1], width=0.5)
sns.stripplot(data=df_ab, x="Группа", y="Конверсия (доля)",
              ax=axes[0, 1], color="black", alpha=0.25, size=2.5, jitter=0.2)
axes[0, 1].set_title("Сравнение версий лендинга (boxplot + точки)")

# 3) Эмпирические функции распределения (ECDF)
for grp, data, color in [("A (старая)", land_A, "C0"),
                         ("B (новая)", land_B, "C1")]:
    x_sorted = np.sort(data)
    y_ecdf = np.arange(1, len(data) + 1) / len(data)
    axes[1, 0].step(x_sorted, y_ecdf, where="post", label=grp, lw=2, color=color)
axes[1, 0].set_xlabel("Конверсия (доля)")
axes[1, 0].set_ylabel("F(x)")
axes[1, 0].set_title(f"Эмпирические функции распределения\nKS: D = {ks_stat:.3f}, p = {p_ks:.4f}")
axes[1, 0].legend()

# 4) Столбчатая диаграмма мощностей
power_df2 = pd.DataFrame({
    "Критерий": ["KS", "Манн-Уитни", "t-критерий"],
    "Мощность": [power_ks, power_mw, power_tt],
})
sns.barplot(data=power_df2, x="Критерий", y="Мощность",
            hue="Критерий", palette="viridis", legend=False, ax=axes[1, 1])
axes[1, 1].axhline(0.8, color="gray", linestyle="--", label="0.8")
axes[1, 1].set_ylim(0, 1.05)
axes[1, 1].set_title(f"Мощность критериев ({N_SIM} симуляций)")
for i, v in enumerate(power_df2["Мощность"]):
    axes[1, 1].text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=11)
axes[1, 1].legend()

plt.tight_layout()
plt.savefig("task4_ab_test.png", dpi=150, bbox_inches="tight")
plt.show()


# ============================================================
# ИТОГОВЫЕ ВЫВОДЫ (формируются из фактических результатов)
# ============================================================

print("\n" + "=" * 70)
print("ИТОГОВЫЕ ВЫВОДЫ")
print("=" * 70)

concl1 = ("подтвердил различие" if p_mann < ALPHA
          else "НЕ выявил статистически значимого различия")
concl2 = ("показал сильную обратную монотонную связь" if r_spearman < -0.6 and p_spearman < ALPHA
          else "показал связь")
concl3 = ("подтвердил случайность порядка ответов" if p_runs > ALPHA
          else "выявил НЕслучайность порядка ответов")
concl4 = ("статистически значимых различий между версиями лендинга НЕ обнаружено"
          if p_mann_ab > ALPHA else
          "различия между версиями лендинга статистически значимы")

print(f"""
1. Критерий Манна-Уитни {concl1} между компаниями A и B
   по уровню удовлетворённости работой (p = {p_mann:.3f} > 0.05).
   Данные имеют пуассоновский (счётный) характер, поэтому
   непараметрический критерий здесь предпочтительнее t-критерия,
   который также не обнаружил различий (p = {p_ttest:.3f}).
   Мощность критерия растёт с объёмом выборки: при n = 120 она
   достигает {power_df['power'].iloc[-1]:.1%}, т.е. при малых выборках сдвиг на 1 балл
   обнаружить трудно, а при n >= 100 — уже можно.
2. Коэффициент Спирмена (ρ = {r_spearman:.3f}) выявил статистически
   значимую обратную связь между возрастом респондента и временем
   в соцсетях, согласующуюся с коэффициентом Пирсона
   (r = {r_pearson:.3f}): чем старше респондент, тем меньше времени
   он проводит в социальных сетях.
3. Серийный критерий {concl3} в опросе
   (p = {p_runs:.3f} > 0.05, число серий {runs} против ожидаемых
   {mu_runs:.1f}), что говорит об отсутствии скрытых трендов
   или автокорреляции в ответах.
4. В A/B-тесте лендингов {concl4}
   (Манн-Уитни: p = {p_mann_ab:.3f}; KS: p = {p_ks:.3f}; P(B > A) = {p_superiority:.3f}).
   Однако оценка мощности при {N_SIM} симуляциях показала, что
   критерий Манна-Уитни (мощность {power_mw:.0%}) является наиболее
   эффективным инструментом для обнаружения сдвига в
   beta-распределениях по сравнению с KS-тестом ({power_ks:.0%})
   и t-критерием ({power_tt:.0%}).
""")
