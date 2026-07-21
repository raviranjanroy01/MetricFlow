import { useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import Navbar from "../components/Navbar";
import { API_BASE_URL, authFetch } from "../utils/authFetch";

const supportedExtensions = ["csv", "txt", "log"];
const MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024;

function Upload() {
  const location = useLocation();
  const [files, setFiles] = useState([]);
  const [dragging, setDragging] = useState(false);
  const [message, setMessage] = useState(
    location.state?.reprocessName
      ? `To reprocess ${location.state.reprocessName}, select the original file again.`
      : ""
  );
  const [isError, setIsError] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [fileStates, setFileStates] = useState({});
  const inputRef = useRef(null);

  const fileKey = (file, index) => `${file.name}-${file.size}-${index}`;

  const selectFiles = (candidates) => {
    const selectedFiles = Array.from(candidates || []);
    if (!selectedFiles.length) return;

    const invalidFile = selectedFiles.find((candidate) => {
      const extension = candidate.name.split(".").pop()?.toLowerCase();
      return !supportedExtensions.includes(extension);
    });
    const oversizedFile = selectedFiles.find(
      (candidate) => candidate.size > MAX_FILE_SIZE_BYTES
    );

    if (invalidFile) {
      setIsError(true);
      setMessage(`${invalidFile.name} is not a CSV, TXT, or LOG file.`);
      return;
    }

    if (oversizedFile) {
      setIsError(true);
      setMessage(`${oversizedFile.name} is larger than the 25 MB limit.`);
      return;
    }

    setFiles(selectedFiles);
    setFileStates({});
    setIsError(false);
    setMessage("");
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
    setFileStates(
      Object.fromEntries(files.map((file, index) => [
        fileKey(file, index),
        { status: "queued" },
      ]))
    );

    let successfulFiles = 0;
    let failedFiles = 0;

    for (const [index, file] of files.entries()) {
      const key = fileKey(file, index);
      setFileStates((current) => ({
        ...current,
        [key]: { status: "processing" },
      }));

      try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await authFetch(`${API_BASE_URL}/upload`, {
          method: "POST",
          body: formData,
        });
        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.detail || "Upload failed.");
        }

        successfulFiles += 1;
        setFileStates((current) => ({
          ...current,
          [key]: {
            status: "completed",
            detail: `${data.total_records} records processed`,
          },
        }));
      } catch (uploadError) {
        failedFiles += 1;
        setFileStates((current) => ({
          ...current,
          [key]: {
            status: "failed",
            detail: uploadError.message || "Upload failed.",
          },
        }));
      }
    }

    setIsProcessing(false);
    setIsError(failedFiles > 0 && successfulFiles === 0);
    setMessage(
      failedFiles
        ? `${successfulFiles} completed, ${failedFiles} failed. Review each file below.`
        : `${successfulFiles} file(s) processed successfully.`
    );
  };

  const formatFileSize = (file) => (
    file.size >= 1024 * 1024
      ? `${(file.size / (1024 * 1024)).toFixed(1)} MB`
      : `${(file.size / 1024).toFixed(1)} KB`
  );

  const removeFile = (index) => {
    setFiles((currentFiles) => currentFiles.filter((_, fileIndex) => fileIndex !== index));
    setFileStates({});
    setMessage("");
  };

  const fileStatusText = (state) => {
    if (state?.status === "queued") return "Queued";
    if (state?.status === "processing") return "Processing…";
    if (state?.status === "completed") return state.detail;
    if (state?.status === "failed") return state.detail;
    return "Ready to validate";
  };

  return (
    <main className="upload-page">
      <Navbar />

      <div className="upload-wrap">
        <header className="upload-heading">
          <p className="eyebrow">new pipeline</p>
          <h1>Upload data files.</h1>
          <p>Drop one or more CSV, TXT, or LOG files. They are processed locally and are not retained after metrics are calculated.</p>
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
            <span className="upload-formats">CSV · TXT · LOG · max 25 MB each</span>
          </div>

          {files.map((file, index) => {
            const state = fileStates[fileKey(file, index)];
            return (
              <div className={`selected-file upload-file-status ${state?.status || "ready"}`} key={fileKey(file, index)}>
                <div className="file-type">{file.name.split(".").pop()?.toUpperCase()}</div>
                <div className="file-details">
                  <strong>{file.name}</strong>
                  <span>{formatFileSize(file)} · {fileStatusText(state)}</span>
                </div>
                {state?.status === "processing" && <i className="upload-spinner" aria-label="Processing" />}
                {!isProcessing && <button type="button" onClick={() => removeFile(index)} aria-label={`Remove ${file.name}`}>×</button>}
              </div>
            );
          })}

          {message && <p className={`upload-message ${isError ? "error" : "success"}`} role="status">{message}</p>}

          <div className="upload-footer"><p><i />Metrics are stored locally; original files are not retained.</p><button className="button button-primary" type="button" disabled={!files.length || isProcessing} onClick={handleProcess}>{isProcessing ? "Processing files…" : `Process ${files.length || ""} file${files.length === 1 ? "" : "s"} →`}</button></div>
        </section>

        <section className="upload-steps" aria-label="Processing steps"><div><span>01</span><p>Upload</p></div><i /><div><span>02</span><p>Validate</p></div><i /><div><span>03</span><p>Clean & dedupe</p></div><i /><div><span>04</span><p>View metrics</p></div></section>
      </div>
    </main>
  );
}

export default Upload;
