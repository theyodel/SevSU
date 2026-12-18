#include <iostream>
#include <iomanip>
#include <cmath>
#include <string>
#include <limits>
using namespace std;

class Triangle {
    double a, b, c;   // стороны треугольника
    double R;         // радиус описанной окружности
    string color;     // цвет треугольника

    // ввод одного положительного числа с проверкой состояния потока
    double readPositive(const string& name);

public:
    void fill();
    double area() { return this->a * this->b * this->c / (4.0 * this->R); }
    double getRadius() { return this->R; }
    string getColor() { return this->color; }
};

double Triangle::readPositive(const string& name) {
    double x;
    cout << "  " << name << " = ";
    cin >> x;
    if (!cin)                    // поток испорчен — ввод не число
        throw '1';               // исключение типа char
    if (x <= 0)                  // некорректное значение
        throw string(name + ": число должно быть положительным");
    return x;
}

void Triangle::fill() {
    cout << "Заполнение полей треугольника:\n";
    this->a = readPositive("сторона a");
    this->b = readPositive("сторона b");
    this->c = readPositive("сторона c");

    // проверка соответствия R сторонам:
    // площадь по Герону -> радиус R = a*b*c / (4*S)
    double p = (this->a + this->b + this->c) / 2.0;
    double S = sqrt(p * (p - this->a) * (p - this->b) * (p - this->c));

    // проверка неравенства треугольника
    if (this->a + this->b <= this->c || this->a + this->c <= this->b || this->b + this->c <= this->a)
        throw 1;                 // исключение типа int

    this->R = this->a * this->b * this->c / (4 * S);

    cout << "  цвет = ";
    cin >> color;
    if (!cin)
        throw '1';
}

int main() {
    setlocale(LC_ALL, "Russian");   // для корректного вывода кириллицы
    Triangle tr;
    char again;

    do {
        try {
            tr.fill();                          // защищённый блок
            double S = tr.area();

            // вывод результата: 12 позиций, точность 3 знака,
            // пробелы заменены на '~', выравнивание по правому краю
            cout << "Площадь треугольника:        S = "
                 << setw(12) << setfill('~') << right
                 << fixed << setprecision(3) << S << endl;
            cout << "Радиус описанной окружности: R = "
                 << setw(12) << setfill('~') << right
                 << fixed << setprecision(3) << tr.getRadius() << endl;
            cout << "Заданный цвет окружности:        "
                 << setw(12) << setfill('~') << right
                 << fixed << setprecision(3) << tr.getColor() << endl;
        }
        catch (char) {              // ошибка в потоке ввода
            cout << "Ошибка ввода: введено некорректное значение!\n";
            cin.clear();            // сброс флагов ошибок потока
            cin.ignore(numeric_limits<streamsize>::max(), '\n'); // очистка буфера
        }
        catch (const string& e) {   // неположительное число
            cout << "Ошибка данных: " << e << endl;
        }
        catch (int) {               // стороны не образуют треугольник
            cout << "Ошибка данных: стороны не образуют треугольник (нарушено неравенство треугольника)\n";
        }
        catch (double r) {          // радиус не соответствует сторонам
            cout << "Ошибка данных: радиус R не соответствует сторонам (ожидается R = " << r << ")\n";
        }
        catch (...) {               // любые другие исключения
            cout << "Неизвестная ошибка!\n";
        }

        cout << "\nПовторить ввод? (y/n): ";
        cin >> again;
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
    } while (again == 'y' || again == 'Y');

    return 0;
}
