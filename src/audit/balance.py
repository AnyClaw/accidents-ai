import numpy as np
import pandas as pd

import src.config as cfg

STRICT_5PCT = False

TARGET = "Severity"
RANDOM_STATE = 42


def compute_target_sizes(counts: dict, strict: bool) -> dict:
    classes = sorted(counts.keys())
    
    if strict:
        min_count = min(counts.values())
        n_max = int(min_count / 0.05)
        target = {c: min(counts[c], n_max) for c in classes}
        total = sum(target.values())
        achieved = {c: round(target[c] / total * 100, 2) for c in classes}
        print(f"⚠️  Жёсткий режим: распределение = {achieved}")
        return target
    else:
        sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        majority_class = sorted_counts[0][0]
        second_size = sorted_counts[1][1]
        
        target = {c: counts[c] for c in classes}
        target[majority_class] = min(counts[majority_class], second_size)
        
        total = sum(target.values())
        achieved = {c: round(target[c] / total * 100, 2) for c in classes}
        print(f"Компромиссный режим: мажоритарный класс {majority_class} "
              f"сокращён до {second_size}")
        print(f"Распределение: {achieved}")
        print(f"Минимальная доля: {min(achieved.values())}%")
        return target


def undersample(df: pd.DataFrame, target_col: str,
                target_sizes: dict, random_state: int) -> pd.DataFrame:
    frames = []
    rng = np.random.RandomState(random_state)
    for cls, size in sorted(target_sizes.items()):
        sub = df[df[target_col] == cls]
        n_take = min(size, len(sub))
        idx = rng.choice(sub.index, size=n_take, replace=False)
        frames.append(df.loc[idx])
    result = pd.concat(frames).sample(frac=1, random_state=random_state).reset_index(drop=True)
    return result


def print_distribution(label: str, counts: pd.Series):
    total = counts.sum()
    print(f"\n=== {label} ({total} записей) ===")
    for cls in sorted(counts.index):
        n = counts[cls]
        pct = round(n / total * 100, 2)
        print(f"  Класс {cls}: {n:>6}  ({pct:>5}%)")


def main():
    print("Загрузка очищенного датасета...")
    df = pd.read_csv(cfg.DATA_PATH, na_values=["nan", "NaN", ""], skipinitialspace=True)

    before = len(df)
    mask_broken = df["ID"].isna()
    for col in ["Amenity", "Bump", "Crossing", "Give_Way", "Junction", "No_Exit",
                "Railway", "Roundabout", "Station", "Stop", "Traffic_Calming",
                "Traffic_Signal", "Turning_Loop"]:
        if col in df.columns:
            mask_broken |= df[col].isna()
    df = df.loc[~mask_broken].reset_index(drop=True)

    dup_mask = df.drop(columns=["ID"], errors="ignore").duplicated()
    df = df.loc[~dup_mask].reset_index(drop=True)
    after_clean = len(df)
    print(f"Очистка: {before} -> {after_clean} строк "
          f"(удалено {before - after_clean})")

    counts_before = df[TARGET].value_counts().sort_index()
    print_distribution("ДО балансировки", counts_before)

    target_sizes = compute_target_sizes(dict(counts_before), STRICT_5PCT)
    print(f"\nЦелевые размеры классов: {target_sizes}")

    df_balanced = undersample(df, TARGET, target_sizes, RANDOM_STATE)

    counts_after = df_balanced[TARGET].value_counts().sort_index()
    print_distribution("ПОСЛЕ балансировки", counts_after)

    total_after = len(df_balanced)
    min_share = counts_after.min() / total_after * 100
    print(f"\nМинимальная доля класса: {min_share:.2f}%")
    if min_share >= 5.0:
        print("Условие 'минимум 5%' выполнено.")
    else:
        print(f"  Условие 'минимум 5%' НЕ выполнено ({min_share:.2f}%).")
        print("   Причина: класс 1 слишком мал относительно классов 3 и 4.")
        print("   Для достижения 5% необходимо либо удалить часть классов 3/4,")
        print("   либо использовать oversampling (SMOTE) для класса 1.")
        print("   Текущий результат — максимально возможный БЕЗ потери миноритарных данных.")

    out_path = cfg.DATA_PATH.parent / "US_Accidents_balanced.csv"
    df_balanced.to_csv(out_path, index=False)
    print(f"\nСбалансированный датасет сохранён: {out_path}")
    print(f"Размер: {len(df_balanced)} строк (было {after_clean})")


if __name__ == "__main__":
    main()