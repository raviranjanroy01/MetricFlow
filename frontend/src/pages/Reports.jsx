import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";

function Reports() {
  const [reports, setReports] = useState([]);

  useEffect(() => {
    const loadReports = async () => {
      try {
        const token = window.localStorage.getItem("metricflowToken");
        if (!token) {
          throw new Error("Please log in before viewing reports.");
        }
        const response = await fetch(
          "http://localhost:8000/reports",
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
        if (!response.ok) {
          throw new Error("Could not load reports.");
        }
        const data = await response.json();
        setReports(data);
      } catch (error) {
        console.error("Failed to fetch reports:", error);
      }
    };

    loadReports();
  }, []);

  return (
    <main className="workspace-page">
      <Navbar />
      <div className="workspace-wrap">
        <header className="workspace-heading"><div><p className="eyebrow">processing history</p><h1>Reports</h1><p>Review and export results from every locally processed file.</p></div><Link className="button button-primary" to="/upload">New upload →</Link></header>

        <section className="report-summary"><div><strong>4</strong><span>completed runs</span></div><div><strong className="cyan">409</strong><span>duplicates removed</span></div><div><strong className="success">92%</strong><span>average quality</span></div><p><i />All reports are stored locally on this device.</p></section>

        <section className="reports-table-card">
          <div className="reports-table-head"><div><span>// recent reports</span><h2>Processing history</h2></div><button className="button" type="button">Export summary ↓</button></div>
          <div className="report-table">
            <div className="report-row report-labels"><span>File</span><span>Records</span><span>Duplicates</span><span>Quality</span><span>Processed</span><span /></div>
            {reports.map(({ name, type, records, duplicates, quality, processed }) => (
              <div className="report-row" key={name}>
                <span className="report-file"><i>{type}</i><b>{name}</b></span>
                <span>{records}</span>
                <span>{duplicates}</span>
                <span className="success">{quality}%</span>
                <span>{processed}</span>
                <button type="button" aria-label={`Open ${name}`}>→</button>
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}

export default Reports;
