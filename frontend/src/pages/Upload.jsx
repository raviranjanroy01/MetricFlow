import { useRef, useState } from "react";
import { Link } from "react-router-dom";

const supportedExtensions = ["csv", "txt", "log"];

function Upload() {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const inputRef = useRef(null);

  const selectFile = (candidate) => {
    if (!candidate) return;
    const extension = candidate.name.split(".").pop()?.toLowerCase();
    if (!supportedExtensions.includes(extension)) {
      setFile(null);
      setIsError(true);
      setMessage("Please choose a CSV, TXT, or LOG file.");
      return;
    }
    setFile(candidate);
    setIsError(false);
    setMessage("");
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);
    selectFile(event.dataTransfer.files[0]);
  };

  const handleProcess = () => {
    if (!file) return;
    setIsProcessing(true);
    setMessage("");
    window.setTimeout(() => {
      setIsProcessing(false);
      setIsError(false);
      setMessage("File is ready for local processing. Dashboard integration is next.");
    }, 900);
  };

  const fileSize = file
    ? file.size >= 1024 * 1024
      ? `${(file.size / (1024 * 1024)).toFixed(1)} MB`
      : `${(file.size / 1024).toFixed(1)} KB`
    : "";

  return (
    <main className="upload-page">
      <nav className="profile-nav">
        <Link className="brand" to="/"><span className="brand-dot" />MetricFlow</Link>
        <Link className="button" to="/">Back to home</Link>
      </nav>

      <div className="upload-wrap">
        <header className="upload-heading">
          <p className="eyebrow">new pipeline</p>
          <h1>Upload a data file.</h1>
          <p>Start with a CSV, TXT, or LOG file. It stays on your device throughout processing.</p>
        </header>

        <section className="upload-card">
          <div
            className={`drop-zone ${dragging ? "dragging" : ""}`}
            onDragEnter={(event) => { event.preventDefault(); setDragging(true); }}
            onDragOver={(event) => event.preventDefault()}
            onDragLeave={(event) => { if (event.currentTarget === event.target) setDragging(false); }}
            onDrop={handleDrop}
          >
            <div className="upload-icon">↑</div>
            <h2>Drop your file here</h2>
            <p>or choose a file from your computer</p>
            <button className="button" type="button" onClick={() => inputRef.current?.click()}>Choose file</button>
            <input ref={inputRef} type="file" accept=".csv,.txt,.log,text/csv,text/plain" onChange={(event) => selectFile(event.target.files[0])} />
            <span className="upload-formats">CSV · TXT · LOG</span>
          </div>

          {file && <div className="selected-file"><div className="file-type">{file.name.split(".").pop()?.toUpperCase()}</div><div className="file-details"><strong>{file.name}</strong><span>{fileSize} · ready to validate</span></div><button type="button" onClick={() => { setFile(null); setMessage(""); }} aria-label="Remove selected file">×</button></div>}

          {message && <p className={`upload-message ${isError ? "error" : "success"}`} role="status">{message}</p>}

          <div className="upload-footer"><p><i />Processed locally — your file is never uploaded to a cloud service.</p><button className="button button-primary" type="button" disabled={!file || isProcessing} onClick={handleProcess}>{isProcessing ? "Preparing…" : "Start processing →"}</button></div>
        </section>

        <section className="upload-steps" aria-label="Processing steps"><div><span>01</span><p>Upload</p></div><i /><div><span>02</span><p>Validate</p></div><i /><div><span>03</span><p>Clean & dedupe</p></div><i /><div><span>04</span><p>View metrics</p></div></section>
      </div>
    </main>
  );
}

export default Upload;
