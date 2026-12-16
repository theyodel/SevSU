import plotly.graph_objects as go
import numpy as np
import rich.console as cls
import rich.table as tbl
import tempfile
import webbrowser
import os
import math

np.random.seed(42)

def f(x1, x2):
    return x1 * np.exp(x1) - (1 + np.exp(x1)) * np.cos(x2)

def printTable(name: str, _table: dict):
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


# Линейный поиск шага по Армихо (для метода Коши)
def line_search_strong_wolfe(f, grad_func, x1, x2, d1, d2, alpha0=1.0, c1=1e-4, c2=0.9, max_iter=50):
    """
    Линейный поиск по условиям Вольфе (сильные условия).
    Более надёжный, чем Armijo.
    """
    f0 = f(x1, x2)
    grad0 = grad_func(x1, x2)
    phi0 = f0
    derphi0 = grad0[0] * d1 + grad0[1] * d2  # производная в направлении d


    alpha = alpha0

    for _ in range(max_iter):
        x1_new = x1 + alpha * d1
        x2_new = x2 + alpha * d2
        f_new = f(x1_new, x2_new)
        phi = f_new

        # Условие Армихо (достаточное уменьшение)
        if phi > phi0 + c1 * alpha * derphi0:
            alpha *= 0.5
            continue


        grad_new = grad_func(x1_new, x2_new)
        derphi = grad_new[0] * d1 + grad_new[1] * d2

        # Сильное условие Вольфе (достаточная кривизна)
        if abs(derphi) <= -c2 * derphi0:
            return alpha


        if derphi >= 0:
            # Если производная стала положительной, уменьшаем alpha
            alpha *= 0.5
        else:
            # Иначе увеличиваем alpha (но осторожно)
            alpha *= 2.0


    return alpha

def koshi(x0: tuple, eps1: float = 0.005, eps2: float = 0.01, m: int = 250):
    x1, x2 = x0
    table = {
        'Итерация': [],
        'x1': [],
        'x2': [],
        'f(x1, x2)': [],
        '||grad||': [],
        'alpha': []
    }

    def gradient(x1, x2):
        df_dx1 = np.exp(x1) * (1 + x1 - np.cos(x2))
        df_dx2 = (1 + np.exp(x1)) * np.sin(x2)
        return (df_dx1, df_dx2)


    prev_f = f(x1, x2)
    stop_reason = "Неизвестно"


    for k in range(1, m + 1):
        grad = gradient(x1, x2)
        grad_norm = np.sqrt(grad[0]**2 + grad[1]**2)


        # Критерий 1: норма градиента
        if grad_norm < eps1:
            stop_reason = f"||grad|| < {eps1}"
            table['Итерация'].append(k)
            table['x1'].append(x1)
            table['x2'].append(x2)
            table['f(x1, x2)'].append(prev_f)
            table['||grad||'].append(grad_norm)
            table['alpha'].append(0.0)
            break


        # Направление спуска (антиградиент)
        d1, d2 = -grad[0], -grad[1]


        # Линейный поиск с условиями Вольфе
        alpha = line_search_strong_wolfe(f, gradient, x1, x2, d1, d2)


        # Делаем шаг
        x1_next = x1 + alpha * d1
        x2_next = x2 + alpha * d2
        f_next = f(x1_next, x2_next)

        # Критерий 2: изменение функции
        if abs(f_next - prev_f) < eps2:
            stop_reason = f"|f_k - f_{k-1}| < {eps2}"
            table['Итерация'].append(k)
            table['x1'].append(x1_next)
            table['x2'].append(x2_next)
            table['f(x1, x2)'].append(f_next)
            grad_next = gradient(x1_next, x2_next)
            grad_norm_next = np.sqrt(grad_next[0]**2 + grad_next[1]**2)
            table['||grad||'].append(grad_norm_next)
            table['alpha'].append(alpha)
            x1, x2 = x1_next, x2_next
            prev_f = f_next
            break

        # Обновляем переменные
        x1, x2 = x1_next, x2_next
        prev_f = f_next


        # Логируем итерацию
        table['Итерация'].append(k)
        table['x1'].append(x1)
        table['x2'].append(x2)
        table['f(x1, x2)'].append(prev_f)
        table['||grad||'].append(grad_norm)
        table['alpha'].append(alpha)

    else:
        stop_reason = "Достигнут лимит итераций"

    print(f"\nОстановка: {stop_reason}")
    printTable("Метод Коши: таблица итераций", table)

    print(f"\n\nРезультат вычисления по методу КОШИ")
    print(f"• Точка минимума: x_min = ({x1:.6f}; {x2:.6f})")
    print(f"• Значение в точке минимума: f(x_min) = {f(x1, x2):.6f}")
    print(f"• Заняло итераций: {table['Итерация'][-1]}")
    print("="*58 + "\n\n")

    viewPlot(pt=(x1, x2, prev_f))

    return x1, x2, prev_f, table


def fletcher_reeves(x0: tuple, eps1: float = 0.005, eps2: float = 0.01, m: int = 250):
    """
    Метод Флетчера-Ривса (сопряжённых градиентов)
    """
    x1, x2 = x0
    table = {
        'Итерация': [],
        'x1': [],
        'x2': [],
        'f(x1, x2)': [],
        '||grad||': [],
        'alpha': [],
        'beta': []
    }

    def gradient(x1, x2):
        df_dx1 = np.exp(x1) * (1 + x1 - np.cos(x2))
        df_dx2 = (1 + np.exp(x1)) * np.sin(x2)
        return np.array([df_dx1, df_dx2])

    prev_f = f(x1, x2)
    stop_reason = "Неизвестно"

    # Начальное направление — антиградиент
    grad = gradient(x1, x2)
    grad_norm = np.linalg.norm(grad)
    direction = -grad  # S⁰ = -∇f(X⁰)


    for k in range(1, m + 1):
        # Критерий 1: норма градиента
        if grad_norm < eps1:
            stop_reason = f"||grad|| < {eps1}"
            table['Итерация'].append(k)
            table['x1'].append(x1)
            table['x2'].append(x2)
            table['f(x1, x2)'].append(prev_f)
            table['||grad||'].append(grad_norm)
            table['alpha'].append(0.0)
            table['beta'].append(0.0)
            break

        # Линейный поиск оптимального шага alpha
        alpha = line_search_strong_wolfe(f, gradient, x1, x2,
                                      direction[0], direction[1])

        # Делаем шаг
        x1_next = x1 + alpha * direction[0]
        x2_next = x2 + alpha * direction[1]
        f_next = f(x1_next, x2_next)

        # Критерий 2: изменение функции
        if abs(f_next - prev_f) < eps2:
            stop_reason = f"|f_k - f_{k-1}| < {eps2}"
            table['Итерация'].append(k)
            table['x1'].append(x1_next)
            table['x2'].append(x2_next)
            table['f(x1, x2)'].append(f_next)
            grad_next = gradient(x1_next, x2_next)
            grad_norm_next = np.linalg.norm(grad_next)
            table['||grad||'].append(grad_norm_next)
            table['alpha'].append(alpha)
            table['beta'].append(0.0)  # beta не вычисляется на остановке
            x1, x2 = x1_next, x2_next
            prev_f = f_next
            break

        # Вычисляем новый градиент
        grad_new = gradient(x1_next, x2_next)
        grad_norm_new = np.linalg.norm(grad_new)


        # Вычисляем beta по формуле Флетчера-Ривса
        beta = (grad_norm_new ** 2) / (grad_norm ** 2)

        # Новое направление поиска
        direction = -grad_new + beta * direction


        # Обновляем переменные
        x1, x2 = x1_next, x2_next
        prev_f = f_next
        grad = grad_new
        grad_norm = grad_norm_new


        # Логируем итерацию
        table['Итерация'].append(k)
        table['x1'].append(x1)
        table['x2'].append(x2)
        table['f(x1, x2)'].append(prev_f)
        table['||grad||'].append(grad_norm)
        table['alpha'].append(alpha)
        table['beta'].append(beta)

    else:
        stop_reason = "Достигнут лимит итераций"


    print(f"\nОстановка: {stop_reason}")

    printTable("Метод Флетчера-Ривса", table)
    
    print(f"\n\nРезультат вычисления по методу ФЛЕТЧЕРА-РИВСА")
    print(f"• Точка минимума: x_min = ({x1:.6f}; {x2:.6f})")
    print(f"• Значение в точке минимума: f(x_min) = {f(x1, x2):.6f}")
    print(f"• Заняло итераций: {table['Итерация'][-1]}")
    print("="*58 + "\n\n")

    viewPlot(pt=(x1, x2, prev_f))

    return (x1, x2), prev_f, table


def mainloop():
    while True:
        print("\n\n======== МЕНЮ ========")
        print("1. Метод Коши")
        print("2. Метод Флетчера-Ривса")
        print("3. Показать график функции")
        print("4. Выход")
        c = int(input("-> "))
        
        if c == 1:
            koshi((-2, -2.6))

        elif c == 2:
            fletcher_reeves((-2, -2.6))

        elif c == 3:
            viewPlot()

        elif c == 4:
            return

        else:
            print("Неопознанная команда!\n\n")


if __name__ == "__main__":
    mainloop()