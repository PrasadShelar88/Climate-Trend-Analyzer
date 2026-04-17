from __future__ import annotations
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from .data_utils import generate_synthetic_dataset, get_processed_data, preprocess_data, load_raw_data
from .analysis import build_summary, build_insights, build_forecast, create_plots, save_report
from .schemas import SummaryResponse, InsightResponse, PlotListResponse, DatasetPreviewResponse
from .config import PLOTS_DIR

app = FastAPI(title='Climate Trend Analyzer API', version='1.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def startup_event():
    raw = load_raw_data()
    df = preprocess_data(raw)
    summary = build_summary(df)
    insights = build_insights(df)
    forecast = build_forecast(df)
    create_plots(df)
    save_report(summary, insights, forecast)


@app.get('/')
def root():
    return {
        'message': 'Climate Trend Analyzer API is running',
        'docs': '/docs',
        'endpoints': ['/summary', '/insights', '/trends', '/forecast', '/plots', '/dataset/preview', '/simulate']
    }


@app.post('/simulate')
def simulate_dataset():
    raw = generate_synthetic_dataset()
    df = preprocess_data(raw)
    summary = build_summary(df)
    insights = build_insights(df)
    forecast = build_forecast(df)
    create_plots(df)
    save_report(summary, insights, forecast)
    return {
        'message': 'Synthetic climate dataset regenerated successfully',
        'records': len(df)
    }


@app.get('/summary', response_model=SummaryResponse)
def summary():
    return build_summary(get_processed_data())


@app.get('/insights', response_model=InsightResponse)
def insights():
    return build_insights(get_processed_data())


@app.get('/forecast')
def forecast():
    return build_forecast(get_processed_data())


@app.get('/trends')
def trends(limit: int = 120):
    df = get_processed_data().copy().tail(limit)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    return df[['date', 'temperature_c', 'rolling_temperature', 'rainfall_mm', 'co2_ppm', 'sea_level_mm', 'anomaly']].rename(columns={
        'temperature_c': 'temperature',
        'rainfall_mm': 'rainfall',
        'co2_ppm': 'co2',
        'sea_level_mm': 'sea_level'
    }).to_dict(orient='records')


@app.get('/dataset/preview', response_model=DatasetPreviewResponse)
def dataset_preview(rows: int = 8):
    df = get_processed_data().head(rows).copy()
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    return {
        'columns': list(df.columns),
        'rows': df.to_dict(orient='records')
    }


@app.get('/plots', response_model=PlotListResponse)
def plots():
    generated = create_plots(get_processed_data())
    return {'plots': generated}


@app.get('/plots/{filename}')
def plot_file(filename: str):
    file_path = PLOTS_DIR / filename
    if not file_path.exists():
        create_plots(get_processed_data())
    return FileResponse(file_path)
