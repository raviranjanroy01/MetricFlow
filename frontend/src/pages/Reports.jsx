import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import { API_BASE_URL, authFetch } from "../utils/authFetch";

const REPORTS_PER_PAGE = 8;

const formatReportDetail = (key, value) => {
  if (Array.isArray(value)) return value.join(", ");
  if (value && typeof value === "object") {
    if (key === "processed_profile") {
      const missingValues = Object.values(value.missing_values || {}).reduce((total, count) => total + Number(count || 0), 0);
      return `${value.rows ?? 0} rows · ${value.columns ?? 0} columns · ${value.duplicate_rows ?? 0} duplicates · ${missingValues} missing values`;
    }
    return `${Object.keys(value).length} detail values available`;
  }
  return String(value);
};

function Reports() {
  const navigate = useNavigate();
  const [reports, setReports] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [fileType, setFileType] = useState("all");
  const [status, setStatus] = useState("all");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const [selectedReport, setSelectedReport] = useState(null);

  useEffect(() => {
    const loadReports = async () => {
      try {
        setIsLoading(true);
        setError("");

        const response = await authFetch(`${API_BASE_URL}/reports`);
        if (!response.ok) {
          throw new Error("Could not load reports.");
        }

        const data = await response.json();
        setReports(Array.isArray(data) ? data : []);
      } catch (loadError) {
        console.error("Failed to fetch reports:", loadError);
        setError(loadError.message || "Could not load reports.");
      } finally {
        setIsLoading(false);
      }
    };

    loadReports();
  }, []);

  const completedReports = reports.filter(
    (report) => report.status === "Completed"
  );
  const duplicatesRemoved = completedReports.reduce(
    (total, report) => total + (Number(report.duplicates) || 0),
    0
  );
  const averageQuality = completedReports.length
    ? Math.round(
      completedReports.reduce(
        (total, report) => total + (Number(report.quality) || 0),
        0
      ) / completedReports.length
    )
    : 0;

  const fileTypes = [...new Set(reports.map((report) => report.type))];
  const statuses = [...new Set(reports.map((report) => report.status))];
  const filteredReports = reports.filter((report) => {
    const reportDate = report.processed_at?.slice(0, 10) || "";
    const matchesSearch = report.name.toLowerCase().includes(search.toLowerCase());
    const matchesFileType = fileType === "all" || report.type === fileType;
    const matchesStatus = status === "all" || report.status === status;
    const matchesStartDate = !startDate || reportDate >= startDate;
    const matchesEndDate = !endDate || reportDate <= endDate;

    return (
      matchesSearch &&
      matchesFileType &&
      matchesStatus &&
      matchesStartDate &&
      matchesEndDate
    );
  });
  const totalPages = Math.max(
    Math.ceil(filteredReports.length / REPORTS_PER_PAGE),
    1
  );
  const activePage = Math.min(currentPage, totalPages);
  const paginatedReports = filteredReports.slice(
    (activePage - 1) * REPORTS_PER_PAGE,
    activePage * REPORTS_PER_PAGE
  );

  const exportSummary = () => {
    const escapeCsvValue = (value) => (
      `"${String(value ?? "").replaceAll('"', '""')}"`
    );
    const rows = filteredReports.map((report) => [
      report.name,
      report.type,
      report.records,
      report.duplicates,
      report.quality,
      report.status,
      report.processed,
    ]);
    const csv = [
      ["Filename", "File type", "Total records", "Duplicates removed", "Quality score", "Status", "Processed date"],
      ...rows,
    ]
      .map((row) => row.map(escapeCsvValue).join(","))
      .join("\n");
    const url = URL.createObjectURL(
      new Blob([csv], { type: "text/csv;charset=utf-8;" })
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "metricflow-report-summary.csv";
    link.click();
    URL.revokeObjectURL(url);
  };

  const deleteReport = async () => {
    if (!selectedReport) return;

    const shouldDelete = window.confirm(
      `Delete the metrics report for ${selectedReport.name}? This cannot be undone.`
    );
    if (!shouldDelete) return;

    try {
      const response = await authFetch(
        `${API_BASE_URL}/reports/${selectedReport.id}`,
        { method: "DELETE" }
      );
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete the report.");
      }

      setReports((currentReports) => currentReports.filter(
        (report) => report.id !== selectedReport.id
      ));
      setSelectedReport(null);
    } catch (deleteError) {
      setError(deleteError.message || "Could not delete the report.");
      setSelectedReport(null);
    }
  };

  const reuploadForProcessing = () => {
    if (!selectedReport) return;
    navigate("/upload", {
      state: { reprocessName: selectedReport.name },
    });
  };

  return (
    <main className="workspace-page">
      <Navbar />
      <div className="workspace-wrap">
        <header className="workspace-heading">
          <div>
            <p className="eyebrow">processing history</p>
            <h1>Reports</h1>
            <p>Review and export results from every locally processed file.</p>
          </div>
          <Link className="button button-primary" to="/upload">New upload →</Link>
        </header>

        <section className="report-summary">
          <div><strong>{completedReports.length}</strong><span>completed runs</span></div>
          <div><strong className="cyan">{duplicatesRemoved.toLocaleString()}</strong><span>duplicates removed</span></div>
          <div><strong className="success">{averageQuality}%</strong><span>average quality</span></div>
          <p><i />All reports are stored locally on this device.</p>
        </section>

        <section className="reports-table-card">
          <div className="reports-table-head">
            <div><span>// recent reports</span><h2>Processing history</h2></div>
            <button className="button" type="button" onClick={exportSummary} disabled={!filteredReports.length}>
              Export CSV ↓
            </button>
          </div>

          <div className="reports-filters">
            <label><span>Search</span><input type="search" value={search} onChange={(event) => { setSearch(event.target.value); setCurrentPage(1); }} placeholder="Search filename" /></label>
            <label><span>File type</span><select value={fileType} onChange={(event) => { setFileType(event.target.value); setCurrentPage(1); }}><option value="all">All types</option>{fileTypes.map((type) => <option key={type} value={type}>{type}</option>)}</select></label>
            <label><span>Status</span><select value={status} onChange={(event) => { setStatus(event.target.value); setCurrentPage(1); }}><option value="all">All statuses</option>{statuses.map((item) => <option key={item} value={item}>{item}</option>)}</select></label>
            <label><span>From</span><input type="date" value={startDate} onChange={(event) => { setStartDate(event.target.value); setCurrentPage(1); }} /></label>
            <label><span>To</span><input type="date" value={endDate} onChange={(event) => { setEndDate(event.target.value); setCurrentPage(1); }} /></label>
          </div>

          <div className="report-table">
            <div className="report-row report-labels"><span>File</span><span>Records</span><span>Duplicates</span><span>Quality</span><span>Processed</span><span /></div>
            {isLoading ? (
              <p className="reports-state">Loading reports…</p>
            ) : error ? (
              <p className="reports-state error">{error}</p>
            ) : paginatedReports.length ? (
              paginatedReports.map((report) => (
                <div className="report-row report-row-clickable" key={report.id} role="button" tabIndex="0" onClick={() => setSelectedReport(report)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") setSelectedReport(report); }}>
                  <span className="report-file"><i>{report.type}</i><b>{report.name}</b></span>
                  <span>{report.records}</span>
                  <span>{report.duplicates}</span>
                  <span className="success">{report.quality}%</span>
                  <span>{report.processed}</span>
                  <span className="report-open-icon" aria-hidden="true">→</span>
                </div>
              ))
            ) : (
              <p className="reports-state">
                {reports.length ? "No reports match your filters." : <>No reports yet — <Link to="/upload">upload your first file.</Link></>}
              </p>
            )}
          </div>
          {!isLoading && !error && filteredReports.length > REPORTS_PER_PAGE && (
            <nav className="reports-pagination" aria-label="Reports pages">
              <button type="button" onClick={() => setCurrentPage(activePage - 1)} disabled={activePage === 1}>Previous</button>
              <span>Page {activePage} of {totalPages}</span>
              <button type="button" onClick={() => setCurrentPage(activePage + 1)} disabled={activePage === totalPages}>Next</button>
            </nav>
          )}
        </section>
      </div>
      {selectedReport && (
        <div className="report-details-backdrop" onClick={() => setSelectedReport(null)}>
          <section className="report-details" role="dialog" aria-modal="true" aria-labelledby="report-details-title" onClick={(event) => event.stopPropagation()}>
            <button className="report-details-close" type="button" onClick={() => setSelectedReport(null)} aria-label="Close report details">×</button>
            <p className="eyebrow">report details</p>
            <h2 id="report-details-title">{selectedReport.name}</h2>
            <p className="report-details-status">{selectedReport.status}</p>
            <dl>
              <div><dt>File type</dt><dd>{selectedReport.type}</dd></div>
              <div><dt>File size</dt><dd>{Number(selectedReport.file_size || 0).toLocaleString()} bytes</dd></div>
              <div><dt>Uploaded</dt><dd>{selectedReport.uploaded}</dd></div>
              <div><dt>Processed</dt><dd>{selectedReport.processed}</dd></div>
              <div><dt>Total records</dt><dd>{selectedReport.records.toLocaleString()}</dd></div>
              <div><dt>Valid records</dt><dd>{selectedReport.valid_records.toLocaleString()}</dd></div>
              <div><dt>Duplicates removed</dt><dd>{selectedReport.duplicates.toLocaleString()}</dd></div>
              <div><dt>Quality score</dt><dd>{selectedReport.quality}%</dd></div>
              {Object.entries(selectedReport.details || {}).map(([key, value]) => (
                <div key={key}>
                  <dt>{key.replaceAll("_", " ")}</dt>
                  <dd>{formatReportDetail(key, value)}</dd>
                </div>
              ))}
            </dl>
            <div className="report-details-actions">
              <button className="button" type="button" onClick={reuploadForProcessing}>Re-upload to reprocess</button>
              <button className="button report-delete-button" type="button" onClick={deleteReport}>Delete report</button>
            </div>
          </section>
        </div>
      )}
    </main>
  );
}

export default Reports;
