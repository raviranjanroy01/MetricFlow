import { Link } from "react-router-dom";

const statuses = [
  ["Success", "92%", "success"],
  ["Warning", "4%", "warning"],
  ["Failed", "3%", "error"],
  ["Unknown", "1%", "violet"],
];

function Dashboard() {
  return (
    <main className="workspace-page">
      <nav className="workspace-nav">
        <Link className="brand" to="/"><span className="brand-dot" />MetricFlow</Link>
        <div className="workspace-links"><Link to="/dashboard">Dashboard</Link><Link to="/reports">Reports</Link><Link to="/upload">Upload</Link></div>
        <Link className="workspace-user" to="/profile"><span>M</span>Profile</Link>
      </nav>
      <div className="workspace-wrap">
        <header className="workspace-heading"><div><p className="eyebrow">workspace overview</p><h1>Dashboard</h1><p>Here&apos;s the latest view of your local data pipeline.</p></div><Link className="button button-primary" to="/upload">Upload a file →</Link></header>

        <section className="metric-grid">
          <div><span>Total records</span><strong>4,281</strong><small>+12% from previous run</small></div>
          <div><span>Duplicates removed</span><strong className="cyan">184</strong><small>4.3% of source data</small></div>
          <div><span>Data quality</span><strong className="success">92%</strong><small>Validation score</small></div>
          <div><span>Processing time</span><strong>2.4s</strong><small>Last local run</small></div>
        </section>

        <section className="workspace-grid">
          <article className="workspace-card records-card"><div className="card-heading"><div><span>// record volume</span><h2>Last 7 runs</h2></div><p>4,281 records</p></div><div className="volume-chart">{[38, 52, 47, 68, 58, 78, 88].map((height, index) => <div key={index}><i style={{ height: `${height}%` }} /><span>{index + 1}</span></div>)}</div></article>
          <article className="workspace-card"><div className="card-heading"><div><span>// validation</span><h2>Records by status</h2></div></div><div className="status-list">{statuses.map(([label, value, tone]) => <div key={label}><span><i className={tone} />{label}</span><strong className={tone}>{value}</strong></div>)}</div></article>
          <article className="workspace-card recent-card"><div className="card-heading"><div><span>// latest file</span><h2>Recent processing</h2></div><Link to="/reports">View all</Link></div><div className="recent-run"><div className="file-type">CSV</div><div><strong>sales-july.csv</strong><span>Processed just now · 4,281 records</span></div><b>Complete</b></div><div className="recent-run"><div className="file-type">LOG</div><div><strong>api-events.log</strong><span>Processed yesterday · 1,024 records</span></div><b>Complete</b></div></article>
        </section>
      </div>
    </main>
  );
}

export default Dashboard;
