import numpy as np

def softmax(z):
    exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
    return exp_z / np.sum(exp_z, axis=1, keepdims=True)

def one_hot_encode(y, num_classes):
    m = len(y)
    y_onehot = np.zeros((m, num_classes))
    
    y_indices = y.astype(int) - 1 
    
    y_onehot[np.arange(m), y_indices] = 1
    return y_onehot

def compute_cost(X, y_onehot, theta, lambda_reg=0.0):
    m = X.shape[0]
    z = X @ theta
    p = softmax(z)

    epsilon = 1e-12
    cost = -np.sum(y_onehot * np.log(p + epsilon)) / m
    
    reg_term = (lambda_reg / (2 * m)) * np.sum(theta[1:, :]**2)
    
    return cost + reg_term

def compute_gradient(X, y_onehot, theta, lambda_reg=0.0):
    m = X.shape[0]
    z = X @ theta
    p = softmax(z)
    
    grad = (X.T @ (p - y_onehot)) / m
    
    reg_grad = (lambda_reg / m) * theta
    reg_grad[0, :] = 0
    
    return grad + reg_grad

def train_model(X_train, y_train, num_classes, learning_rate=0.1, epochs=500, lambda_reg=0.0):
    m, n = X_train.shape
    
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