import { useRef, useState } from "react";
import Navbar from "../components/Navbar";
import { API_BASE_URL, authFetch } from "../utils/authFetch";

const MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024;

const initialConfig = {
  missing_values: {
    enabled: true,
    numeric_strategy: "median",
    categorical_strategy: "unknown",
  },
  duplicates: { enabled: true, keep: "first" },
  outliers: { enabled: false, action: "keep", multiplier: 1.5 },
};

function Upload() {
  const inputRef = useRef(null);
  const [files, setFiles] = useState([]);
  const [config, setConfig] = useState(initialConfig);
  const [isProcessing, setIsProcessing] = useState(false);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [results, setResults] = useState([]);

  const updateConfig = (section, changes) => {
    setConfig((current) => ({
      ...current,
      [section]: { ...current[section], ...changes },
    }));
  };

  const selectFiles = (candidates) => {
    const selectedFiles = Array.from(candidates || []);
    const invalidFile = selectedFiles.find((file) => !file.name.toLowerCase().endsWith(".csv"));
    const oversizedFile = selectedFiles.find((file) => file.size > MAX_FILE_SIZE_BYTES);
    if (invalidFile) {
      setIsError(true);
      setMessage("The processing workspace currently accepts CSV files only.");
      return;
    }
    if (oversizedFile) {
      setIsError(true);
      setMessage(`${oversizedFile.name} exceeds the 25 MB limit.`);
      return;
    }
    setFiles(selectedFiles);
    setMessage("");
    setIsError(false);
  };

  const processFiles = async () => {
    if (!files.length) return;
    setIsProcessing(true);
    setResults([]);
    setMessage("");
    setIsError(false);

    const completed = [];
    for (const file of files) {
      try {
        const formData = new FormData();
        formData.append("file", file);
        const uploadResponse = await authFetch(`${API_BASE_URL}/upload`, {
          method: "POST",
          body: formData,
        });
        const upload = await uploadResponse.json();
        if (!uploadResponse.ok) throw new Error(upload.detail || "Upload failed.");

        const processingResponse = await authFetch(
          `${API_BASE_URL}/datasets/${upload.report_id}/preprocess`,
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(config),
          }
        );
        const processing = await processingResponse.json();
        if (!processingResponse.ok) throw new Error(processing.detail || "Preprocessing failed.");

        const analysisResponse = await authFetch(`${API_BASE_URL}/datasets/${upload.report_id}/analysis`);
        const analysis = analysisResponse.ok ? await analysisResponse.json() : null;
        completed.push({ name: file.name, id: upload.report_id, ...processing, analysis });
      } catch (error) {
        completed.push({ name: file.name, error: error.message || "Processing failed." });
      }
    }
    setResults(completed);
    const failed = completed.filter((result) => result.error).length;
    setIsError(Boolean(failed));
    setMessage(failed ? `${completed.length - failed} processed, ${failed} failed.` : `${completed.length} dataset(s) processed successfully.`);
    setIsProcessing(false);
  };

  const downloadDataset = async (result) => {
    const response = await authFetch(`${API_BASE_URL}/datasets/${result.id}/download`);
    if (!response.ok) {
      setIsError(true);
      setMessage("Could not download the processed CSV.");
      return;
    }
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = `cleaned-${result.name}`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <main className="upload-page">
      <Navbar />
      <div className="upload-wrap">
        <header className="upload-heading">
          <p className="eyebrow">data processing workspace</p>
          <h1>Clean, inspect, and export CSV data.</h1>
          <p>Original files are retained locally so every processing run can be reproduced.</p>
        </header>

        <section className="upload-card">
          <div className="drop-zone" onDragOver={(event) => event.preventDefault()} onDrop={(event) => { event.preventDefault(); selectFiles(event.dataTransfer.files); }}>
            <div className="upload-icon">↑</div>
            <h2>Drop CSV files here</h2>
            <p>or choose files from your computer</p>
            <button className="button" type="button" onClick={() => inputRef.current?.click()}>Choose CSV files</button>
            <input ref={inputRef} type="file" multiple accept=".csv,text/csv" onChange={(event) => { selectFiles(event.target.files); event.target.value = ""; }} />
            <span className="upload-formats">CSV · max 25 MB each</span>
          </div>
          {files.map((file) => <div className="selected-file" key={`${file.name}-${file.size}`}><div className="file-type">CSV</div><div className="file-details"><strong>{file.name}</strong><span>{(file.size / 1024).toFixed(1)} KB</span></div></div>)}
        </section>

        <section className="upload-card" aria-label="Preprocessing options">
          <div className="reports-table-head"><div><span>// processing options</span><h2>Choose transformations</h2></div></div>
          <div className="reports-filters">
            <label><span>Fill missing values</span><input type="checkbox" checked={config.missing_values.enabled} onChange={(event) => updateConfig("missing_values", { enabled: event.target.checked })} /></label>
            <label><span>Numeric strategy</span><select value={config.missing_values.numeric_strategy} disabled={!config.missing_values.enabled} onChange={(event) => updateConfig("missing_values", { numeric_strategy: event.target.value })}><option value="median">Median</option><option value="mean">Mean</option><option value="mode">Mode</option><option value="drop_rows">Remove affected rows</option></select></label>
            <label><span>Text strategy</span><select value={config.missing_values.categorical_strategy} disabled={!config.missing_values.enabled} onChange={(event) => updateConfig("missing_values", { categorical_strategy: event.target.value })}><option value="unknown">Use “Unknown”</option><option value="mode">Most common</option><option value="drop_rows">Remove affected rows</option></select></label>
            <label><span>Remove duplicates</span><input type="checkbox" checked={config.duplicates.enabled} onChange={(event) => updateConfig("duplicates", { enabled: event.target.checked })} /></label>
            <label><span>Outlier action</span><select value={config.outliers.action} onChange={(event) => updateConfig("outliers", { enabled: event.target.value !== "keep", action: event.target.value })}><option value="keep">Detect only</option><option value="cap">Cap values</option><option value="remove">Remove rows</option></select></label>
          </div>
          <div className="upload-footer"><p><i />Every operation is recorded in the audit log.</p><button className="button button-primary" type="button" disabled={!files.length || isProcessing} onClick={processFiles}>{isProcessing ? "Processing…" : "Process datasets →"}</button></div>
        </section>

        {message && <p className={`upload-message ${isError ? "error" : "success"}`} role="status">{message}</p>}
        {results.map((result) => result.error ? <p className="upload-message error" key={result.name}>{result.name}: {result.error}</p> : <section className="upload-card" key={result.id}>
          <div className="reports-table-head"><div><span>// processed dataset</span><h2>{result.name}</h2></div><button className="button" type="button" onClick={() => downloadDataset(result)}>Download cleaned CSV</button></div>
          <p>{result.profile.rows} rows · {result.profile.columns} columns · {result.audit_log.steps.length} transformations</p>
          <h3>Audit log</h3>
          <ul>{result.audit_log.steps.map((step) => <li key={step.operation}>{step.operation.replaceAll("_", " ")}: {step.rows_before} → {step.rows_after} rows</li>)}</ul>
          <h3>Preview</h3>
          <div className="dataset-preview"><div className="dataset-preview-row dataset-preview-labels">{result.preview.columns.map((column) => <span key={column} title={column}>{column}</span>)}</div>{result.preview.rows.map((row, index) => <div className="dataset-preview-row" key={index}>{result.preview.columns.map((column) => { const value = String(row[column] ?? ""); return <span key={column} title={value}>{value}</span>; })}</div>)}</div>
          {result.analysis?.insights?.length > 0 && <><h3>Insights</h3><ul>{result.analysis.insights.map((insight) => <li key={insight}>{insight}</li>)}</ul></>}
        </section>)}
      </div>
    </main>
  );
}

export default Upload;
