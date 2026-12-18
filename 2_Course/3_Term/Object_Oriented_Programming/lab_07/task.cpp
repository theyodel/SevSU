#include <iostream>
#include <iomanip>
#include <string>
#include <cmath>

using namespace std;

template <typename T>
T** matrixInput(int rows, int cols) {
    if (rows <= 0 || cols <= 0) {
        cout << "Ошибка: размеры матрицы должны быть положительными числами" << endl;
        return nullptr;
    }

    T** matrix = new  T*[rows];
    if (matrix == nullptr) {
        cout << "Ошибка выделения памяти для указателей строк" << endl;
        return nullptr;
    }

    for (int i = 0; i < rows; ++i) {
        matrix[i] = new T[cols];
        if (matrix[i] == nullptr) {
            cout << "Ошибка выделения памяти для строки " << i + 1 << "." << endl;
            for (int j = 0; j < i; ++j) {
                delete[] matrix[j];
            }
            delete[] matrix;
            return nullptr;
        }
    }

    cout << "Введите элементы матрицы " << rows << "x" << cols << ":" << endl;
    for (int i = 0; i < rows; ++i) {
        cout << "Строка " << i + 1 << ":" << endl;
        for (int j = 0; j < cols; ++j) {
            cout << "Элемент [" << i + 1 << "][" << j + 1 << "]: ";
            cin >> matrix[i][j];
        }
    }

    return matrix;
}

template <typename T>
void matrixOutput(T **matrix, const int rows, const int cols)
{
    cout << endl
         << "Введённая матрица размером " << rows << "x" << cols << ":" << endl;
    for (int i = 0; i < rows; i++)
    {
        for (int j = 0; j < cols; j++)
        {
            cout << setw(5) << matrix[i][j] << " ";
        }
        cout << endl;
    }
}

template <typename T>
void clearMatrix(T** matrix, const int rows, const int cols) {
    if (matrix == nullptr) return;
    for (int i = 0; i < rows; ++i) {
        delete[] matrix[i];
    }
    delete[] matrix;
}

template <typename T>
int isEqualRows(T **matrix, const int rows, const int cols) {
    int pairs = 0;

    for (int i = 0; i < rows; ++i) {
        for (int j = i + 1; j < rows; ++j) {
            bool equal = true;

            for (int k = 0; k < cols; ++k) {
                if (matrix[i][k] != matrix[j][k]) {
                    equal = false;
                    break;
                }
            }

            if (equal) {
                ++pairs;
            }
        }
    }

    return pairs;
}

int main() {
    int choice, sChoice;
    char matrixType = 0;
    void* matrixPtr = NULL;
    int rs = 0, cs = 0;

    while (true) {
        cout << "\n======= МЕНЮ =======" << endl;
        cout << "1. Ввести матрицу" << endl;
        cout << "2. Вывести текущую матрицу" << endl;
        cout << "3. Проверить на повторяющиеся строки (кол-во пар)" << endl;
        cout << "4. Удалить матрицу" << endl;
        cout << "0. Выход" << endl << "-> ";
        cin >> choice;

        switch (choice) {
        case 1: {
            // Если матрица уже есть — удаляем её перед созданием новой
            if (matrixPtr != NULL) {
                switch (matrixType) {
                case 'i': clearMatrix((int**)matrixPtr, rs, cs); break;
                case 'd': clearMatrix((double**)matrixPtr, rs, cs); break;
                case 'c': clearMatrix((char**)matrixPtr, rs, cs); break;
                case 'b': clearMatrix((bool**)matrixPtr, rs, cs); break;
                }
                matrixPtr = NULL;
                matrixType = 0;
            }

            cout << "--- Выберите тип вводимых значений ---" << endl;
            cout << "1. int" << endl;
            cout << "2. double" << endl;
            cout << "3. char" << endl;
            cout << "4. bool" << endl << "-> ";
            cin >> sChoice;

            cout << "Введите кол-во строк:    ";
            cin >> rs;
            cout << "Введите кол-во столбцов: ";
            cin >> cs;

            if (rs <= 0 || cs <= 0) {
                cout << "Ошибка: размеры должны быть положительными." << endl;
                break;
            }

            switch (sChoice) {
            case 1: {
                int** m = matrixInput<int>(rs, cs);
                if (m) { matrixPtr = m; matrixType = 'i'; }
                break;
            }
            case 2: {
                double** m = matrixInput<double>(rs, cs);
                if (m) { matrixPtr = m; matrixType = 'd'; }
                break;
            }
            case 3: {
                char** m = matrixInput<char>(rs, cs);
                if (m) { matrixPtr = m; matrixType = 'c'; }
                break;
            }
            case 4: {
                bool** m = matrixInput<bool>(rs, cs);
                if (m) { matrixPtr = m; matrixType = 'b'; }
                break;
            }
            default:
                cout << "Неверный тип." << endl;
                break;
            }
            break;
        }

        case 2: {
            if (matrixPtr == NULL) {
                cout << "Матрица ещё не создана." << endl;
                break;
            }
            switch (matrixType) {
            case 'i': matrixOutput((int**)matrixPtr, rs, cs); break;
            case 'd': matrixOutput((double**)matrixPtr, rs, cs); break;
            case 'c': matrixOutput((char**)matrixPtr, rs, cs); break;
            case 'b': matrixOutput((bool**)matrixPtr, rs, cs); break;
            }
            break;
        }

        case 3: {
            if (matrixPtr == NULL) {
                cout << "Матрица ещё не создана." << endl;
                break;
            }
            int pairs = 0;
            switch (matrixType) {
            case 'i': pairs = isEqualRows((int**)matrixPtr, rs, cs); break;
            case 'd': pairs = isEqualRows((double**)matrixPtr, rs, cs); break;
            case 'c': pairs = isEqualRows((char**)matrixPtr, rs, cs); break;
            case 'b': pairs = isEqualRows((bool**)matrixPtr, rs, cs); break;
            }
            cout << "Количество пар одинаковых строк: " << pairs << endl;
            break;
        }

        case 4: {
            if (matrixPtr == NULL) {
                cout << "Матрица уже удалена или не создана." << endl;
                break;
            }
            switch (matrixType) {
            case 'i': clearMatrix((int**)matrixPtr, rs, cs); break;
            case 'd': clearMatrix((double**)matrixPtr, rs, cs); break;
            case 'c': clearMatrix((char**)matrixPtr, rs, cs); break;
            case 'b': clearMatrix((bool**)matrixPtr, rs, cs); break;
            }
            matrixPtr = NULL;
            matrixType = 0;
            cout << "Матрица удалена." << endl;
            break;
        }

        case 0:
            // Освобождаем память перед выходом
            if (matrixPtr != NULL) {
                switch (matrixType) {
                case 'i': clearMatrix((int**)matrixPtr, rs, cs); break;
                case 'd': clearMatrix((double**)matrixPtr, rs, cs); break;
                case 'c': clearMatrix((char**)matrixPtr, rs, cs); break;
                case 'b': clearMatrix((bool**)matrixPtr, rs, cs); break;
                }
            }
            return 0;

        default:
            cout << "Неизвестная команда." << endl;
            break;
        }
    }

    return 0;
}