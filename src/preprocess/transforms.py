import pandas as pd
import numpy as np

# Словарь синонимов для ветра
WIND_SYNONYMS = {
    "NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W",
    "NORTHEAST": "NE", "NORTHWEST": "NW",
    "SOUTHEAST": "SE", "SOUTHWEST": "SW",
    "VARIABLE": "VAR", "VRB": "VAR",
    "CALM": "CALM",
}

# Правила группировки погоды (приоритет сверху вниз)
WEATHER_RULES = [
    ("storm",          ["thunder", "t-storm", "squall"]),
    ("snow",           ["snow", "sleet", "blizzard", "ice", "hail", "freezing"]),
    ("rain",           ["rain", "drizzle", "shower"]),
    ("low_visibility", ["fog", "haze", "mist", "smoke", "dust", "sand"]),
    ("cloudy",         ["cloud", "overcast"]),
    ("clear",          ["clear", "fair"]),
]

def normalize_wind(series):
    s = series.astype(str).str.strip().str.upper()
    s = s.replace(WIND_SYNONYMS)
    # Если было NaN или не распознано -> UNKNOWN
    s = s.where(~series.isna(), "UNKNOWN")
    s = s.where(s != "NAN", "UNKNOWN")
    return s

def group_weather(series):
    s = series.fillna("").astype(str).str.lower()
    result = pd.Series("unknown", index=series.index)
    assigned = pd.Series(False, index=series.index)
    
    for name, keys in WEATHER_RULES:
        # Проверяем наличие любого ключа в строке
        hit = s.apply(lambda v: any(k in v for k in keys)) & ~assigned
        result[hit] = name
        assigned |= hit
    return result

def extract_time_features(df):
    """Извлекает признаки из Start_Time"""
    dt = pd.to_datetime(df["Start_Time"], errors="coerce")
    df["hour"] = dt.dt.hour
    df["day_of_week"] = dt.dt.dayofweek
    df["month"] = dt.dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)
    df["is_rush_hour"] = ((df["hour"] >= 7) & (df["hour"] <= 9) | 
                          (df["hour"] >= 16) & (df["hour"] <= 18)).astype(int)
    return df

def create_flags(df):
    """Создает флаги хвостов распределений"""
    df["low_visibility"] = (df["Visibility(mi)"] < 5).astype(int)
    df["is_freezing"] = (df["Temperature(F)"] < 32).astype(int)
    return df

def clip_anomalies(df):
    """Обрезает аномалии и заменяет их на NaN для последующей импутации"""
    df.loc[df["Wind_Speed(mph)"] > 120, "Wind_Speed(mph)"] = np.nan
    df.loc[df["Visibility(mi)"] > 10, "Visibility(mi)"] = 10.0 # Обрезка сверху
    df["Temperature(F)"] = df["Temperature(F)"].clip(-60, 140)
    df["Humidity(%)"] = df["Humidity(%)"].clip(0, 100)
    return df