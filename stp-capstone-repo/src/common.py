"""Shared data preparation for the WQI models (mirrors the final Colab notebook)."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

SEED = 42
COLS = ['pH', 'BOD', 'COD', 'TSS', 'Temp', 'DO', 'Ammonia', 'TN', 'TP']


def build_dataset(csv_path):
    """Load the nine-parameter research data, build the WQI target, keep every 2nd row.

    my_data.csv holds the four original parameters (pH, BOD, COD, TSS) plus the five
    generated ones (Temp, DO, Ammonia, TN, TP). WQI is a weighted formula of all nine
    plus Gaussian noise (std 1.5, fixed seed).
    """
    df = pd.read_csv(csv_path)
    df[COLS] = df[COLS].apply(pd.to_numeric, errors='coerce')
    df = df.dropna(subset=COLS).reset_index(drop=True)

    s = pd.DataFrame(MinMaxScaler().fit_transform(df[COLS]), columns=COLS)
    df['WQI'] = 100 * (0.15 * (1 - s['pH']) + 0.20 * s['BOD'] + 0.20 * s['COD']
                       + 0.10 * s['TSS'] + 0.10 * s['Ammonia'] + 0.10 * s['TN']
                       + 0.05 * s['TP'] + 0.05 * (1 - s['DO']) + 0.05 * s['Temp'])
    rng = np.random.RandomState(SEED)
    df['WQI'] = df['WQI'] + rng.normal(0, 1.5, len(df))

    df_small = df.iloc[::2].copy().reset_index(drop=True)   # every 2nd record
    X = df_small[COLS].copy()
    X['BOD_COD_ratio'] = X['BOD'] / (X['COD'] + 1e-6)
    X['Total_Pollution'] = X['BOD'] + X['COD'] + X['TSS']
    X['Nutrient_Load'] = X['TN'] + X['TP'] + X['Ammonia']
    X['DO_deficit'] = 14 - X['DO']
    y = df_small['WQI'].to_numpy().reshape(-1, 1)
    y_scaled = MinMaxScaler().fit_transform(y)
    return X, y_scaled, df_small['WQI']
