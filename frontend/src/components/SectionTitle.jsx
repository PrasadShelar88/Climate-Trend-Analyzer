export default function SectionTitle({ title, subtitle }) {
  return (
    <div className="section-title-wrap">
      <h2>{title}</h2>
      {subtitle ? <p>{subtitle}</p> : null}
    </div>
  )
}
