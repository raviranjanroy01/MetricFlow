import { useRef, useState } from "react";
import Navbar from "../components/Navbar";
import { apiFetch, getStoredUser, readApiError } from "../api";

const supportedExtensions = ["csv", "txt", "log"];

function Upload() {
  const [files, setFiles] = useState([]);
  const [dragging, setDragging] = useState(false);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [uploadResults, setUploadResults] = useState([]);
  const inputRef = useRef(null);

  const selectFiles = (candidates) => {
    const selectedFiles = Array.from(candidates || []);
    if (!selectedFiles.length) return;

    const invalidFile = selectedFiles.find((candidate) => {
      const extension = candidate.name.split(".").pop()?.toLowerCase();
      return !supportedExtensions.includes(extension);
    });

    if (invalidFile) {
      setIsError(true);
      setMessage(`${invalidFile.name} is not a CSV, TXT, or LOG file.`);
      return;
    }

    setFiles(selectedFiles);
    setIsError(false);
    setMessage("");
    setUploadResults([]);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);
    selectFiles(event.dataTransfer.files);
  };

  const handleProcess = async () => {
    if (!files.length) return;

    setIsProcessing(true);
    setIsError(false);
    setMessage("");
    setUploadResults([]);

    try {
      const user = getStoredUser();
      if (!user?.email) {
        throw new Error("Please log in before uploading files.");
      }

      const results = [];

      for (const file of files) {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("email", user.email);

        const response = await apiFetch("/upload", {
          method: "POST",
          body: formData,
        }, true);

        if (!response.ok) {
          throw new Error(`${file.name}: ${await readApiError(response, "Upload failed.")}`);
        }

        const data = await response.json();
        results.push(data);
      }

      setUploadResults(results);
      setMessage(`${results.length} file(s) processed successfully.`);
    } catch (error) {
      setIsError(true);
      setMessage(error.message || "Upload failed.");
    } finally {
      setIsProcessing(false);
    }
  };

  const formatFileSize = (file) => (
    file.size >= 1024 * 1024
      ? `${(file.size / (1024 * 1024)).toFixed(1)} MB`
      : `${(file.size / 1024).toFixed(1)} KB`
  );

  const removeFile = (index) => {
    setFiles((currentFiles) => currentFiles.filter((_, fileIndex) => fileIndex !== index));
    setUploadResults([]);
    setMessage("");
  };

  return (
    <main className="upload-page">
      <Navbar />

      <div className="upload-wrap">
        <header className="upload-heading">
          <p className="eyebrow">new pipeline</p>
          <h1>Upload data files.</h1>
          <p>Drop one or more CSV, TXT, or LOG files. They stay on your device throughout processing.</p>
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
            <h2>Drop your files here</h2>
            <p>or choose files from your computer</p>
            <button className="button" type="button" onClick={() => inputRef.current?.click()}>Choose files</button>
            <input
              ref={inputRef}
              type="file"
              multiple
              accept=".csv,.txt,.log,text/csv,text/plain"
              onChange={(event) => {
                selectFiles(event.target.files);
                event.target.value = "";
              }}
            />
            <span className="upload-formats">CSV · TXT · LOG</span>
          </div>

          {files.map((file, index) => (
            <div className="selected-file" key={`${file.name}-${index}`}>
              <div className="file-type">{file.name.split(".").pop()?.toUpperCase()}</div>
              <div className="file-details"><strong>{file.name}</strong><span>{formatFileSize(file)} · ready to validate</span></div>
              <button type="button" onClick={() => removeFile(index)} aria-label={`Remove ${file.name}`}>×</button>
            </div>
          ))}

          {message && <p className={`upload-message ${isError ? "error" : "success"}`} role="status">{message}</p>}

          {uploadResults.map((result) => (
            <div className="selected-file" aria-label="Upload response" key={`${result.report_id}-${result.filename}`}>
              <div className="file-type">OK</div>
              <div className="file-details"><strong>{result.filename}</strong><span>{result.total_records} records · {result.processing_status}</span></div>
            </div>
          ))}

          <div className="upload-footer"><p><i />Processed locally — your files are never uploaded to a cloud service.</p><button className="button button-primary" type="button" disabled={!files.length || isProcessing} onClick={handleProcess}>{isProcessing ? "Processing…" : `Process ${files.length || ""} file${files.length === 1 ? "" : "s"} →`}</button></div>
        </section>

        <section className="upload-steps" aria-label="Processing steps"><div><span>01</span><p>Upload</p></div><i /><div><span>02</span><p>Validate</p></div><i /><div><span>03</span><p>Clean & dedupe</p></div><i /><div><span>04</span><p>View metrics</p></div></section>
      </div>
    </main>
  );
}

export default Upload;
