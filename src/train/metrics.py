import numpy as np
from src.train.model import *

def predict(X, theta):
    """Возвращает предсказанные классы (argmax вероятностей)."""
    z = X @ theta
    p = softmax(z)
    # Добавляем 1, чтобы вернуть классы 1-4 вместо индексов 0-3
    return np.argmax(p, axis=1) + 1

def accuracy(y_true, y_pred):
    """Доля правильных ответов."""
    return np.mean(y_true == y_pred)

def confusion_matrix(y_true, y_pred, num_classes):
    """Строит матрицу ошибок."""
    cm = np.zeros((num_classes, num_classes), dtype=int)
    # Вычитаем 1, так как классы 1-4, а индексы 0-3
    for t, p in zip(y_true.astype(int) - 1, y_pred.astype(int) - 1):
        cm[t, p] += 1
    return cm

def f1_score_macro(y_true, y_pred, num_classes):
    """Вычисляет макро-усредненный F1-score."""
    cm = confusion_matrix(y_true, y_pred, num_classes)
    f1_scores = []
    
    for i in range(num_classes):
        tp = cm[i, i]
        fp = np.sum(cm[:, i]) - tp
        fn = np.sum(cm[i, :]) - tp
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        f1_scores.append(f1)
        
    return np.mean(f1_scores), f1_scores