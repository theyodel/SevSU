# ==============================================================
#  Лабораторная работа № 5
#  Корреляционный и регрессионный анализ (парная линейная модель)
# ==============================================================

import numpy as np
import scipy.stats as st
import statsmodels.api as sm
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

# ==============================================================
#  БЛОК 1. ИСХОДНЫЕ ДАННЫЕ  (вводить здесь)
# ==============================================================
#  Замените значения на данные своего варианта.
#  X — факторный признак, Y — результативный признак.
#  Количество наблюдений должно совпадать: len(X) == len(Y).

X = np.array([
    25.5, 71.0, 24.5, 74.30, 44.2, 52.8, 63.6, 46.3, 30.8, 23.1,
    15.7, 61.7, 40.9, 21.1, 71.6, 29.2, 39.0, 30.7, 54.0, 50.6,
    52.0, 28.6, 29.9, 27.8, 32.9, 20.1, 21.6, 77.5, 77.2, 23.2
], dtype=float)

Y = np.array([
    27.69, 45.18, 24.95, 43.81, 32.69, 35.86, 42.42, 31.94, 27.3, 23.99,
    21.15, 40.30, 31.85, 26.78, 43.42, 30.58, 29.84, 26.09, 36.85, 36.13,
    36.47, 29.67, 29.81, 27.36, 27.32, 22.79, 27.17, 46.55, 42.6, 22.56
], dtype=float)

# Точка для прогноза (задание варианта 5):
X_PROGNOZ = 60.0

# Уровень значимости:
ALPHA = 0.05

# ==============================================================
#  БЛОК 2. ПРОВЕРКА И ОПИСАТЕЛЬНАЯ СТАТИСТИКА
# ==============================================================
assert len(X) == len(Y), "X и Y должны иметь одинаковую длину"
n = len(X)

xbar, ybar = X.mean(), Y.mean()
sx, sy = X.std(ddof=1), Y.std(ddof=1)

print("=" * 60)
print("ОПИСАТЕЛЬНАЯ СТАТИСТИКА")
print("=" * 60)
print(f"n              = {n}")
print(f"Среднее X      = {xbar:.4f}")
print(f"Среднее Y      = {ybar:.4f}")
print(f"Ст. откл. X    = {sx:.4f}")
print(f"Ст. откл. Y    = {sy:.4f}")

# ==============================================================
#  БЛОК 3. КОРРЕЛЯЦИОННЫЙ АНАЛИЗ (коэффициент Пирсона)
# ==============================================================
r, p_value = st.pearsonr(X, Y)

# t-статистика для проверки значимости r
t_r = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
t_crit = st.t.ppf(1 - ALPHA/2, df=n - 2)

print("\n" + "=" * 60)
print("КОРРЕЛЯЦИОННЫЙ АНАЛИЗ")
print("=" * 60)
print(f"r Пирсона      = {r:.4f}")
print(f"p-value        = {p_value:.4e}")
print(f"t-статистика   = {t_r:.4f}")
print(f"t критич.      = {t_crit:.4f}  (df = {n-2}, alpha = {ALPHA})")
print("Вывод: связь",
      "статистически значима" if abs(t_r) > t_crit
      else "статистически незначима")
print(f"R^2 (r^2)      = {r**2:.4f}")

# ==============================================================
#  БЛОК 4. ПОСТРОЕНИЕ ЛИНЕЙНОЙ РЕГРЕССИИ (МНК)
# ==============================================================
X_design = sm.add_constant(X)           # добавляем столбец единиц для b0
model = sm.OLS(Y, X_design).fit()

b0, b1 = model.params
se_b0, se_b1 = model.bse
t_b0, t_b1 = model.tvalues
p_b0, p_b1 = model.pvalues
R2 = model.rsquared
R2_adj = model.rsquared_adj
F_stat = model.fvalue
p_F = model.f_pvalue

ci = model.conf_int(alpha=ALPHA)        # ДИ коэффициентов
resid = model.resid                     # остатки
fitted = model.fittedvalues             # предсказанные

print("\n" + "=" * 60)
print("УРАВНЕНИЕ РЕГРЕССИИ")
print("=" * 60)
print(f"y = {b0:.4f} + {b1:.4f} * x")
print(f"R^2            = {R2:.4f}")
print(f"R^2 скорр.     = {R2_adj:.4f}")
print(f"F-статистика   = {F_stat:.4f}")
print(f"p-value (F)    = {p_F:.4e}")
print("\nКоэффициенты:")
print(f"  b0 = {b0:.4f},  SE = {se_b0:.4f},  t = {t_b0:.4f},  "
      f"p = {p_b0:.4e},  95% ДИ = [{ci[0,0]:.4f}; {ci[0,1]:.4f}]")
print(f"  b1 = {b1:.4f},  SE = {se_b1:.4f},  t = {t_b1:.4f},  "
      f"p = {p_b1:.4e},  95% ДИ = [{ci[1,0]:.4f}; {ci[1,1]:.4f}]")

# ==============================================================
#  БЛОК 5. ДОВЕРИТЕЛЬНЫЕ ЗОНЫ И ПРОГНОЗ
# ==============================================================
x_grid = np.linspace(X.min(), X.max(), 200)
X_grid = sm.add_constant(x_grid, has_constant="add")
pred_grid = model.get_prediction(X_grid).summary_frame(alpha=ALPHA)

y_hat    = pred_grid["mean"].to_numpy()
mean_lo  = pred_grid["mean_ci_lower"].to_numpy()
mean_hi  = pred_grid["mean_ci_upper"].to_numpy()
obs_lo   = pred_grid["obs_ci_lower"].to_numpy()
obs_hi   = pred_grid["obs_ci_upper"].to_numpy()

# Точечный прогноз для X_PROGNOZ
X0 = sm.add_constant([X_PROGNOZ], has_constant="add")
p0 = model.get_prediction(X0).summary_frame(alpha=ALPHA)

y0      = p0["mean"].iloc[0]
mean0_lo = p0["mean_ci_lower"].iloc[0]
mean0_hi = p0["mean_ci_upper"].iloc[0]
obs0_lo  = p0["obs_ci_lower"].iloc[0]
obs0_hi  = p0["obs_ci_upper"].iloc[0]

print("\n" + "=" * 60)
print(f"ПРОГНОЗ ПРИ X = {X_PROGNOZ}")
print("=" * 60)
print(f"Точечный прогноз          y = {y0:.4f}")
print(f"95% ДИ среднего           = [{mean0_lo:.4f}; {mean0_hi:.4f}]")
print(f"95% ДИ индивидуального    = [{obs0_lo:.4f}; {obs0_hi:.4f}]")

# ==============================================================
#  БЛОК 6. ПОДРОБНАЯ ВИЗУАЛИЗАЦИЯ
# ==============================================================
fig = plt.figure(figsize=(14, 10))
gs = GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.30)

# ---------- График 1: диаграмма рассеяния + регрессия + зоны ----------
ax1 = fig.add_subplot(gs[0, :])
ax1.scatter(X, Y, s=55, color="steelblue",
            edgecolor="black", linewidth=0.5,
            label="Наблюдения", zorder=3)
ax1.plot(x_grid, y_hat, color="red", linewidth=2,
         label=f"Линия регрессии: y = {b0:.2f} + {b1:.2f}x", zorder=4)
ax1.fill_between(x_grid, mean_lo, mean_hi, color="red", alpha=0.15,
                 label="95% ДИ для среднего значения", zorder=2)
ax1.fill_between(x_grid, obs_lo, obs_hi, color="green", alpha=0.10,
                 label="95% ДИ для индивидуального значения", zorder=1)

# Вертикальная линия в точке среднего X
ax1.axvline(xbar, color="gray", linestyle=":", linewidth=1)
ax1.text(xbar, ax1.get_ylim()[1], "  x̄", color="gray",
         va="top", ha="left", fontsize=10)

# Точка прогноза
ax1.errorbar(X_PROGNOZ, y0,
             yerr=[[y0 - obs0_lo], [obs0_hi - y0]],
             fmt="o", color="darkorange", ecolor="darkorange",
             elinewidth=2, capsize=6, markersize=9,
             label=f"Прогноз при x = {X_PROGNOZ}: y = {y0:.2f}", zorder=5)

ax1.set_xlabel("X (факторный признак)", fontsize=11)
ax1.set_ylabel("Y (результативный признак)", fontsize=11)
ax1.set_title("Парная линейная регрессия и доверительные зоны",
              fontsize=13, fontweight="bold")
ax1.grid(alpha=0.3)
ax1.legend(loc="upper left", fontsize=9)

# ---------- График 2: остатки vs X ----------
ax2 = fig.add_subplot(gs[1, 0])
ax2.scatter(fitted, resid, s=45, color="purple",
            edgecolor="black", linewidth=0.5)
ax2.axhline(0, color="red", linestyle="--", linewidth=1)
ax2.set_xlabel("Предсказанные значения ŷ", fontsize=10)
ax2.set_ylabel("Остатки e = y − ŷ", fontsize=10)
ax2.set_title("Остатки vs предсказанные значения", fontsize=11)
ax2.grid(alpha=0.3)

# ---------- График 3: QQ-plot остатков ----------
ax3 = fig.add_subplot(gs[1, 1])
sm.qqplot(resid, line="45", fit=True, ax=ax3,
          markerfacecolor="teal", markeredgecolor="black", markersize=5)
ax3.set_title("QQ-график остатков (проверка нормальности)", fontsize=11)
ax3.grid(alpha=0.3)

plt.suptitle("Лабораторная работа №5. Корреляционно-регрессионный анализ",
             fontsize=14, fontweight="bold", y=0.99)
plt.savefig("LR5_regression_full.png", dpi=150, bbox_inches="tight")
plt.show()

# ==============================================================
#  БЛОК 7. ДОПОЛНИТЕЛЬНЫЕ ЧИСЛОВЫЕ ПРОВЕРКИ
# ==============================================================
print("\n" + "=" * 60)
print("ДОПОЛНИТЕЛЬНАЯ ДИАГНОСТИКА")
print("=" * 60)

# 1. Сумма остатков должна быть ≈ 0
print(f"Сумма остатков                 = {resid.sum():.6e}")

# 2. Остаточная дисперсия и стандартная ошибка
s_e2 = (resid**2).sum() / (n - 2)
s_e = np.sqrt(s_e2)
print(f"Остаточная дисперсия s_e^2     = {s_e2:.4f}")
print(f"Ст. ошибка регрессии s_e       = {s_e:.4f}")

# 3. Ручная проверка b1 и b0
Sxx = ((X - xbar)**2).sum()
Sxy = ((X - xbar) * (Y - ybar)).sum()
b1_manual = Sxy / Sxx
b0_manual = ybar - b1_manual * xbar
print(f"b1 (вручную)                   = {b1_manual:.4f}")
print(f"b0 (вручную)                   = {b0_manual:.4f}")

# 4. Коэффициент детерминации вручную
R2_manual = r**2
print(f"R^2 (r^2)                      = {R2_manual:.4f}")

# 5. Проверка нормальности остатков (Shapiro-Wilk)
sh_stat, sh_p = st.shapiro(resid)
print(f"Shapiro-Wilk W = {sh_stat:.4f}, p = {sh_p:.4e}  "
      f"({'нормальны' if sh_p > 0.05 else 'не нормальны'})")

# 6. Проверка гомоскедастичности (корреляция |e| и X)
rho_abs, p_abs = st.spearmanr(np.abs(resid), X)
print(f"Спирмен |e| vs X: rho = {rho_abs:.4f}, p = {p_abs:.4e}  "
      f"({'гомоскедастичны' if p_abs > 0.05 else 'гетероскедастичны'})")