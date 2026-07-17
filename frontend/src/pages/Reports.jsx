import { Link } from "react-router-dom";

const reports = [
  ["sales-july.csv", "CSV", "4,281", "184", "92%", "Just now"],
  ["api-events.log", "LOG", "1,024", "46", "89%", "Yesterday"],
  ["customer-export.txt", "TXT", "756", "18", "96%", "Jul 14, 2026"],
  ["sales-june.csv", "CSV", "3,985", "161", "91%", "Jul 09, 2026"],
];

function Reports() {
  return (
    <main className="workspace-page">
      <nav className="workspace-nav">
        <Link className="brand" to="/"><span className="brand-dot" />MetricFlow</Link>
        <div className="workspace-links"><Link to="/dashboard">Dashboard</Link><Link to="/reports">Reports</Link><Link to="/upload">Upload</Link></div>
        <Link className="workspace-user" to="/profile"><span>M</span>Profile</Link>
      </nav>
      <div className="workspace-wrap">
        <header className="workspace-heading"><div><p className="eyebrow">processing history</p><h1>Reports</h1><p>Review and export results from every locally processed file.</p></div><Link className="button button-primary" to="/upload">New upload →</Link></header>

        <section className="report-summary"><div><strong>4</strong><span>completed runs</span></div><div><strong className="cyan">409</strong><span>duplicates removed</span></div><div><strong className="success">92%</strong><span>average quality</span></div><p><i />All reports are stored locally on this device.</p></section>

        <section className="reports-table-card"><div className="reports-table-head"><div><span>// recent reports</span><h2>Processing history</h2></div><button className="button" type="button">Export summary ↓</button></div><div className="report-table"><div className="report-row report-labels"><span>File</span><span>Records</span><span>Duplicates</span><span>Quality</span><span>Processed</span><span /></div>{reports.map(([name, type, records, duplicates, quality, date]) => <div className="report-row" key={name}><span className="report-file"><i>{type}</i><b>{name}</b></span><span>{records}</span><span>{duplicates}</span><span className="success">{quality}</span><span>{date}</span><button type="button" aria-label={`Open ${name}`}>→</button></div>)}</div></section>
      </div>
    </main>
  );
}

export default Reports;
