import numpy as np

def softmax(z):
    """Вычисляет softmax для матрицы оценок z.
    Защита от переполнения: вычитаем максимум по строке."""
    exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
    return exp_z / np.sum(exp_z, axis=1, keepdims=True)

def one_hot_encode(y, num_classes):
    """Преобразует вектор меток y в One-Hot матрицу."""
    m = len(y)
    y_onehot = np.zeros((m, num_classes))
    
    # ВАЖНО: Вычитаем 1, так как классы 1-4, а индексы 0-3
    y_indices = y.astype(int) - 1 
    
    y_onehot[np.arange(m), y_indices] = 1
    return y_onehot

def compute_cost(X, y_onehot, theta, lambda_reg=0.0):
    """Вычисляет Cross-Entropy Loss с L2-регуляризацией."""
    m = X.shape[0]
    z = X @ theta
    p = softmax(z)
    
    # Формула кросс-энтропии: -1/m * sum(Y * log(P))
    # Добавляем epsilon, чтобы избежать log(0)
    epsilon = 1e-12
    cost = -np.sum(y_onehot * np.log(p + epsilon)) / m
    
    # L2 регуляризация (не штрафуем bias/нулевой столбец)
    reg_term = (lambda_reg / (2 * m)) * np.sum(theta[1:, :]**2)
    
    return cost + reg_term

def compute_gradient(X, y_onehot, theta, lambda_reg=0.0):
    """Вычисляет градиент функции потерь."""
    m = X.shape[0]
    z = X @ theta
    p = softmax(z)
    
    # Градиент: 1/m * X^T * (P - Y)
    grad = (X.T @ (p - y_onehot)) / m
    
    # Добавляем градиент от регуляризации
    reg_grad = (lambda_reg / m) * theta
    reg_grad[0, :] = 0  # Не регуляризуем bias
    
    return grad + reg_grad

def train_model(X_train, y_train, num_classes, learning_rate=0.1, epochs=500, lambda_reg=0.0):
    """Обучает модель методом градиентного спуска."""
    m, n = X_train.shape
    
    # Инициализация весов маленькими случайными числами
    theta = np.random.randn(n, num_classes) * 0.01
    
    y_onehot = one_hot_encode(y_train, num_classes)
    
    costs = []
    for i in range(epochs):
        cost = compute_cost(X_train, y_onehot, theta, lambda_reg)
        grad = compute_gradient(X_train, y_onehot, theta, lambda_reg)
        
        theta -= learning_rate * grad
        
        if i % 50 == 0:
            costs.append(cost)
            print(f"Epoch {i}: Cost = {cost:.4f}")
            
    return theta, costs