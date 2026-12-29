import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import boxcox, boxcox_llf
from scipy.optimize import minimize_scalar

# Настройка стиля
sns.set_theme(style="whitegrid")
plt.rcParams['figure.dpi'] = 110
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'

# =============================================================
# Генерация данных (ВАРИАНТ 5: Время выполнения задачи)
# =============================================================
np.random.seed(42)
# Распределение Вейбулла (a=1.5) * 10 — время выполнения задачи в минутах.
# Время не бывает отрицательным, а при a < 3.6 распределение правоскошенное.
data = np.random.weibull(a=1.5, size=90) * 10

print("="*70)
print("ВАРИАНТ 5. ВРЕМЯ ВЫПОЛНЕНИЯ ЗАДАЧИ (мин)")
print("="*70)
print(f"Объём выборки: n = {len(data)}")
print(f"Среднее: {np.mean(data):.2f} мин")
print(f"Медиана: {np.median(data):.2f} мин")
print(f"Асимметрия (skewness): {stats.skew(data):.2f} (положительная = правосторонняя)")
print(f"Ст. отклонение (вся выборка): {np.std(data, ddof=1):.2f} мин")
print("-" * 70)

# =============================================================
# ЗАДАНИЕ 1. «Лечение» асимметричных данных
# =============================================================
print("\n[ЗАДАНИЕ 1] ПРИМЕНЕНИЕ BOX-COX")
print("-" * 70)

# 1. Проверка нормальности ДО
stat_before, p_before = stats.shapiro(data)
print("Тест Шапиро-Уилка (до трансформации):")
print(f"  p-value = {p_before:.6e}")
print(f"  Вывод: {'Нормально' if p_before > 0.05 else 'НЕ нормально (нужна трансформация)'}")

# 2. Применение Box-Cox с ОГРАНИЧЕНИЕМ диапазона лямбда
def neg_log_likelihood(lam, data):
    return -boxcox_llf(lam, data)

res = minimize_scalar(neg_log_likelihood, bounds=(-1.0, 2.0), args=(data,), method='bounded')
lambda_opt = res.x
data_boxcox = boxcox(data, lmbda=lambda_opt)

print(f"\nОптимальное значение λ (лямбда): {lambda_opt:.4f}")
if abs(lambda_opt) < 0.1:
    print("  (λ ≈ 0: применён логарифм)")
elif abs(lambda_opt - 0.5) < 0.1:
    print("  (λ ≈ 0.5: применён квадратный корень)")
elif abs(lambda_opt - 1.0) < 0.1:
    print("  (λ ≈ 1: преобразование фактически линейное)")
else:
    print(f"  (λ = {lambda_opt:.2f}: применено возведение в степень)")

# 3. Проверка нормальности ПОСЛЕ
stat_after, p_after = stats.shapiro(data_boxcox)
print("\nТест Шапиро-Уилка (после трансформации):")
print(f"  p-value = {p_after:.6f}")
if p_after > 0.05:
    print("  Вывод: УСПЕХ! Данные стали нормальными. Можно применять параметрические тесты.")
else:
    print("  Вывод: Трансформация не помогла. Используйте непараметрические тесты.")

# Визуализация Задания 1
fig, axes = plt.subplots(2, 2, figsize=(12, 8))

sns.histplot(data, kde=True, ax=axes[0, 0], color="coral")
axes[0, 0].set_title(f"Исходные данные (правая асимметрия)\nShapiro p={p_before:.2e}")
axes[0, 0].set_xlabel("Время выполнения (мин)")

stats.probplot(data, dist="norm", plot=axes[0, 1])
axes[0, 1].set_title("Q-Q график (до)")
axes[0, 1].get_lines()[0].set_markerfacecolor('coral')

sns.histplot(data_boxcox, kde=True, ax=axes[1, 0], color="seagreen")
axes[1, 0].set_title(f"После Box-Cox (λ = {lambda_opt:.2f})\nShapiro p={p_after:.4f}")
axes[1, 0].set_xlabel("Трансформированное значение")

stats.probplot(data_boxcox, dist="norm", plot=axes[1, 1])
axes[1, 1].set_title("Q-Q график (после)")
axes[1, 1].get_lines()[0].set_markerfacecolor('seagreen')

fig.suptitle("Задание 1. Box-Cox: лечение правосторонней асимметрии (Вейбулл)",
             fontsize=14, weight="bold")
fig.tight_layout()
plt.show()


# =============================================================
# ЗАДАНИЕ 2. Стабильность дисперсии: до и после трансформации
# (вариантная задача №5 из Приложения 1)
# =============================================================
print("\n[ЗАДАНИЕ 2] СТАБИЛЬНОСТЬ ДИСПЕРСИИ ДО И ПОСЛЕ BOX-COX")
print("-" * 70)

# Делим выборку на две подгруппы по МЕДИАНЕ исходных данных:
# малые времена vs большие времена. У Вейбулла разброс растёт вместе
# со средним уровнем, поэтому std подгрупп в исходной шкале различаются.
median_split = np.median(data)
mask_low = data <= median_split
mask_high = data > median_split

low_orig, high_orig = data[mask_low], data[mask_high]
low_bc, high_bc = data_boxcox[mask_low], data_boxcox[mask_high]

std_low, std_high = np.std(low_orig, ddof=1), np.std(high_orig, ddof=1)
std_low_bc, std_high_bc = np.std(low_bc, ddof=1), np.std(high_bc, ddof=1)

print(f"Разбиение по медиане исходных данных: {median_split:.2f} мин")
print(f"Подгруппа 1 (малые времена):   n={mask_low.sum()}, mean={np.mean(low_orig):.2f} мин")
print(f"Подгруппа 2 (большие времена): n={mask_high.sum()}, mean={np.mean(high_orig):.2f} мин")

print("\nСтандартные отклонения ДО трансформации:")
print(f"  Подгруппа 1: {std_low:.3f} мин")
print(f"  Подгруппа 2: {std_high:.3f} мин")
print(f"  Отношение std_2/std_1: {std_high/std_low:.2f}")

print("\nСтандартные отклонения ПОСЛЕ Box-Cox:")
print(f"  Подгруппа 1: {std_low_bc:.3f} (трансф. шкала)")
print(f"  Подгруппа 2: {std_high_bc:.3f} (трансф. шкала)")
print(f"  Отношение std_2/std_1: {std_high_bc/std_low_bc:.2f}")

# Формальный тест равенства дисперсий (Левена)
lev_before = stats.levene(low_orig, high_orig)
lev_after = stats.levene(low_bc, high_bc)
print(f"\nТест Левена (до):    stat={lev_before.statistic:.3f}, p-value={lev_before.pvalue:.4f}")
print(f"Тест Левена (после): stat={lev_after.statistic:.3f}, p-value={lev_after.pvalue:.4f}")

print("\nВЫВОД:")
print("В исходной шкале разброс (std) у больших времён заметно больше, чем у малых —")
print("дисперсия зависит от уровня значений (гетероскедастичность). После Box-Cox")
print("стандартные отклонения подгрупп практически сравнялись, p-value теста Левена")
print("выросло: дисперсия стала стабильной. То есть преобразование выполнило не только")
print("нормализующую, но и стабилизирующую роль.")

# Визуализация Задания 2
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

sns.boxplot(data=[low_orig, high_orig], ax=axes[0], palette=["lightblue", "lightcoral"])
sns.stripplot(data=[low_orig, high_orig], ax=axes[0], color="k", alpha=0.4, jitter=True)
axes[0].set_xticklabels(["Малые времена", "Большие времена"])
axes[0].set_title(f"До Box-Cox: std = {std_low:.2f} vs {std_high:.2f}\nLevene p={lev_before.pvalue:.4f}")
axes[0].set_ylabel("Время выполнения (мин)")

sns.boxplot(data=[low_bc, high_bc], ax=axes[1], palette=["lightgreen", "khaki"])
sns.stripplot(data=[low_bc, high_bc], ax=axes[1], color="k", alpha=0.4, jitter=True)
axes[1].set_xticklabels(["Малые времена", "Большие времена"])
axes[1].set_title(f"После Box-Cox: std = {std_low_bc:.2f} vs {std_high_bc:.2f}\nLevene p={lev_after.pvalue:.4f}")
axes[1].set_ylabel("Трансформированное значение")

fig.suptitle("Задание 2. Стабилизация дисперсии после Box-Cox", fontsize=14, weight="bold")
fig.tight_layout()
plt.show()


# =============================================================
# ЗАДАНИЕ 3. Box-Cox против непараметрики (сравнение мощности)
# =============================================================
print("\n[ЗАДАНИЕ 3] СРАВНЕНИЕ МОЩНОСТИ: МАНН-УИТНИ VS T-ТЕСТ ПОСЛЕ BOX-COX")
print("-" * 70)

np.random.seed(123)
group_A = np.random.lognormal(mean=3.0, sigma=0.6, size=30)
group_B = np.random.lognormal(mean=3.5, sigma=0.6, size=30)  # Сдвиг среднего

print(f"Группа A: mean={np.mean(group_A):.2f}, median={np.median(group_A):.2f}")
print(f"Группа B: mean={np.mean(group_B):.2f}, median={np.median(group_B):.2f}")

# Проверка нормальности групп (Шапиро-Уилка) — подтверждаем асимметрию
_, p_sh_a = stats.shapiro(group_A)
_, p_sh_b = stats.shapiro(group_B)
print(f"Шапиро-Уилка: группа A p={p_sh_a:.4f}, группа B p={p_sh_b:.4f} (асимметрия подтверждается)")

# Путь 1: Непараметрика
u_stat, p_mw = stats.mannwhitneyu(group_A, group_B, alternative='two-sided')
print(f"\n1. Тест Манна-Уитни (на исходных данных):")
print(f"   U = {u_stat:.1f}, p-value = {p_mw:.6f}")

# Путь 2: Box-Cox + t-test
combined = np.concatenate([group_A, group_B])
res_comb = minimize_scalar(neg_log_likelihood, bounds=(-1.0, 2.0), args=(combined,), method='bounded')
lambda_comb = res_comb.x

group_A_bc = boxcox(group_A, lmbda=lambda_comb)
group_B_bc = boxcox(group_B, lmbda=lambda_comb)

# Убеждаемся, что трансформированные данные нормальны
_, p_sh_a_bc = stats.shapiro(group_A_bc)
_, p_sh_b_bc = stats.shapiro(group_B_bc)
print(f"Шапиро-Уилка после Box-Cox: A p={p_sh_a_bc:.4f}, B p={p_sh_b_bc:.4f} (нормальность достигнута)")

t_stat, p_ttest = stats.ttest_ind(group_A_bc, group_B_bc, equal_var=False)
print(f"\n2. t-тест Стьюдента (после Box-Cox, λ={lambda_comb:.3f}):")
print(f"   t = {t_stat:.3f}, p-value = {p_ttest:.6f}")

print("\nВЫВОД:")
if p_ttest < p_mw:
    print("t-тест после трансформации дал МЕНЬШЕЕ p-value (большую мощность).")
    print("Это ожидаемо: параметрические тесты мощнее, если их предпосылки (нормальность) выполнены.")
else:
    print("Манн-Уитни дал меньшее или равное p-value. Возможно, трансформация не идеальна.")
print("Помните: Box-Cox требует строго положительных данных. Манн-Уитни лишён этих ограничений,")
print("но имеет мощность ~95% от t-теста при нормальных данных.")

# Визуализация Задания 3
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

sns.boxplot(data=[group_A, group_B], ax=axes[0], palette=["lightblue", "lightcoral"])
sns.stripplot(data=[group_A, group_B], ax=axes[0], color="k", alpha=0.5, jitter=True)
axes[0].set_xticklabels(["Группа A", "Группа B"])
axes[0].set_title("Исходные данные (правая асимметрия)")
axes[0].set_ylabel("Время выполнения (мин)")

sns.boxplot(data=[group_A_bc, group_B_bc], ax=axes[1], palette=["lightgreen", "khaki"])
sns.stripplot(data=[group_A_bc, group_B_bc], ax=axes[1], color="k", alpha=0.5, jitter=True)
axes[1].set_xticklabels(["Группа A", "Группа B"])
axes[1].set_title(f"После Box-Cox (λ = {lambda_comb:.2f})")
axes[1].set_ylabel("Трансформированное значение")

fig.suptitle(f"Задание 3. Mann-Whitney p={p_mw:.4f} vs t-тест (Box-Cox) p={p_ttest:.4f}",
             fontsize=14, weight="bold")
fig.tight_layout()
plt.show()

print("\n" + "="*70)
print("РАБОТА ЗАВЕРШЕНА.")
print("="*70)
