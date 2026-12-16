import plotly.graph_objects as go
import numpy as np
import rich.console as cls
import rich.table as tbl
import tempfile
import webbrowser
import os
import math

np.random.seed(42) # для воспроизводимости

def f(x1, x2):
    return x1 * np.exp(x1) - (1 + np.exp(x1)) * np.cos(x2)

def printTable(name: str, _table: dict):
    """
    ## Вывод таблицы итераций в консоль через rich.
    """
    console = cls.Console()
    table = tbl.Table(title=name, show_lines=True, header_style='bold')

    for col in _table.keys():
        table.add_column(header=col, justify="center")

    n_rows = max((len(v) for v in _table.values()), default=0)

    for i in range(n_rows):
        row = []
        for values in _table.values():
            if i < len(values):
                val = values[i]
                if isinstance(val, float):
                    row.append(f"{val:.6f}")
                else:
                    row.append(str(val))
            else:
                row.append("—")
        table.add_row(*row)

    console.print()
    console.print(table)


def viewPlot(x1: tuple = (-2, 2), x2: tuple = (-2.6, 1.8), pt: tuple | None = None, n: int = 150):
    X1, X2 = np.meshgrid(np.linspace(*x1, n), np.linspace(*x2, n))
    Z = f(X1, X2)

    fig = go.Figure()
    fig.add_surface(x=X1, y=X2, z=Z, colorscale="Viridis",
                    opacity=0.9, showscale=False)

    if pt:
        fig.add_scatter3d(x=[pt[0]], y=[pt[1]], z=[pt[2]],
                          mode="markers+text",
                          marker=dict(size=8, color="crimson",
                          line=dict(color="black", width=1)),
                          text=[f"min ({pt[0]:.2f}; {pt[1]:.2f}; {pt[2]:.3f})"],
                          textposition="top center",
                          textfont=dict(color="crimson", size=12))

    fig.update_layout(
        title=r"f(x1, x2) = x_1 * e^{x_1} - (1 + e^{x_1}) * cos(x_2)",
        scene=dict(
            xaxis_title="x1", yaxis_title="x2", zaxis_title="f",
            aspectmode="manual",
            aspectratio=dict(x=1, y=(x2[1]-x2[0])/(x1[1]-x1[0]), z=0.5),
        ),
        margin=dict(l=0, r=0, t=40, b=0),
    )
    fig.show()

    fd, path = tempfile.mkstemp(suffix=".html")
    os.close(fd)
    fig.write_html(path, include_plotlyjs="cdn", auto_open=False)
    webbrowser.open(f"file://{os.path.abspath(path)}")


def hookeJeeves(f, x0, eps=0.05, delta0=(0.1, 0.1), lam=1.0, alpha=10.0, max_iter=100):
    # Шаг 1. Задать X^0, eps, шаги Delta_i, ускоряющий множитель lam,
    #        коэффициент уменьшения шага alpha. Положить k = 0.
    Xk = np.array(x0, dtype=float)
    d = np.array(delta0, dtype=float)          # вектор шагов Delta_i
    k = 0

    table = {'Итерация': [], 'x1': [], 'x2': [], 'f(Xk)': [], 'd1': [], 'd2': [],
             'Y(n+1)': [], 'f(Y)': [], 'Исслед. поиск': [],
             's': [], 'Z': [], 'f(Z)': []}

    def fmt(p):
        return "(" + "; ".join(f"{x:.4f}" for x in p) + ")"

    for _ in range(max_iter):
        fk = f(Xk[0], Xk[1])

        # Шаги 2-3. Исследующий поиск по координатным направлениям d_i, i = 1..n
        Y = Xk.copy()
        for i in range(len(Xk)):
            e = np.zeros(2)
            e[i] = 1.0
            if f(*(Y + d[i] * e)) < f(*Y):          # а) шаг удачен
                Y = Y + d[i] * e                     # Y^{i+1} = Y^i + Delta_i * d_i
            elif f(*(Y - d[i] * e)) < f(*Y):         # б) шаг в противоположную сторону
                Y = Y - d[i] * e                     # Y^{i+1} = Y^i - Delta_i * d_i
            # в) иначе Y^{i+1} = Y^i — точка не меняется

        fY = f(*Y)
        success = fY < fk                            # проверка: f(Y^{n+1}) < f(X^k)

        s = np.zeros(2)
        Z = Y.copy()
        fZ = fY
        l = 0

        if success:
            # Шаг 4. Поиск по образцу: Z^0 = X^k, Z^1 = Y^{n+1},
            # двигаемся Z^{l+2} = Z^{l+1} + lam*(Z^{l+1} - Z^l), пока f убывает
            Z0 = Xk.copy()
            Z1 = Y.copy()
            l = 0
            while True:
                Znext = Z1 + lam * (Z1 - Z0)
                if f(*Znext) < f(*Z1):
                    Z0, Z1 = Z1, Znext
                    l += 1
                else:
                    break
            # k = k+1, X^k = Z^{l+1}, Y^1 = X^k — к шагу 2
            Xk = Z1.copy()
            s = Z1 - Z0 if l > 0 else Z1 - Y         # направление спуска
            Z, fZ = Z1, f(*Z1)
        else:
            # Шаг 5. Проверка окончания
            if np.all(d <= eps):                     # все Delta_i <= eps — стоп
                break
            d = np.where(d > eps, d / alpha, d)      # Delta_i := Delta_i / alpha
            # X^{k+1} = X^k, Y^1 = X^k — к шагу 2

        table['Итерация'].append(k+1)
        table['x1'].append(Xk[0])
        table['x2'].append(Xk[1])
        table['f(Xk)'].append(f(*Xk))
        table['d1'].append(d[0])
        table['d2'].append(d[1])
        table['Y(n+1)'].append(fmt(Y))
        table['f(Y)'].append(fY)
        table['Исслед. поиск'].append("успешен" if success else "неудачен")
        table['s'].append(fmt(s))
        table['Z'].append(fmt(Z))
        table['f(Z)'].append(fZ)
        k += 1

    printTable("Метод Хука-Дживса", table)

    print(f"\n\nРезультат вычисления по методу ХУКА-ДЖИВСА")
    print(f"• Точка минимума: X^{k} = ({Xk[0]:.6f}; {Xk[1]:.6f})")
    print(f"• Значение в точке минимума: f(X*) = {f(*Xk):.6f} ± {eps})")
    print(f"• Конечные шаги: d1 = {d[0]}; d2 = {d[1]}")
    print(f"• Заняло итераций: {k}")
    print("=" * 58 + "\n\n")

    viewPlot(pt=(*Xk, f(*Xk)))

    return tuple(Xk), f(*Xk), k

def simplexSearch(f, x0, alpha=0.5, gamma=2.0, eps=0.05, max_iter=1000):
    N = 2

    def get_deltas(a):
        d1 = a * (math.sqrt(N + 1) + N - 1) / (N * math.sqrt(2))
        d2 = a * (math.sqrt(N + 1) - 1) / (N * math.sqrt(2))
        return d1, d2

    def build_simplex(base, a):
        d1, d2 = get_deltas(a)
        return [
            [base[0], base[1]],
            [base[0] + d2, base[1] + d1],
            [base[0] + d1, base[1] + d2],
        ]

    def fmt(v, worst=False):
        s = f"({v[0]:.4f}, {v[1]:.4f})"
        return s + (" (Худшая)" if worst else "")

    table = {
        'Итерация': [], 'alpha': [], 'Вершина 1': [], 'Вершина 2': [], 'Вершина 3': [],
        'Xcx': [], 'Xcy': [], 'Отражение': [], 'f(Отражение)': [], 'Действие': []
    }

    def log(k, X, a, xr=None, fr=None, action=""):
        F = [f(p[0], p[1]) for p in X]
        w = F.index(max(F))
        vs = [fmt(v, i == w) for i, v in enumerate(X)]
        
        # Вычисляем центр тяжести (для лога)
        others = [i for i in range(3) if i != w]
        xc1 = (X[others[0]][0] + X[others[1]][0]) / 2
        xc2 = (X[others[0]][1] + X[others[1]][1]) / 2

        table['Итерация'].append(k)
        table['alpha'].append(round(a, 5))
        table['Вершина 1'].append(vs[0])
        table['Вершина 2'].append(vs[1])
        table['Вершина 3'].append(vs[2])
        table['Xcx'].append(round(xc1, 4))
        table['Xcy'].append(round(xc2, 4))
        table['Отражение'].append(f"({xr[0]:.4f}, {xr[1]:.4f})" if xr else "—")
        table['f(Отражение)'].append(f"{fr:.4f}" if fr is not None else "—")
        table['Действие'].append(action)

    X = build_simplex(x0, alpha)
    log(0, X, alpha, action="Начальный симплекс")

    k = 0
    for k in range(1, max_iter + 1):
        F = [f(p[0], p[1]) for p in X]
        
        # Критерий остановки по методичке (формула 6): |max f - min f| < eps
        if (max(F) - min(F)) < eps:
            print(f"\n[!] Точность достигнута на итерации {k-1} (разброс f = {max(F)-min(F):.6f})")
            break

        best = F.index(min(F))
        worst = F.index(max(F))

        # Центр тяжести остальных вершин
        others = [i for i in range(3) if i != worst]
        xc = [(X[others[0]][0] + X[others[1]][0]) / 2,
              (X[others[0]][1] + X[others[1]][1]) / 2]
        
        # Отражение (λ=2)
        xr = [2 * xc[0] - X[worst][0], 2 * xc[1] - X[worst][1]]
        fr = f(xr[0], xr[1])

        # Если отражение лучше худшей вершины — ПРИНИМАЕМ
        if fr < F[worst]:
            X[worst] = xr
            log(k, X, alpha, xr, fr, "Принять")
        else:
            # Иначе — СЖИМАЕМ вокруг лучшей вершины
            alpha /= gamma
            if alpha < 1e-12:
                break
            X = build_simplex(X[best], alpha)
            log(k, X, alpha, xr, fr, "Сжать")

    F = [f(p[0], p[1]) for p in X]
    bi = F.index(min(F))
    xb = X[bi]
    
    printTable('Метод Нелдера-Мида (поиск по симплексу)', table)

    print(f"\n\nРезультат вычисления по методу ПОИСКА ПО СИМПЛЕКСУ (НЕЛДЕРА-МИДА)")
    print(f"• Точка минимума: x_min = ({xb[0]:.6f}; {xb[1]:.6f})")
    print(f"• Значение в точке минимума: f(x_min) = {f(xb[0], xb[1]):.6f} ± {eps}")
    print(f"• N = {N}; α = {alpha}; γ = {gamma}")
    print(f"• Заняло итераций: {k - 1}")
    print("="*58 + "\n\n")

    viewPlot(pt=(xb[0], xb[1], f(xb[0], xb[1])))

    return xb, f(xb[0], xb[1]), k - 1, table


def mainloop():
    while True:
        print("\n\n======== МЕНЮ ========")
        print("1. Метод Хука-Дживса")
        print("2. Метод Неда-Мидлера (по симплексу)")
        print("3. Показать график функции")
        print("4. Выход")
        c = int(input("-> "))

        if c == 1:
            hookeJeeves(f, (-2, -2.6), delta0=(0.1, 0.1))
    
        elif c == 2:
            simplexSearch(f, (-2, -2.6))
    
        elif c == 3:
            viewPlot()

        elif c == 4:
            return

        else:
            print("Неопознанная команда!\n\n")


if __name__ == "__main__":
    mainloop()