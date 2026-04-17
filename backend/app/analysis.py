from __future__ import annotations
import json
from pathlib import Path
from typing import List, Dict
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
from .config import PLOTS_DIR, REPORTS_DIR


def linear_trend_per_year(x_years: np.ndarray, y: np.ndarray) -> float:
    model = LinearRegression()
    model.fit(x_years.reshape(-1, 1), y)
    return float(model.coef_[0])


def build_summary(df: pd.DataFrame) -> dict:
    return {
        'records': int(len(df)),
        'date_start': df['date'].min().strftime('%Y-%m-%d'),
        'date_end': df['date'].max().strftime('%Y-%m-%d'),
        'avg_temperature': round(float(df['temperature_c'].mean()), 2),
        'avg_rainfall': round(float(df['rainfall_mm'].mean()), 2),
        'avg_humidity': round(float(df['humidity_pct'].mean()), 2),
        'avg_co2': round(float(df['co2_ppm'].mean()), 2),
        'avg_sea_level': round(float(df['sea_level_mm'].mean()), 2),
    }


def build_insights(df: pd.DataFrame) -> dict:
    years_elapsed = ((df['date'] - df['date'].min()).dt.days / 365.25).to_numpy()
    yearly = df.groupby('year').agg({
        'temperature_c': 'mean',
        'rainfall_mm': 'sum',
        'co2_ppm': 'mean'
    }).reset_index()
    return {
        'warming_trend_per_year': round(linear_trend_per_year(years_elapsed, df['temperature_c'].to_numpy()), 4),
        'rainfall_trend_per_year': round(linear_trend_per_year(years_elapsed, df['rainfall_mm'].to_numpy()), 4),
        'co2_trend_per_year': round(linear_trend_per_year(years_elapsed, df['co2_ppm'].to_numpy()), 4),
        'anomaly_count': int(df['anomaly'].sum()),
        'hottest_year': int(yearly.loc[yearly['temperature_c'].idxmax(), 'year']),
        'wettest_year': int(yearly.loc[yearly['rainfall_mm'].idxmax(), 'year']),
        'driest_year': int(yearly.loc[yearly['rainfall_mm'].idxmin(), 'year']),
        'correlation_temp_co2': round(float(df['temperature_c'].corr(df['co2_ppm'])), 4)
    }


def build_forecast(df: pd.DataFrame, years_ahead: int = 5) -> List[dict]:
    yearly = df.groupby('year', as_index=False)['temperature_c'].mean()
    X = yearly['year'].to_numpy().reshape(-1, 1)
    y = yearly['temperature_c'].to_numpy()
    model = LinearRegression()
    model.fit(X, y)

    last_year = int(yearly['year'].max())
    future_years = np.arange(last_year + 1, last_year + years_ahead + 1)
    preds = model.predict(future_years.reshape(-1, 1))
    return [
        {'year': int(year), 'predicted_temperature': round(float(pred), 2)}
        for year, pred in zip(future_years, preds)
    ]


def create_plots(df: pd.DataFrame) -> List[Dict[str, str]]:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    generated: List[Dict[str, str]] = []

    # Temperature trend
    plt.figure(figsize=(11, 5))
    plt.plot(df['date'], df['temperature_c'], label='Temperature (°C)', linewidth=1.5)
    plt.plot(df['date'], df['rolling_temperature'], label='12-Month Rolling Avg', linewidth=2)
    plt.title('Temperature Trend Over Time')
    plt.xlabel('Date')
    plt.ylabel('Temperature (°C)')
    plt.legend()
    plt.tight_layout()
    filename = 'temperature_trend.png'
    plt.savefig(PLOTS_DIR / filename, dpi=140)
    plt.close()
    generated.append({'name': 'Temperature Trend', 'file': filename})

    # Rainfall trend
    plt.figure(figsize=(11, 5))
    plt.plot(df['date'], df['rainfall_mm'], linewidth=1.5)
    plt.title('Rainfall Pattern Over Time')
    plt.xlabel('Date')
    plt.ylabel('Rainfall (mm)')
    plt.tight_layout()
    filename = 'rainfall_trend.png'
    plt.savefig(PLOTS_DIR / filename, dpi=140)
    plt.close()
    generated.append({'name': 'Rainfall Trend', 'file': filename})

    # CO2 vs Temperature
    plt.figure(figsize=(7, 5))
    plt.scatter(df['co2_ppm'], df['temperature_c'], alpha=0.7)
    plt.title('CO₂ vs Temperature')
    plt.xlabel('CO₂ (ppm)')
    plt.ylabel('Temperature (°C)')
    plt.tight_layout()
    filename = 'co2_vs_temperature.png'
    plt.savefig(PLOTS_DIR / filename, dpi=140)
    plt.close()
    generated.append({'name': 'CO₂ vs Temperature', 'file': filename})

    # Anomaly chart
    plt.figure(figsize=(11, 5))
    plt.plot(df['date'], df['temperature_c'], linewidth=1.2)
    anomaly_points = df[df['anomaly']]
    plt.scatter(anomaly_points['date'], anomaly_points['temperature_c'], s=40)
    plt.title('Temperature Anomalies')
    plt.xlabel('Date')
    plt.ylabel('Temperature (°C)')
    plt.tight_layout()
    filename = 'temperature_anomalies.png'
    plt.savefig(PLOTS_DIR / filename, dpi=140)
    plt.close()
    generated.append({'name': 'Temperature Anomalies', 'file': filename})

    # Yearly averages
    yearly = df.groupby('year', as_index=False)[['temperature_c', 'rainfall_mm', 'co2_ppm']].mean()
    plt.figure(figsize=(11, 5))
    plt.bar(yearly['year'].astype(str), yearly['temperature_c'])
    plt.xticks(rotation=90)
    plt.title('Average Temperature by Year')
    plt.xlabel('Year')
    plt.ylabel('Avg Temperature (°C)')
    plt.tight_layout()
    filename = 'yearly_temperature.png'
    plt.savefig(PLOTS_DIR / filename, dpi=140)
    plt.close()
    generated.append({'name': 'Yearly Temperature', 'file': filename})

    return generated


def save_report(summary: dict, insights: dict, forecast: list) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        'summary': summary,
        'insights': insights,
        'forecast': forecast
    }
    output_file = REPORTS_DIR / 'analysis_report.json'
    output_file.write_text(json.dumps(report, indent=2), encoding='utf-8')
    return output_file
