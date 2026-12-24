import plotly.graph_objects as go
import numpy as np
import rich.console as cls
import rich.table as tbl
import tempfile
import webbrowser
import os
from scipy.optimize import minimize_scalar

np.random.seed(42)

showPlots = False


def f(x1, x2):
    return x1 * np.exp(x1) - (1 + np.exp(x1)) * np.cos(x2)


def gradient(x1, x2):
    dfDx1 = np.exp(x1) * (1 + x1 - np.cos(x2))
    dfDx2 = (1 + np.exp(x1)) * np.sin(x2)
    return np.array([dfDx1, dfDx2], dtype=float)


def printTable(name, tableData):
    console = cls.Console()
    table = tbl.Table(title=name, show_lines=True, header_style="bold")
    for col in tableData.keys():
        table.add_column(header=col, justify="center")
    nRows = max((len(v) for v in tableData.values()), default=0)
    for i in range(nRows):
        row = []
        for values in tableData.values():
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


def lineSearchSciPy(x1, x2, d1, d2, upperBound=10.0, xatol=1e-6):
    def phi(alpha):
        return f(x1 + alpha * d1, x2 + alpha * d2)
    f0 = phi(0.0)
    result = minimize_scalar(
        phi, method="bounded",
        bounds=(0.0, upperBound),
        options={"xatol": xatol, "maxiter": 500},
    )
    if not result.success or result.fun >= f0:
        return 0.0
    return float(result.x)


def cauchyMethod(x0, eps1=0.005, eps2=0.01, m=250):
    x1, x2 = map(float, x0)
    fCur = f(x1, x2)
    table = {
        "Итерация": [], "x1": [], "x2": [], "f(x1, x2)": [],
        "||grad||": [], "alpha": [],
        "||X^{k+1}-X^k||": [], "|f^{k+1}-f^k|": [],
    }
    stopReason = "Неизвестно"
    k = 0
    while True:
        grad = gradient(x1, x2)
        gradNorm = float(np.linalg.norm(grad))
        if gradNorm < eps1:
            stopReason = f"||grad|| < {eps1}"
            if k == 0:
                table["Итерация"].append(0)
                table["x1"].append(x1)
                table["x2"].append(x2)
                table["f(x1, x2)"].append(fCur)
                table["||grad||"].append(gradNorm)
                table["alpha"].append(0.0)
                table["||X^{k+1}-X^k||"].append(0.0)
                table["|f^{k+1}-f^k|"].append(0.0)
            break
        if k >= m:
            stopReason = f"Достигнут лимит итераций (m={m})"
            if not table["Итерация"] or table["Итерация"][-1] != k:
                table["Итерация"].append(k)
                table["x1"].append(x1)
                table["x2"].append(x2)
                table["f(x1, x2)"].append(fCur)
                table["||grad||"].append(gradNorm)
                table["alpha"].append(0.0)
                table["||X^{k+1}-X^k||"].append(0.0)
                table["|f^{k+1}-f^k|"].append(0.0)
            break
        d1, d2 = -grad[0], -grad[1]
        alpha = lineSearchSciPy(x1, x2, d1, d2)
        if alpha == 0.0:
            stopReason = "Линейный поиск не нашёл улучшения"
            break
        x1Next = x1 + alpha * d1
        x2Next = x2 + alpha * d2
        fNext = f(x1Next, x2Next)
        gradNext = gradient(x1Next, x2Next)
        gradNormNext = float(np.linalg.norm(gradNext))
        dx = float(np.hypot(x1Next - x1, x2Next - x2))
        df = abs(fNext - fCur)
        k += 1
        table["Итерация"].append(k)
        table["x1"].append(x1Next)
        table["x2"].append(x2Next)
        table["f(x1, x2)"].append(fNext)
        table["||grad||"].append(gradNormNext)
        table["alpha"].append(alpha)
        table["||X^{k+1}-X^k||"].append(dx)
        table["|f^{k+1}-f^k|"].append(df)
        x1, x2 = x1Next, x2Next
        fCur = fNext
        if dx < eps1 and df < eps2:
            stopReason = f"||X^(k+1)-X^k|| < {eps1} и |f^(k+1)-f^k| < {eps2}"
            break

    print(f"\nОстановка: {stopReason}")
    printTable("Метод Коши", table)
    print("\n\nРезультат вычисления по методу КОШИ")
    print(f"• Точка минимума: x_min = ({x1:.6f}; {x2:.6f})")
    print(f"• Значение в точке минимума: f(x_min) = {fCur:.6f}")
    print(f"• Заняло итераций: {table['Итерация'][-1]}")
    print("=" * 58 + "\n\n")
    if showPlots:
        viewPlot(pt=(x1, x2, fCur))
    return x1, x2, fCur, table


def fletcherReevesMethod(x0, eps1=0.005, eps2=0.01, m=250, restartThresh=0.2):
    x1, x2 = map(float, x0)
    fCur = f(x1, x2)
    table = {
        "Итерация": [], "x1": [], "x2": [], "f(x1, x2)": [],
        "df/dx1": [], "df/dx2": [], "||grad||": [],
        "alpha": [], "beta": [], 'S1': [], 'S2': [],
        "||X^{k+1}-X^k||": [], "|f^{k+1}-f^k|": [],
    }
    gPrev = None
    gPrevNorm = 0.0
    SPrev = None
    stopReason = "Неизвестно"
    k = 0
    while True:
        g = gradient(x1, x2)
        gNorm = float(np.linalg.norm(g))
        if gNorm < eps1:
            stopReason = f"||grad|| < {eps1}"
            if k == 0:
                table["Итерация"].append(0)
                table["x1"].append(x1)
                table["x2"].append(x2)
                table["f(x1, x2)"].append(fCur)
                table["df/dx1"].append(g[0])
                table["df/dx2"].append(g[1])
                table["||grad||"].append(gNorm)
                table["alpha"].append(0.0)
                table["beta"].append(0.0)
                table['S1'].append(-gNorm)
                table['S2'].append(-gNorm)
                table["||X^{k+1}-X^k||"].append(0.0)
                table["|f^{k+1}-f^k|"].append(0.0)
            break
        if k >= m:
            stopReason = f"Достигнут лимит итераций (m={m})"
            if not table["Итерация"] or table["Итерация"][-1] != k:
                table["Итерация"].append(k)
                table["x1"].append(x1)
                table["x2"].append(x2)
                table["f(x1, x2)"].append(fCur)
                table["df/dx1"].append(g[0])
                table["df/dx2"].append(g[1])
                table["||grad||"].append(gNorm)
                table["alpha"].append(0.0)
                table["beta"].append(0.0)
                table['S1'].append(S[0])
                table['S2'].append(S[1])
                table["||X^{k+1}-X^k||"].append(0.0)
                table["|f^{k+1}-f^k|"].append(0.0)
            break

        # Определение направления S^k с Powell restart
        if k == 0:
            S = -g.copy()
            betaUsed = 0.0
        else:
            cosAngle = abs(float(np.dot(g, gPrev))) / (gNorm ** 2 + 1e-30)
            if cosAngle >= restartThresh:
                # Powell restart: направления потеряли H-сопряжённость
                S = -g.copy()
                betaUsed = 0.0
            else:
                betaUsed = (gNorm ** 2) / (gPrevNorm ** 2 + 1e-30)
                S = -g + betaUsed * SPrev
                if float(np.dot(g, S)) >= 0.0:
                    S = -g.copy()
                    betaUsed = 0.0

        alpha = lineSearchSciPy(x1, x2, S[0], S[1])
        if alpha == 0.0:
            stopReason = "Линейный поиск не нашёл улучшения"
            break

        x1Next = x1 + alpha * S[0]
        x2Next = x2 + alpha * S[1]
        fNext = f(x1Next, x2Next)
        dx = float(np.hypot(x1Next - x1, x2Next - x2))
        df = abs(fNext - fCur)

        k += 1
        table["Итерация"].append(k)
        table["x1"].append(x1Next)
        table["x2"].append(x2Next)
        table["f(x1, x2)"].append(fNext)
        table["df/dx1"].append(g[0])
        table["df/dx2"].append(g[1])
        table["||grad||"].append(gNorm)
        table["alpha"].append(alpha)
        table["beta"].append(betaUsed)
        table['S1'].append(S[0])
        table['S2'].append(S[1])
        table["||X^{k+1}-X^k||"].append(dx)
        table["|f^{k+1}-f^k|"].append(df)

        gPrev = g.copy()
        gPrevNorm = gNorm
        SPrev = S.copy()
        x1, x2 = x1Next, x2Next
        fCur = fNext

        if dx < eps1 and df < eps2:
            stopReason = f"||X^(k+1)-X^k|| < {eps1} и |f^(k+1)-f^k| < {eps2}"
            break

    print(f"\nОстановка: {stopReason}")
    printTable("Метод Флетчера-Ривса", table)
    print("\n\nРезультат вычисления по методу ФЛЕТЧЕРА-РИВСА")
    print(f"• Точка минимума: x_min = ({x1:.6f}; {x2:.6f})")
    print(f"• Значение в точке минимума: f(x_min) = {fCur:.6f}")
    print(f"• Заняло итераций: {table['Итерация'][-1]}")
    print("=" * 58 + "\n\n")
    if showPlots:
        viewPlot(x2=(-7, -2), pt=(x1, x2, fCur))
    return (x1, x2), fCur, table


def mainloop():
    global showPlots
    while True:
        print("\n\n======== МЕНЮ ========")
        print("1. Метод Коши")
        print("2. Метод Флетчера-Ривса")
        print("3. Показать график функции")
        print(f"4. {"Выключить" if showPlots else "Включить"} отображение графиков в методах")
        print("0. Выход")
        c = int(input("-> "))
        if c == 1:
            cauchyMethod((-2, -2.6))
        elif c == 2:
            fletcherReevesMethod((-2, -2.6))
        elif c == 3:
            viewPlot()
        elif c == 4:
            showPlots = not showPlots
        elif c == 0:
            return
        else:
            print("Неопознанная команда!\n\n")


if __name__ == "__main__":
    mainloop()