import numpy as np
import pandas as pd

class SimpleImputer:
    def __init__(self, strategy="median"):
        self.strategy = strategy
        self.statistics_ = {} # {col_index_or_name: value}

    def fit(self, X):
        # X может быть DataFrame или ndarray
        if isinstance(X, pd.DataFrame):
            cols = X.columns
            data = X.values
        else:
            cols = range(X.shape[1])
            data = X
            
        for i, col in enumerate(cols):
            col_data = data[:, i]
            # Удаляем NaN для расчета статистики
            valid_data = col_data[~np.isnan(col_data)]
            if len(valid_data) == 0:
                self.statistics_[i] = 0.0
            elif self.strategy == "median":
                self.statistics_[i] = np.median(valid_data)
            elif self.strategy == "mean":
                self.statistics_[i] = np.mean(valid_data)
        return self

    def transform(self, X):
        X_copy = X.copy()
        if isinstance(X_copy, pd.DataFrame):
            for i, val in self.statistics_.items():
                col_name = X_copy.columns[i]
                # Прямое присваивание вместо inplace
                X_copy[col_name] = X_copy[col_name].fillna(val)
        else:
            for i, val in self.statistics_.items():
                mask = np.isnan(X_copy[:, i])
                X_copy[mask, i] = val
        return X_copy

    def fit_transform(self, X):
        self.fit(X)
        return self.transform(X)

class StandardScalerNumpy:
    """Скалер, работающий напрямую с numpy массивами"""
    def __init__(self):
        self.mean_ = None
        self.std_ = None

    def fit(self, X):
        self.mean_ = np.mean(X, axis=0)
        self.std_ = np.std(X, axis=0)
        # Защита от деления на 0
        self.std_[self.std_ == 0] = 1.0
        return self

    def transform(self, X):
        return (X - self.mean_) / self.std_

    def fit_transform(self, X):
        self.fit(X)
        return self.transform(X)

class OneHotEncoderManual:
    def __init__(self):
        self.categories_ = {} # {col_name: [list of unique values]}
        self.feature_names_out_ = []

    def fit(self, X_df, columns):
        for col in columns:
            unique_vals = sorted(X_df[col].dropna().unique())
            self.categories_[col] = unique_vals
            for val in unique_vals:
                self.feature_names_out_.append(f"{col}_{val}")
        return self

    def transform(self, X_df):
        frames = []
        for col, vals in self.categories_.items():
            for val in vals:
                frames.append((X_df[col] == val).astype(int))
        
        result = pd.concat(frames, axis=1)
        result.columns = self.feature_names_out_
        return result

    def fit_transform(self, X_df, columns):
        self.fit(X_df, columns)
        return self.transform(X_df)