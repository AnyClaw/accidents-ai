import numpy as np
import pandas as pd

# Пути к файлам
path_x = "data/processed/X_train.npy"
path_y = "data/processed/y_train.npy"

# Загрузка
X = np.load(path_x)
y = np.load(path_y)

print("Размер матрицы признаков X:", X.shape)
print("Размер вектора ответов y:", y.shape)
print("\nПервые 5 строк матрицы X (первые 5 признаков):")
print(X[:5, :5])
print("\nПервые 10 элементов вектора y:")
print(y[range(8000, 9000)])

# Проверка на пропуски
print("\nЕсть ли пропуски (NaN)?", np.isnan(X).any())