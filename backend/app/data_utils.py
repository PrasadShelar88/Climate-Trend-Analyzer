from __future__ import annotations
import numpy as np
import pandas as pd
from pathlib import Path
from .config import RAW_DIR, PROCESSED_DIR

RAW_FILE = RAW_DIR / 'climate_data.csv'
PROCESSED_FILE = PROCESSED_DIR / 'climate_processed.csv'


def generate_synthetic_dataset(path: Path = RAW_FILE, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range('2000-01-01', '2025-12-01', freq='MS')
    years_since_start = np.arange(len(dates)) / 12.0
    month = dates.month.values

    warming_trend = 24 + 0.045 * years_since_start
    seasonal_temp = 4.2 * np.sin((2 * np.pi * month) / 12)
    temperature = warming_trend + seasonal_temp + rng.normal(0, 0.8, len(dates))

    rainfall_base = 110 + 20 * np.sin((2 * np.pi * (month + 2)) / 12)
    rainfall_trend = -0.15 * years_since_start
    rainfall = rainfall_base + rainfall_trend + rng.normal(0, 10, len(dates))
    rainfall = np.clip(rainfall, 20, None)

    humidity = 65 + 10 * np.sin((2 * np.pi * (month + 1)) / 12) + rng.normal(0, 4, len(dates))
    humidity = np.clip(humidity, 30, 95)

    co2 = 370 + 2.7 * years_since_start + rng.normal(0, 1.2, len(dates))
    sea_level = 0 + 3.3 * years_since_start + rng.normal(0, 2.0, len(dates))

    df = pd.DataFrame({
        'date': dates,
        'temperature_c': np.round(temperature, 2),
        'rainfall_mm': np.round(rainfall, 2),
        'humidity_pct': np.round(humidity, 2),
        'co2_ppm': np.round(co2, 2),
        'sea_level_mm': np.round(sea_level, 2),
        'region': 'Global Simulation'
    })

    # Inject a few anomalies so anomaly detection visibly works
    anomaly_indices = [40, 92, 147, 211, 260]
    df.loc[anomaly_indices[:3], 'temperature_c'] += [4.2, 3.8, 4.6]
    df.loc[anomaly_indices[3:], 'rainfall_mm'] += [55, -35]

    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df


def load_raw_data() -> pd.DataFrame:
    if not RAW_FILE.exists():
        return generate_synthetic_dataset()
    return pd.read_csv(RAW_FILE, parse_dates=['date'])


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    processed = df.copy()
    processed['date'] = pd.to_datetime(processed['date'])
    processed = processed.sort_values('date').drop_duplicates(subset=['date'])

    numeric_cols = ['temperature_c', 'rainfall_mm', 'humidity_pct', 'co2_ppm', 'sea_level_mm']
    for col in numeric_cols:
        processed[col] = pd.to_numeric(processed[col], errors='coerce')
        processed[col] = processed[col].interpolate().bfill().ffill()

    processed['year'] = processed['date'].dt.year
    processed['month'] = processed['date'].dt.month
    processed['rolling_temperature'] = processed['temperature_c'].rolling(window=12, min_periods=1).mean().round(2)

    z = (processed['temperature_c'] - processed['temperature_c'].mean()) / processed['temperature_c'].std(ddof=0)
    processed['anomaly'] = z.abs() > 2.0

    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(PROCESSED_FILE, index=False)
    return processed


def get_processed_data() -> pd.DataFrame:
    raw = load_raw_data()
    if PROCESSED_FILE.exists():
        try:
            processed = pd.read_csv(PROCESSED_FILE, parse_dates=['date'])
            if len(processed) == len(raw):
                return processed
        except Exception:
            pass
    return preprocess_data(raw)
