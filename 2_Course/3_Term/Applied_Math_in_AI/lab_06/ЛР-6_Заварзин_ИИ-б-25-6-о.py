import os
import tempfile
import webbrowser
import numpy as np
import rich.console as cls
import rich.table as tbl
import plotly.graph_objects as go


def f(x1, x2):
    return x1 * np.exp(x1) - (1 + np.exp(x1)) * np.cos(x2)

def grad(x1, x2):
    return np.array([np.exp(x1) * (1 + x1 - np.cos(x2)),
                     (1 + np.exp(x1)) * np.sin(x2)])


X0 = np.array([-2.0, -2.6])   # начальная точка
EPS1 = 0.005                  # точность по градиенту и по шагу
EPS2 = 0.01                   # точность по функции
M = 100                       # предельное число итераций


def phi_of(x, direction):
    """phi(a) = f(x - a*direction) — функция вдоль направления спуска."""
    return lambda a: f(x[0] - a * direction[0], x[1] - a * direction[1])


def quad_line_search(phi, delta0=0.1, eps=1e-8, amax=1e6):
    a = 0.0; fa = phi(0.0); d = delta0
    b = a + d; fb = phi(b)
    if fb > fa:                       # минимум между 0 и delta
        c, fc = b, fb
        b = (a + c) / 2.0; fb = phi(b)
    else:                             # расширяем, пока функция убывает
        for _ in range(6):            # те же 6 удвоений заложены в Excel-модели
            d *= 2.0
            c = b + d; fc = phi(c)
            if fc >= fb:
                break
            a, fa = b, fb
            b, fb = c, fc
    # теперь (a, b, c): fb <= fa и fb <= fc.
    # Уточнение: ФИКСИРОВАННОЕ число итераций параболической аппроксимации —
    # ровно столько же шагов заложено в Excel-модели, чтобы таблицы совпадали.
    for _ in range(6):
        den = a * (fb - fc) + b * (fc - fa) + c * (fa - fb)
        if abs(den) < 1e-300:
            continue
        xs = 0.5 * (a * a * (fb - fc) + b * b * (fc - fa) + c * c * (fa - fb)) / den
        xs = min(max(xs, a), c)
        fs = phi(xs)
        # допуск 1e-12 выравнивает ветвление с Excel-моделью (последние биты f)
        if fs >= fb - 1e-12: fs_ge = True
        else: fs_ge = False
        if xs < b:
            if fs_ge: a, fa = xs, fs
            else:     c, fc = b, fb; b, fb = xs, fs
        else:
            if fs_ge: c, fc = xs, fs
            else:     a, fa = b, fb; b, fb = xs, fs
    return b

def exact_alpha(x, coord):
    g = grad(*x)
    if coord == 0:
        star = np.cos(x[1]) - 1.0
        return (x[0] - star) / g[0] if abs(g[0]) > 1e-15 else 0.0
    else:
        star = 2 * np.pi * round(x[1] / (2 * np.pi))
        return (x[1] - star) / g[1] if abs(g[1]) > 1e-15 else 0.0


def gauss_seidel(x0=X0, eps1=EPS1, eps2=EPS2, m=M, verbose=True):
    x = x0.astype(float).copy()
    rows = []
    it = 0
    prev_cycle_ok = False
    cycle_ok = False
    dx = dfx = None
    ok = None
    while True:
        g = grad(*x)
        ng = float(np.linalg.norm(g))
        if ng < eps1 or it >= m or (prev_cycle_ok and cycle_ok):
            rows.append(dict(it=it, x1=x[0], x2=x[1], fx=f(*x),
                             g1=g[0], g2=g[1], ng=ng, coord=None, alpha=None,
                             dx=dx, df=dfx,
                             cond="СТОП (||g||<eps1)" if ng < eps1 else "СТОП (eps2, 2 цикла)"))
            break
        # координата шага чередуется: x1, x2, x1, x2, ...
        coord = it % 2
        # точный шаг из условия (3) — аналитически
        alpha = exact_alpha(x, coord)
        rows.append(dict(it=it, x1=x[0], x2=x[1], fx=f(*x),
                         g1=g[0], g2=g[1], ng=ng,
                         coord=f"x{coord+1}", alpha=alpha, dx=dx, df=dfx,
                         cond="выполнены" if ok else "не выполнены" if ok is not None else "—"))
        # шаг (9): x_new = x_i - alpha*g_i
        f_prev = f(*x)
        x_new = x.copy()
        x_new[coord] = x[coord] - alpha * g[coord]
        dx = float(np.linalg.norm(x_new - x))
        dfx = abs(f(*x_new) - f_prev)
        ok = (dx < eps1) and (dfx < eps2)
        x = x_new
        # условия eps2 считаются по циклам (цикл = два шага: x1, затем x2)
        if coord == 0:
            cycle_ok = ok
        else:
            cycle_ok = cycle_ok and ok
            if prev_cycle_ok and cycle_ok:
                prev_cycle_ok = cycle_ok
                it += 1
                break
            prev_cycle_ok = cycle_ok
        it += 1
    iterations = it
    if verbose:
        table = {"Итерация": [], "x1": [], "x2": [], "f(x)": [], "g1": [],
                 "g2": [], "||g||": [], "alpha": [],
                 "||dx||": [], "|df|": []}
        for r in rows:
            table["Итерация"].append(r["it"])
            table["x1"].append(r["x1"]); table["x2"].append(r["x2"])
            table["f(x)"].append(r["fx"])
            table["g1"].append(r["g1"]); table["g2"].append(r["g2"])
            table["||g||"].append(r["ng"])
            table["alpha"].append(r["alpha"] if r["alpha"] is not None else "—")
            table["||dx||"].append(r["dx"] if r["dx"] is not None else "—")
            table["|df|"].append(r["df"] if r["df"] is not None else "—")
        
        printTable("Метод Гаусса-Зейделя", table)
        
        print("\nРезультат вычисления по методу ГАУССА-ЗЕЙДЕЛЯ")
        print(f"• Точка минимума: X* = ({x[0]:.6f}; {x[1]:.6f})")
        print(f"• Значение в точке минимума: f(X*) = {f(*x):.6f}")
        print(f"• Заняло итераций: {iterations}")
        print("=" * 58 + "\n")

        viewPlot(pt=(*x, f(*x)))

    return x, f(*x), iterations, rows


def dfp(x0=X0, eps1=EPS1, eps2=EPS2, m=M, verbose=True):
    x = x0.astype(float).copy()
    A = np.eye(2)
    rows = []
    k = 0
    prev_ok = False
    dx = dfn = None
    ok = None
    while True:
        g = grad(*x)
        ng = float(np.linalg.norm(g))
        if ng < eps1 or k >= m or (prev_ok and ok):
            rows.append(dict(it=k, x1=x[0], x2=x[1], fx=f(*x),
                             g1=g[0], g2=g[1], ng=ng, A=A, d=None, alpha=None,
                             dx=dx, df=dfn,
                             cond="СТОП (||g||<eps1)" if ng < eps1 else "СТОП (eps2, 2 подряд)"))
            break
        # обновление A (шаги 6-9): при k = n, 2n, ... сброс A = E
        if k > 0:
            dg = g - g_prev
            dxv = x - x_prev
            dxx = float(dxv @ dg)
            Agd = A @ dg
            gdg = float(dg @ Agd)
            Ac = np.outer(dxv, dxv) / dxx - np.outer(Agd, Agd) / gdg
            A = np.eye(2) if (k % 2) == 0 else A + Ac
        # направление поиска (шаг 10) и точный шаг (шаг 11)
        S = -A @ g
        alpha = quad_line_search(phi_of(x, -S))
        rows.append(dict(it=k, x1=x[0], x2=x[1], fx=f(*x),
                         g1=g[0], g2=g[1], ng=ng, A=A, d=S, alpha=alpha,
                         dx=dx, df=dfn,
                         cond="выполнены" if ok else "не выполнены" if ok is not None else "—"))
        # шаг 12: x_{k+1} = x_k + alpha*S
        x_prev, f_prev, g_prev = x.copy(), f(*x), g
        x = x + alpha * S
        dx = float(np.linalg.norm(x - x_prev))
        dfn = abs(f(*x) - f_prev)
        ok = (dx < eps2) and (dfn < eps2)
        stop_now = prev_ok and ok
        prev_ok = ok
        k += 1
        if stop_now:
            break
    iterations = k
    if verbose:
        table = {"Итерация": [], "x1": [], "x2": [], "f(x)": [], "g1": [],
                 "g2": [], "||g||": [], "A (2x2)": [], "d = -A*g": [],
                 "alpha": [], "||dx||": [], "|df|": []}
        for r in rows:
            table["Итерация"].append(r["it"])
            table["x1"].append(r["x1"]); table["x2"].append(r["x2"])
            table["f(x)"].append(r["fx"])
            table["g1"].append(r["g1"]); table["g2"].append(r["g2"])
            table["||g||"].append(r["ng"])
            table["A (2x2)"].append("({:.4f}; {:.4f} | {:.4f}; {:.4f})".format(
                r["A"][0,0], r["A"][0,1], r["A"][1,0], r["A"][1,1]))
            table["d = -A*g"].append(
                f"({r['d'][0]:.4f}; {r['d'][1]:.4f})" if r["d"] is not None else "—")
            table["alpha"].append(r["alpha"] if r["alpha"] is not None else "—")
            table["||dx||"].append(r["dx"] if r["dx"] is not None else "—")
            table["|df|"].append(r["df"] if r["df"] is not None else "—")
        
        printTable("Метод Девидона-Флетчера-Пауэлла (ДФП)", table)
        
        print("\nРезультат вычисления по методу ДФП")
        print(f"• Точка минимума: X* = ({x[0]:.6f}; {x[1]:.6f})")
        print(f"• Значение в точке минимума: f(X*) = {f(*x):.6f}")
        print(f"• Заняло итераций: {iterations}")
        print("=" * 58 + "\n")
        
        viewPlot(pt=(*x, f(*x)))

    return x, f(*x), iterations, rows


def bfgs(x0=X0, eps1=EPS1, eps2=EPS2, m=M, verbose=True):
    x = x0.astype(float).copy()
    A = np.eye(2)
    rows = []
    k = 0
    prev_ok = False
    dx = dfn = None
    ok = None
    while True:
        g = grad(*x)
        ng = float(np.linalg.norm(g))
        if ng < eps1 or k >= m or (prev_ok and ok):
            rows.append(dict(it=k, x1=x[0], x2=x[1], fx=f(*x),
                             g1=g[0], g2=g[1], ng=ng, A=A, d=None, alpha=None,
                             dx=dx, df=dfn,
                             cond="СТОП (||g||<eps1)" if ng < eps1 else "СТОП (eps2, 2 подряд)"))
            break
        d = -A @ g                                   # шаг 6
        alpha = quad_line_search(phi_of(x, -d))      # шаг 7: условие (11)
        rows.append(dict(it=k, x1=x[0], x2=x[1], fx=f(*x),
                         g1=g[0], g2=g[1], ng=ng, A=A, d=d, alpha=alpha,
                         dx=dx, df=dfn,
                         cond="выполнены" if ok else "не выполнены" if ok is not None else "—"))
        # шаг 8: x_{k+1} = x_k + alpha*d_k
        x_prev, f_prev, g_prev = x.copy(), f(*x), g
        x = x + alpha * d
        dx = float(np.linalg.norm(x - x_prev))
        dfn = abs(f(*x) - f_prev)
        ok = (dx < eps2) and (dfn < eps2)            # шаг 9
        stop_now = prev_ok and ok
        # шаги 10-11: обновление A по формуле (10)
        s = x - x_prev
        y = grad(*x) - g_prev
        sty = float(s @ y)
        yAy = float(y @ (A @ y))
        Asy = A @ y
        A = A + (sty + yAy) / (sty * sty) * np.outer(s, s) \
              - (np.outer(Asy, s) + np.outer(s, Asy)) / sty
        prev_ok = ok
        k += 1
        if stop_now:
            break
    iterations = k
    if verbose:
        table = {"Итерация": [], "x1": [], "x2": [], "f(x)": [], "g1": [],
                 "g2": [], "||g||": [], "A (2x2)": [], "d = -A*g": [],
                 "alpha": [], "||dx||": [], "|df|": []}
        for r in rows:
            table["Итерация"].append(r["it"])
            table["x1"].append(r["x1"]); table["x2"].append(r["x2"])
            table["f(x)"].append(r["fx"])
            table["g1"].append(r["g1"]); table["g2"].append(r["g2"])
            table["||g||"].append(r["ng"])
            table["A (2x2)"].append("({:.4f}; {:.4f} | {:.4f}; {:.4f})".format(
                r["A"][0,0], r["A"][0,1], r["A"][1,0], r["A"][1,1]))
            table["d = -A*g"].append(
                f"({r['d'][0]:.4f}; {r['d'][1]:.4f})" if r["d"] is not None else "—")
            table["alpha"].append(r["alpha"] if r["alpha"] is not None else "—")
            table["||dx||"].append(r["dx"] if r["dx"] is not None else "—")
            table["|df|"].append(r["df"] if r["df"] is not None else "—")

        printTable("Метод Бройдена-Флетчера-Гольдфарба-Шанно (BFGS)", table)

        print("\nРезультат вычисления по методу BFGS")
        print(f"• Точка минимума: X* = ({x[0]:.6f}; {x[1]:.6f})")
        print(f"• Значение в точке минимума: f(X*) = {f(*x):.6f}")
        print(f"• Заняло итераций: {iterations}")
        print("=" * 58 + "\n")

        viewPlot(pt=(*x, f(*x)))

    return x, f(*x), iterations, rows


def printTable(name: str, _table: dict):
    console = cls.Console()
    table = tbl.Table(title=name, show_lines=True, header_style='bold')
    for col in _table.keys():
        table.add_column(header=col, justify="center", overflow="fold")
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

def viewPlot(x1=(-2, 2), x2=(-2.6, 1.8), pt=None, n=150):
    X1, X2 = np.meshgrid(np.linspace(*x1, n), np.linspace(*x2, n))
    Z = f(X1, X2)
    fig = go.Figure()
    fig.add_surface(x=X1, y=X2, z=Z, colorscale="Viridis",
                    opacity=0.9, showscale=False)
    if pt:
        fig.add_scatter3d(
            x=[pt[0]], y=[pt[1]], z=[pt[2]],
            mode="markers+text",
            marker=dict(size=8, color="crimson",
                        line=dict(color="black", width=1)),
            text=[f"min ({pt[0]:.2f}; {pt[1]:.2f}; {pt[2]:.3f})"],
            textposition="top center",
            textfont=dict(color="crimson", size=12),
        )
    fig.update_layout(
        title=r"f(x1, x2) = x_1 * e^{x_1} - (1 + e^{x_1}) * cos(x_2)",
        scene=dict(
            xaxis_title="x1", yaxis_title="x2", zaxis_title="f",
            aspectmode="manual",
            aspectratio=dict(
                x=1, y=(x2[1] - x2[0]) / (x1[1] - x1[0]), z=0.5),
        ),
        margin=dict(l=0, r=0, t=40, b=0),
    )
    fig.show()
    fd, path = tempfile.mkstemp(suffix=".html")
    os.close(fd)
    fig.write_html(path, include_plotlyjs="cdn", auto_open=False)
    webbrowser.open(f"file://{os.path.abspath(path)}")


def mainloop():
    while True:
        print("\n\n======== МЕНЮ ========")
        print("1. Метод Гаусса-Зейделя")
        print("2. Метод Девидона-Флетчера-Пауэлла (ДФП)")
        print("3. Метод Бройдена-Флетчера-Гольдфарба-Шанно (BFGS)")
        print("4. Показать график функции")
        print("0. Выход")
        c = input("-> ").strip()
        if c == "1":
            gauss_seidel()
        elif c == "2":
            dfp()
        elif c == "3":
            bfgs()
        elif c == "4":
            viewPlot()
        elif c == "0":
            return
        else:
            print("Неопознанная команда!\n")


if __name__ == "__main__":
    mainloop()
