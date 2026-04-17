import { useEffect, useMemo, useState } from 'react'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  AreaChart,
  Area,
  BarChart,
  Bar,
} from 'recharts'
import StatCard from './components/StatCard'
import SectionTitle from './components/SectionTitle'

const API_BASE = 'http://127.0.0.1:8000'

async function getJson(path) {
  const res = await fetch(`${API_BASE}${path}`)
  if (!res.ok) {
    throw new Error(`Request failed for ${path}`)
  }
  return res.json()
}

export default function App() {
  const [summary, setSummary] = useState(null)
  const [insights, setInsights] = useState(null)
  const [forecast, setForecast] = useState([])
  const [trends, setTrends] = useState([])
  const [preview, setPreview] = useState(null)
  const [plots, setPlots] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refreshing, setRefreshing] = useState(false)

  async function loadAll() {
    setLoading(true)
    setError('')
    try {
      const [summaryData, insightsData, forecastData, trendsData, previewData, plotsData] = await Promise.all([
        getJson('/summary'),
        getJson('/insights'),
        getJson('/forecast'),
        getJson('/trends?limit=120'),
        getJson('/dataset/preview?rows=8'),
        getJson('/plots'),
      ])
      setSummary(summaryData)
      setInsights(insightsData)
      setForecast(forecastData)
      setTrends(trendsData)
      setPreview(previewData)
      setPlots(plotsData.plots || [])
    } catch (err) {
      setError(err.message || 'Failed to load dashboard data.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  async function regenerateDataset() {
    setRefreshing(true)
    setError('')
    try {
      const res = await fetch(`${API_BASE}/simulate`, { method: 'POST' })
      if (!res.ok) throw new Error('Dataset regeneration failed')
      await loadAll()
    } catch (err) {
      setError(err.message || 'Could not regenerate synthetic dataset.')
    } finally {
      setRefreshing(false)
    }
  }

  const yearlyTrend = useMemo(() => {
    const grouped = {}
    for (const row of trends) {
      const year = row.date.slice(0, 4)
      if (!grouped[year]) grouped[year] = { year, count: 0, temperature: 0, rainfall: 0, co2: 0 }
      grouped[year].count += 1
      grouped[year].temperature += row.temperature
      grouped[year].rainfall += row.rainfall
      grouped[year].co2 += row.co2
    }
    return Object.values(grouped).map((item) => ({
      year: item.year,
      temperature: Number((item.temperature / item.count).toFixed(2)),
      rainfall: Number((item.rainfall / item.count).toFixed(2)),
      co2: Number((item.co2 / item.count).toFixed(2)),
    }))
  }, [trends])

  if (loading) {
    return <div className="center-screen">Loading Climate Trend Analyzer...</div>
  }

  return (
    <div className="app-shell">
      <header className="hero card">
        <div>
          <p className="eyebrow">Data Science Project Dashboard</p>
          <h1>Climate Trend Analyzer</h1>
          <p className="hero-text">
            Analyze historical temperature, rainfall, humidity, CO₂ and sea-level indicators with a clean student-friendly dashboard.
          </p>
        </div>
        <div className="hero-actions">
          <button onClick={loadAll}>Refresh Dashboard</button>
          <button onClick={regenerateDataset} disabled={refreshing} className="secondary-btn">
            {refreshing ? 'Regenerating...' : 'Regenerate Synthetic Dataset'}
          </button>
        </div>
      </header>

      {error ? <div className="error-banner">{error}</div> : null}

      {summary ? (
        <section>
          <SectionTitle title="Core Metrics" subtitle={`Data range: ${summary.date_start} to ${summary.date_end}`} />
          <div className="stats-grid">
            <StatCard label="Avg Temperature" value={summary.avg_temperature} suffix=" °C" />
            <StatCard label="Avg Rainfall" value={summary.avg_rainfall} suffix=" mm" />
            <StatCard label="Avg Humidity" value={summary.avg_humidity} suffix=" %" />
            <StatCard label="Avg CO₂" value={summary.avg_co2} suffix=" ppm" />
            <StatCard label="Avg Sea Level" value={summary.avg_sea_level} suffix=" mm" />
            <StatCard label="Records" value={summary.records} />
          </div>
        </section>
      ) : null}

      {insights ? (
        <section>
          <SectionTitle title="Key Climate Insights" subtitle="Automatically derived from the processed dataset" />
          <div className="insight-grid">
            <div className="card insight-card"><strong>Warming Trend / Year</strong><span>{insights.warming_trend_per_year} °C</span></div>
            <div className="card insight-card"><strong>Rainfall Trend / Year</strong><span>{insights.rainfall_trend_per_year} mm</span></div>
            <div className="card insight-card"><strong>CO₂ Trend / Year</strong><span>{insights.co2_trend_per_year} ppm</span></div>
            <div className="card insight-card"><strong>Anomaly Count</strong><span>{insights.anomaly_count}</span></div>
            <div className="card insight-card"><strong>Hottest Year</strong><span>{insights.hottest_year}</span></div>
            <div className="card insight-card"><strong>Wettest Year</strong><span>{insights.wettest_year}</span></div>
            <div className="card insight-card"><strong>Driest Year</strong><span>{insights.driest_year}</span></div>
            <div className="card insight-card"><strong>Temp-CO₂ Correlation</strong><span>{insights.correlation_temp_co2}</span></div>
          </div>
        </section>
      ) : null}

      <section className="chart-two-col">
        <div className="card chart-card">
          <SectionTitle title="Recent Temperature vs Rolling Average" />
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" hide />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="temperature" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="rolling_temperature" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card chart-card">
          <SectionTitle title="Rainfall Pattern" />
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" hide />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="rainfall" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="chart-two-col">
        <div className="card chart-card">
          <SectionTitle title="Yearly Climate Comparison" subtitle="Based on the currently loaded dashboard trend window" />
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={yearlyTrend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="temperature" />
                <Bar dataKey="co2" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card chart-card">
          <SectionTitle title="Temperature Forecast" subtitle="Simple linear future estimate from yearly averages" />
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={forecast}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="predicted_temperature" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="dataset-section">
        <div className="card table-card">
          <SectionTitle title="Dataset Preview" subtitle="Processed climate data sample" />
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  {preview?.columns?.map((column) => (
                    <th key={column}>{column}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {preview?.rows?.map((row, index) => (
                  <tr key={index}>
                    {preview.columns.map((column) => (
                      <td key={column}>{String(row[column])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section>
        <SectionTitle title="Generated Plot Assets" subtitle="These are served directly by the FastAPI backend" />
        <div className="plot-grid">
          {plots.map((plot) => (
            <div className="card plot-card" key={plot.file}>
              <h3>{plot.name}</h3>
              <img src={`${API_BASE}/plots/${plot.file}`} alt={plot.name} />
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
