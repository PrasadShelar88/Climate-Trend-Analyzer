export default function StatCard({ label, value, suffix = '' }) {
  return (
    <div className="card stat-card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}{suffix}</div>
    </div>
  )
}
