import numpy as np
import pandas as pd
import pickle
from pathlib import Path

import src.config as cfg
from src.preprocess.transforms import (
    normalize_wind, group_weather, extract_time_features, 
    create_flags, clip_anomalies
)
from src.preprocess.preprocessor import SimpleImputer, StandardScalerNumpy, OneHotEncoderManual

# Список колонок для обучения (из этапа 1)
NUMERIC_COLS = [
    "Temperature(F)", "Humidity(%)", "Pressure(in)", "Visibility(mi)", 
    "Wind_Speed(mph)", "Start_Lat", "Start_Lng"
]

CATEGORICAL_COLS = [
    "Weather_Condition", "Wind_Direction", "Sunrise_Sunset", 
    "State", "Side"
]

BOOL_COLS = [
    "Amenity", "Crossing", "Junction", "Railway", 
    "Station", "Stop", "Traffic_Signal"
]

TARGET = "Severity"

def load_and_prepare_data(path):
    print("Загрузка сбалансированного датасета...")
    df = pd.read_csv(path)
    
    # 1. Детерминированные преобразования
    df = clip_anomalies(df)
    df = extract_time_features(df)
    df["Weather_Condition"] = group_weather(df["Weather_Condition"])
    df["Wind_Direction"] = normalize_wind(df["Wind_Direction"])
    df = create_flags(df)
    
    # Добавляем новые числовые признаки в список
    NUMERIC_COLS.extend(["hour", "day_of_week", "month", "is_weekend", "is_rush_hour", "low_visibility", "is_freezing"])
    
    # Отбираем нужные колонки
    keep_cols = NUMERIC_COLS + CATEGORICAL_COLS + BOOL_COLS + [TARGET]
    # Проверяем, что все колонки существуют в df
    existing_cols = [c for c in keep_cols if c in df.columns]
    df = df[existing_cols]
    
    # Приводим булевы к int (0/1)
    for col in BOOL_COLS:
        if col in df.columns:
            df[col] = df[col].astype(int)
        
    return df

def train_test_split_stratified(df, test_size, random_state):
    """Простая стратификация по Severity"""
    np.random.seed(random_state)
    train_idx = []
    test_idx = []
    
    for cls in df[TARGET].unique():
        # .copy() решает проблему с read-only массивом
        cls_idx = df[df[TARGET] == cls].index.values.copy()
        np.random.shuffle(cls_idx)
        split_point = int(len(cls_idx) * (1 - test_size))
        train_idx.extend(cls_idx[:split_point])
        test_idx.extend(cls_idx[split_point:])
        
    train_df = df.loc[train_idx]
    test_df = df.loc[test_idx]
    return train_df, test_df

def main():
    # Загрузка
    balanced_path = cfg.DATA_PATH.parent / "US_Accidents_balanced.csv"
    if not balanced_path.exists():
        print("Ошибка: файл US_Accidents_balanced.csv не найден. Запустите balance.py")
        return
        
    df = load_and_prepare_data(balanced_path)
    
    # Разделение на X и y
    y = df[TARGET].values
    X_df = df.drop(columns=[TARGET])
    
    # Стратифицированное разбиение
    print("Разбиение на выборки...")
    train_df, val_test_df = train_test_split_stratified(df, test_size=0.3, random_state=42)
    val_df, test_df = train_test_split_stratified(val_test_df, test_size=0.5, random_state=42) # 0.5 от 30% = 15%
    
    X_train_df = train_df.drop(columns=[TARGET])
    y_train = train_df[TARGET].values
    
    X_val_df = val_df.drop(columns=[TARGET])
    y_val = val_df[TARGET].values
    
    X_test_df = test_df.drop(columns=[TARGET])
    y_test = test_df[TARGET].values
    
    # --- ПРЕПРОЦЕССИНГ ---
    
    # 1. Импутация чисел (fit только на train)
    print("Импутация пропусков...")
    imputer = SimpleImputer(strategy="median")
    X_train_num = imputer.fit_transform(X_train_df[NUMERIC_COLS])
    X_val_num = imputer.transform(X_val_df[NUMERIC_COLS])
    X_test_num = imputer.transform(X_test_df[NUMERIC_COLS])
    
    # 2. One-Hot Encoding категорий (fit только на train)
    print("One-Hot Encoding...")
    ohe = OneHotEncoderManual()
    X_train_cat = ohe.fit_transform(X_train_df[CATEGORICAL_COLS], CATEGORICAL_COLS)
    X_val_cat = ohe.transform(X_val_df[CATEGORICAL_COLS])
    X_test_cat = ohe.transform(X_test_df[CATEGORICAL_COLS])
    
    # 3. Булевы признаки (просто переводим в numpy)
    X_train_bool = X_train_df[BOOL_COLS].values
    X_val_bool = X_val_df[BOOL_COLS].values
    X_test_bool = X_test_df[BOOL_COLS].values
    
    # 4. Сборка итоговой матрицы: [Числовые | Категории(OHE) | Булевы]
    X_train_final = np.hstack([X_train_num, X_train_cat, X_train_bool])
    X_val_final = np.hstack([X_val_num, X_val_cat, X_val_bool])
    X_test_final = np.hstack([X_test_num, X_test_cat, X_test_bool])
    
    # 5. Стандартизация ТОЛЬКО числовой части (первые len(NUMERIC_COLS) колонок)
    print("Стандартизация числовых признаков...")
    scaler = StandardScalerNumpy()
    
    num_count = len(NUMERIC_COLS)
    
    # Fit на train
    train_num_part = X_train_final[:, :num_count]
    scaler.fit(train_num_part)
    
    # Transform всех частей
    X_train_final[:, :num_count] = scaler.transform(train_num_part)
    X_val_final[:, :num_count] = scaler.transform(X_val_final[:, :num_count])
    X_test_final[:, :num_count] = scaler.transform(X_test_final[:, :num_count])
    
    # Сохранение
    output_dir = Path(cfg.ROOT_DIR) / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    np.save(output_dir / "X_train.npy", X_train_final)
    np.save(output_dir / "y_train.npy", y_train)
    np.save(output_dir / "X_val.npy", X_val_final)
    np.save(output_dir / "y_val.npy", y_val)
    np.save(output_dir / "X_test.npy", X_test_final)
    np.save(output_dir / "y_test.npy", y_test)
    
    # Сохраняем препроцессоры для инференса
    with open(output_dir / "preprocessor.pkl", "wb") as f:
        pickle.dump({
            "imputer": imputer, 
            "ohe": ohe, 
            "scaler": scaler, 
            "num_cols": NUMERIC_COLS,
            "cat_cols": CATEGORICAL_COLS,
            "bool_cols": BOOL_COLS
        }, f)
        
    print(f"\nГотово! Матрицы сохранены в {output_dir}")
    print(f"Размерности:")
    print(f"  Train: {X_train_final.shape}")
    print(f"  Val:   {X_val_final.shape}")
    print(f"  Test:  {X_test_final.shape}")
    print(f"  Признаков: {X_train_final.shape[1]}")

if __name__ == "__main__":
    main()