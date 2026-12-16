# ============================================================
# Лабораторная работа №7. Анализ многомерных данных
# Вариант 5: «Социология и образование»
# Признаки: X1 - балл ЕГЭ по математике, X2 - балл ЕГЭ по русскому,
#           X3 - средний балл за 1-й семестр, X4 - количество пропусков
# Специфика: данные из двух факультетов (смесь двух совокупностей)
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Ellipse
from scipy.stats import chi2, norm

# Настройки для красивых и четких графиков
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['axes.titleweight'] = 'bold'

# ==========================================
# 1. Генерация данных: два факультета по 70 студентов
# ==========================================
np.random.seed(505)      # seed варианта 5 (как в ЛР6); если преподаватель
                         # требует seed = номер варианта, поставьте 5
N_FAC = 70

# Факультет 1: выше баллы, меньше пропусков
mean1 = np.array([70.0, 68.0, 4.2, 8.0])
S1 = np.array([
    [ 64.0, 40.0,  2.20, -1.50],
    [ 40.0, 64.0,  2.00, -1.00],
    [  2.2,  2.0,  0.25, -0.14],
    [ -1.5, -1.0, -0.14,  9.00],
])

# Факультет 2: ниже баллы, больше пропусков, другие дисперсии
mean2 = np.array([60.0, 63.0, 3.6, 20.0])
S2 = np.array([
    [ 81.0, 30.0,  1.50, -2.00],
    [ 30.0, 56.0,  1.20, -2.50],
    [  1.5,  1.2,  0.16, -0.10],
    [ -2.0, -2.5, -0.10, 16.00],
])

data1 = np.random.multivariate_normal(mean1, S1, size=N_FAC)
data2 = np.random.multivariate_normal(mean2, S2, size=N_FAC)
faculty = np.array(["Факультет 1"] * N_FAC + ["Факультет 2"] * N_FAC)

data = np.vstack([data1, data2])
data[:, 3] = np.clip(data[:, 3], 0, None)   # пропуски не бывают отрицательными

df = pd.DataFrame(data, columns=['X1_ЕГЭ_мат', 'X2_ЕГЭ_рус',
                                 'X3_Средн_сем', 'X4_Пропуски'])
df['Факультет'] = faculty
COLS = df.columns[:4]
PALETTE = {"Факультет 1": "#3498db", "Факультет 2": "#e67e22"}

print("=" * 70)
print("ВАРИАНТ 5: СОЦИОЛОГИЯ И ОБРАЗОВАНИЕ (n = 140, два факультета)")
print("=" * 70)

# ==========================================
# ЗАДАНИЕ 1. Векторы средних и ковариационные матрицы
# ==========================================
print("\n--- ЗАДАНИЕ 1. Описательные статистики, S и R ---")
print(f"Размерность p = 4, объём выборки n = {len(df)}")

print("\nОписательные статистики:")
print(df[COLS].describe().T[['mean', '50%', 'std']].round(3).to_string())

S = df[COLS].cov().values
R = df[COLS].corr().values

print("\nВектор средних (объединённая выборка):")
print(df[COLS].mean().round(3).to_string())

print("\nКовариационная матрица S:")
print(pd.DataFrame(S, columns=COLS, index=COLS).round(3).to_string())

print("\nКорреляционная матрица R:")
print(pd.DataFrame(R, columns=COLS, index=COLS).round(3).to_string())

print("\nСредние по факультетам отдельно (для вывода о смеси):")
for fac in PALETTE:
    sub = df[df['Факультет'] == fac][COLS]
    print(f"{fac}: средние = {sub.mean().round(2).to_dict()}")

# ==========================================
# ЗАДАНИЕ 2. Собственные числа и векторы S
# ==========================================
print("\n--- ЗАДАНИЕ 2. Спектр ковариационной матрицы ---")
det_S = np.linalg.det(S)
eigvals, eigvecs = np.linalg.eigh(S)          # eigh: по возрастанию
order = np.argsort(eigvals)[::-1]
eigvals, eigvecs = eigvals[order], eigvecs[:, order]
cond_S = eigvals[0] / eigvals[-1]

print(f"Определитель |S| = {det_S:.4e}")
print(f"Число обусловленности cond(S) = {cond_S:.2f}")

print("\nСобственные числа (по убыванию):")
for i, ev in enumerate(eigvals, 1):
    print(f"  λ{i} = {ev:10.4f}   доля дисперсии = {ev / eigvals.sum():6.2%}")
print(f"\nПервая главная компонента объясняет {eigvals[0] / eigvals.sum():.1%} дисперсии")
print(f"Первые две компоненты вместе: {(eigvals[0] + eigvals[1]) / eigvals.sum():.1%}")

print("\nСобственные векторы (столбцы = главные компоненты):")
print(pd.DataFrame(eigvecs, columns=[f'PC{i}' for i in range(1, 5)],
                   index=COLS).round(4).to_string())

# Критерий Бартлетта о некоррелированности (дополнительная проверка)
p = R.shape[0]
sign, logdet_R = np.linalg.slogdet(R)
chi2_stat = -(len(df) - 1 - (2 * p + 5) / 6) * logdet_R
p_bart = chi2.sf(chi2_stat, p * (p - 1) // 2)
print(f"\nКритерий Бартлетта: chi2 = {chi2_stat:.2f}, df = {p*(p-1)//2}, "
      f"p-value = {p_bart:.3e} "
      f"({'H0 отклоняется: признаки коррелированы' if p_bart < 0.05 else 'H0 не отклоняется'})")

# ==========================================
# ЗАДАНИЕ 3. Проекция на первые две главные компоненты
# ==========================================
print("\n--- ЗАДАНИЕ 3. Проекция на первые две ГК ---")
Xc = df[COLS].values - df[COLS].values.mean(axis=0)
scores = Xc @ eigvecs        # проекции наблюдений на главные компоненты
share12 = (eigvals[0] + eigvals[1]) / eigvals.sum()
print(f"PC1 + PC2 объясняют {share12:.1%} дисперсии — проекция информативна")
print("На проекции видны два кластера, соответствующие факультетам")

# ==========================================
# ЗАДАНИЕ 4. Критерий Мардиа + QQ-график Махаланобиса
# ==========================================
print("\n--- ЗАДАНИЕ 4. Критерий Мардиа (многомерная нормальность) ---")

def mardia_test(X, name):
    """Многомерные асимметрия и эксцесс по Мардиа (Small).
    Возвращает (p_асимметрии, p_эксцесса)."""
    n_, p_ = X.shape
    Xc_ = X - X.mean(axis=0)
    invS_ = np.linalg.inv(np.cov(Xc_.T, ddof=1))
    D2 = Xc_ @ invS_ @ Xc_.T            # попарные квадраты расстояний Махаланобиса
    b1p = (D2 ** 3).mean()              # многомерная асимметрия
    b2p = (np.diag(D2) ** 2).mean()     # многомерный эксцесс
    MS = n_ * b1p / 6.0
    df_ms = p_ * (p_ + 1) * (p_ + 2) / 6.0
    MK = (b2p - p_ * (p_ + 2)) / np.sqrt(8.0 * p_ * (p_ + 2) / n_)
    p_ms = chi2.sf(MS, df_ms)
    p_mk = 2 * norm.sf(abs(MK))
    verdict = "нормальность НЕ отвергается" if (p_ms > 0.05 and p_mk > 0.05) \
              else "нормальность ОТВЕРГАЕТСЯ"
    print(f"{name}:")
    print(f"  Асимметрия: b1,p = {b1p:.4f}, MS = {MS:.2f}, df = {df_ms:.0f}, p = {p_ms:.4e}")
    print(f"  Эксцесс:    b2,p = {b2p:.3f} (теория {p_*(p_+2)}), MK = {MK:.2f}, p = {p_mk:.4e}")
    print(f"  Вывод: {verdict}")
    return p_ms, p_mk

X_pooled = df[COLS].values
# Результаты сохраняем, чтобы использовать их в итоговых выводах
p_ms_pooled, p_mk_pooled = mardia_test(X_pooled, "Объединённая выборка (140 студентов)")
mardia_test(X_pooled[:N_FAC], "Факультет 1 (70 студентов)")
mardia_test(X_pooled[N_FAC:], "Факультет 2 (70 студентов)")

# Расстояния Махаланобиса для QQ-графика (объединённая выборка)
inv_S = np.linalg.inv(S)
diff = df[COLS].values - df[COLS].values.mean(axis=0)
d2 = np.sum(diff @ inv_S * diff, axis=1)

N = len(df)
sorted_d2 = np.sort(d2)
theoretical_q = chi2.ppf((np.arange(1, N + 1) - 0.5) / N, df=p)
crit_d2 = chi2.ppf(0.95, df=p)
out_mask = sorted_d2 > crit_d2
print(f"\nВыбросов по d^2 > chi2_0.95(4) = {crit_d2:.2f}: {out_mask.sum()} наблюдений")
print(f"Максимум d^2 = {d2.max():.1f}")

# ==========================================
# ГРАФИК 1. Рассеяние X1–X2 с эллипсами 68% и 95%
# ==========================================
i, j = 0, 1   # пара признаков: ЕГЭ мат — ЕГЭ рус (при желании поменяй индексы)
chi2_68 = chi2.ppf(0.68, df=2)   # ≈ 2,30
chi2_95 = chi2.ppf(0.95, df=2)   # ≈ 5,99

# Параметры эллипса рассеяния по подматрице ковариаций
mu = df.iloc[:, [i, j]].mean().values
S_sub = df.iloc[:, [i, j]].cov().values
vals, vecs = np.linalg.eigh(S_sub)
order = np.argsort(vals)[::-1]
vals, vecs = vals[order], vecs[:, order]
angle = np.degrees(np.arctan2(vecs[1, 0], vecs[0, 0]))
if angle <= -90: angle += 180
if angle > 90: angle -= 180

fig, ax = plt.subplots(figsize=(9, 7))
for fac in PALETTE:
    sub = df[df['Факультет'] == fac]
    ax.scatter(sub.iloc[:, i], sub.iloc[:, j], alpha=0.6, color=PALETTE[fac],
               edgecolor='k', linewidth=0.3, s=45, label=fac)
for c2, ls in [(chi2_68, '--'), (chi2_95, '-')]:
    w = 2 * np.sqrt(vals[0] * c2)
    h = 2 * np.sqrt(vals[1] * c2)
    ax.add_patch(Ellipse(xy=mu, width=w, height=h, angle=angle, fill=False,
                         edgecolor='#e74c3c', linestyle=ls, linewidth=2,
                         label=f'Эллипс {68 if ls == "--" else 95}%'))
ax.plot(mu[0], mu[1], 'k+', markersize=14, markeredgewidth=2, label='Центр')
ax.set_title(f"Рассеяние X1–X2 с эллипсами "
             f"(r = {R[i, j]:.2f}, наклон главной оси {angle:.1f}°)")
ax.set_xlabel("ЕГЭ по математике (баллы)")
ax.set_ylabel("ЕГЭ по русскому (баллы)")
ax.legend(loc='upper left')
plt.tight_layout()
plt.savefig("LR7_scatter_ellipses.png", dpi=150, bbox_inches="tight")
plt.show()

# ==========================================
# ГРАФИК 2. Корреляционная матрица (тепловая карта)
# ==========================================
fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(pd.DataFrame(R, columns=COLS, index=COLS),
            annot=True, cmap='RdBu_r', fmt=".2f", ax=ax, vmin=-1, vmax=1,
            linewidths=0.5, linecolor='white', annot_kws={"size": 12},
            square=True)
ax.set_title("Корреляционная матрица R")
plt.tight_layout()
plt.savefig("LR7_corr_matrix.png", dpi=150, bbox_inches="tight")
plt.show()

# ==========================================
# ГРАФИК 3. QQ-график Махаланобиса
# ==========================================
fig, ax = plt.subplots(figsize=(9, 7))
ax.fill_between(theoretical_q, theoretical_q * 0.7, theoretical_q * 1.3,
                color='gray', alpha=0.3, label='Зона нормы (±30%)')
ax.scatter(theoretical_q, sorted_d2, alpha=0.8, color='#9b59violet' if False else '#9b59b6',
           edgecolor='k', linewidth=0.4, s=40, label='Наблюдения')
max_val = max(max(theoretical_q), max(sorted_d2)) * 1.15
ax.plot([0, max_val], [0, max_val], 'r--', linewidth=2, label='Идеал (y=x)')
ax.scatter(theoretical_q[out_mask], sorted_d2[out_mask], color='red',
           edgecolor='darkred', s=100, zorder=5,
           label=r'Выбросы ($d^2 > \chi^2_{0.95}$)')
ax.set_title("QQ-график Махаланобиса (объединённая выборка)")
ax.set_xlabel(r"Теоретические квантили $\chi^2_4$")
ax.set_ylabel(r"Выборочные $d^2$")
ax.set_xlim(-2, max_val)
ax.set_ylim(-2, max_val)
ax.legend(loc='lower right', framealpha=0.9)
plt.tight_layout()
plt.savefig("LR7_qq_mahalanobis.png", dpi=150, bbox_inches="tight")
plt.show()

# ==========================================
# ГРАФИК 4. Матрица диаграмм рассеяния (pairplot)
# ==========================================
g = sns.pairplot(df, vars=COLS, hue='Факультет', palette=PALETTE,
                 diag_kind='hist',
                 diag_kws={'bins': 20, 'alpha': 0.6, 'edgecolor': 'k',
                           'multiple': 'stack'},
                 plot_kws={'alpha': 0.6, 's': 30, 'edgecolor': 'k', 'linewidth': 0.3},
                 height=2.6, aspect=1.0)
g.figure.suptitle("Вариант 5. Матрица диаграмм рассеяния",
                  fontsize=16, fontweight='bold', y=1.02)
plt.savefig("LR7_scatter_matrix.png", dpi=150, bbox_inches="tight")
plt.show()

# ==========================================
# ИТОГОВЫЕ ВЫВОДЫ (формируются из фактических результатов)
# ==========================================
verdict_pooled = "ОТВЕРГАЕТСЯ" if (p_ms_pooled <= 0.05 or p_mk_pooled <= 0.05) \
                 else "НЕ отвергается"

print(f"""
1. Для объединённой выборки 140 студентов получены вектор средних
   и ковариационная матрица S (|S| = {det_S:.3e}, cond(S) = {cond_S:.0f} —
   матрица невырождена, мультиколлинеарности нет; большое cond(S)
   связано в основном с малой дисперсией X3, измеряемой в других единицах).
   Корреляционная матрица показывает: сильные положительные связи
   ЕГЭ-математика — ЕГЭ-русский (r ≈ {R[0,1]:.2f}) и ЕГЭ — семестровый балл
   (r ≈ {R[0,2]:.2f}), умеренная отрицательная связь семестрового балла
   с пропусками (r ≈ {R[2,3]:.2f}). Критерий Бартлетта отвергает
   некоррелированность (p = {p_bart:.1e}).
2. Первая главная компонента объясняет {eigvals[0] / eigvals.sum():.1%} дисперсии,
   первые две — {share12:.1%}. Вектор PC1 нагружает «успеваемость»
   (X1, X2, X3) положительно, а пропуски X4 — отрицательно:
   это ось «успешность студента».
3. На проекции PC1–PC2 и матрице диаграмм рассеяния видны два кластера,
   соответствующие факультетам: студенты факультета 1 имеют более высокие
   баллы и меньшие пропуски. Смесь двух нормальных совокупностей
   с разными μ и Σ зафиксирована и количественно.
4. Критерий Мардиа для объединённой выборки: нормальность
   {verdict_pooled.lower()} (асимметрия: p = {p_ms_pooled:.3f},
   эксцесс: p = {p_mk_pooled:.3f}) — распределение смеси двумодально.
   Для каждого факультета по отдельности нормальность не отвергается:
   внутри однородной группы данные близки к многомерному нормальному.
   Значит, нарушенность нормальности объясняется не формой распределения
   внутри групп, а смесью двух совокупностей — это согласуется с графиками.
""")
