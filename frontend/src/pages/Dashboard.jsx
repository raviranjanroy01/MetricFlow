
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import { apiFetch, readApiError } from "../api";

function Dashboard() {
  const [runs, setRuns] = useState([]);
  const [recentReports, setRecentReports] = useState([]);
  const [statusCounts, setStatusCounts] = useState({
    success: 0,
    warning: 0,
    failed: 0,
    unknown: 0,
    total: 0,
  });
  const [summary, setSummary] = useState({
    total_records: 0,
    duplicates_removed: 0,
    quality_percent: 0,
    processing_time_seconds: 0,
    });

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const [summaryResponse, runsResponse, statusResponse, reportsResponse] = await Promise.all([
          apiFetch("/dashboard-summary", {}, true),
          apiFetch("/dashboard-runs", {}, true),
          apiFetch("/dashboard-status", {}, true),
          apiFetch("/reports", {}, true),
        ]);
        const failedResponse = [summaryResponse, runsResponse, statusResponse, reportsResponse]
          .find((response) => !response.ok);
        if (failedResponse) {
          throw new Error(await readApiError(failedResponse, "Could not load dashboard data."));
        }
        const [summaryData, runsData, statusData, reportsData] = await Promise.all([
          summaryResponse.json(),
          runsResponse.json(),
          statusResponse.json(),
          reportsResponse.json(),
        ]);
        setSummary(summaryData);
        setRuns(runsData);
        setStatusCounts(statusData);
        setRecentReports(reportsData.slice(0, 5));
      } catch (error) {
        console.error("Failed to fetch dashboard data:", error);
      }
    };

    loadDashboard();
  }, []);

  const maxRecords = Math.max(...runs.map((run) => run.total_records), 1);
  const toPercent = (count) => (
    statusCounts.total > 0 ? `${Math.round((count / statusCounts.total) * 100)}%` : "0%"
  );

  const statuses = [
    ["Success", toPercent(statusCounts.success), "success"],
    ["warning", toPercent(statusCounts.warning), "warning"],
    ["Failed", toPercent(statusCounts.failed), "error"],
    ["Unknown", toPercent(statusCounts.unknown), "violet"],
  ];

  return (
    <main className="workspace-page">
      <Navbar />
      <div className="workspace-wrap">
        <header className="workspace-heading"><div><p className="eyebrow">workspace overview</p><h1>Dashboard</h1><p>Here&apos;s the latest view of your local data pipeline.</p></div><Link className="button button-primary" to="/upload">Upload a file →</Link></header>

        <section className="metric-grid">
          <div><span>Total records</span><strong>{summary.total_records?.toLocaleString()}</strong><small>+12% from previous run</small></div>
          <div><span>Duplicates removed</span><strong className="cyan">{summary.duplicates_removed?.toLocaleString()}</strong><small>4.3% of source data</small></div>
          <div><span>Data quality</span><strong className="success">{summary.quality_percent}%</strong><small>Validation score</small></div>
          <div><span>Processing time</span><strong>{summary.processing_time}</strong><small>Last local run</small></div>
        </section>

        <section className="workspace-grid">
          <article className="workspace-card records-card"><div className="card-heading"><div><span>// record volume</span><h2>Last 7 runs</h2></div><p>{summary.total_records?.toLocaleString()} records</p></div><div className="volume-chart">{runs.length ? runs.map((run) => <div key={run.id}><i title={`${run.total_records.toLocaleString()} records`} style={{ height: `${Math.max((run.total_records / maxRecords) * 100, 4)}%` }} /><span>{run.label}</span></div>) : <p className="chart-empty">No completed runs yet.</p>}</div></article>
          <article className="workspace-card"><div className="card-heading"><div><span>// validation</span><h2>Records by status</h2></div></div><div className="status-list">{statuses.map(([label, value, tone]) => <div key={label}><span><i className={tone} />{label}</span><strong className={tone}>{value}</strong></div>)}</div></article>
          <article className="workspace-card recent-card">
            <div className="card-heading">
              <div>
                <span>// latest file</span>
                <h2>Recent processing</h2>
              </div>

              <Link to="/reports">View all</Link>
            </div>

            {recentReports.length ? (
              recentReports.map((report) => (
                <div
                  className="recent-run"
                  key={`${report.name}-${report.processed}`}
                >
                  <div className="file-type">{report.type}</div>

                  <div>
                    <strong>{report.name}</strong>
                    <span>
                      {report.processed} · {report.records.toLocaleString()} records
                    </span>
                  </div>

                  <b>{report.status}</b>
                </div>
              ))
            ) : (
              <p className="chart-empty">No processed files yet.</p>
            )}
          </article>
        </section>
      </div>
    </main>
  );
}

export default Dashboard;
