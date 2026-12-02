import numpy as np
import pickle
from pathlib import Path

import src.config as cfg
from src.train.model import train_model, one_hot_encode
from src.train.metrics import predict, accuracy, confusion_matrix, f1_score_macro

NUM_CLASSES = 4
LEARNING_RATE = 0.5
EPOCHS = 1000
LAMBDA_REG = 0.1

def main():
    processed_dir = Path(cfg.ROOT_DIR) / "data" / "processed"
    
    print("Загрузка данных...")
    X_train = np.load(processed_dir / "X_train.npy")
    y_train = np.load(processed_dir / "y_train.npy")
    X_val = np.load(processed_dir / "X_val.npy")
    y_val = np.load(processed_dir / "y_val.npy")
    X_test = np.load(processed_dir / "X_test.npy")
    y_test = np.load(processed_dir / "y_test.npy")
    
    # Добавляем столбец единиц для bias (theta_0)
    X_train = np.hstack([np.ones((X_train.shape[0], 1)), X_train])
    X_val = np.hstack([np.ones((X_val.shape[0], 1)), X_val])
    X_test = np.hstack([np.ones((X_test.shape[0], 1)), X_test])
    
    print(f"Размерности: Train {X_train.shape}, Val {X_val.shape}, Test {X_test.shape}")
    
    print("\nНачало обучения...")
    theta, costs = train_model(
        X_train, y_train, NUM_CLASSES, 
        learning_rate=LEARNING_RATE, 
        epochs=EPOCHS, 
        lambda_reg=LAMBDA_REG
    )
    
    # Оценка на валидации
    y_val_pred = predict(X_val, theta)
    acc_val = accuracy(y_val, y_val_pred)
    f1_val, f1_per_class = f1_score_macro(y_val, y_val_pred, NUM_CLASSES)
    
    print(f"\nРезультаты на Validation:")
    print(f"Accuracy: {acc_val:.4f}")
    print(f"Macro F1: {f1_val:.4f}")
    
    # Красивый вывод F1 по каждому классу
    print("F1 по классам:")
    for i, score in enumerate(f1_per_class):
        print(f"  Класс {i+1}: {score:.4f}")
    
    # Оценка на тесте
    y_test_pred = predict(X_test, theta)
    acc_test = accuracy(y_test, y_test_pred)
    f1_test, _ = f1_score_macro(y_test, y_test_pred, NUM_CLASSES)
    cm = confusion_matrix(y_test, y_test_pred, NUM_CLASSES)
    
    print(f"\nРезультаты на Test:")
    print(f"Accuracy: {acc_test:.4f}")
    print(f"Macro F1: {f1_test:.4f}")
    
    # Красивая таблица Confusion Matrix
    print("\nConfusion Matrix (Строки - реальные, Столбцы - предсказанные):")
    print("     | Pred 1 | Pred 2 | Pred 3 | Pred 4 |")
    print("-----|--------|--------|--------|--------|")
    for i in range(NUM_CLASSES):
        row_str = f"Real {i+1} |"
        for j in range(NUM_CLASSES):
            row_str += f"   {cm[i,j]:>4d}   |"
        print(row_str)
    
    # Сохранение модели
    model_path = processed_dir / "model.pkl"
    with open(model_path, "wb") as f:
        pickle.dump({"theta": theta, "costs": costs}, f)
        
    print(f"\nМодель сохранена в {model_path}")

if __name__ == "__main__":
    main()