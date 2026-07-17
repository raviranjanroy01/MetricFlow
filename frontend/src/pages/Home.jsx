import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

const pipelineSteps = ["upload", "validate", "clean", "dedupe", "metrics", "export"];

const capabilities = [
  ["↑", "File upload", "Drag and drop CSV, TXT or LOG files straight in."],
  ["✓", "Validation", "Structure and integrity checks before processing."],
  ["⟳", "Cleaning", "Standardizes formats, fills gaps, strips anomalies."],
  ["⊘", "Deduplication", "Finds and removes redundant records automatically."],
  ["▤", "Classification", "Tags records by status against your rules."],
  ["Σ", "Metrics", "Success, failure, warning and unknown counts."],
  ["◫", "Dashboard", "Interactive charts and summary cards."],
  ["↓", "Export", "Download the clean dataset or a summary report."],
];

function Home() {
  const [litSteps, setLitSteps] = useState(new Set([0]));
  const [pulseProgress, setPulseProgress] = useState(0);
  const [user] = useState(() => {
    try {
      return JSON.parse(window.localStorage.getItem("metricflowUser"));
    } catch {
      return null;
    }
  });

  useEffect(() => {
    const duration = 6000;
    let animationFrame;
    const startedAt = performance.now();
    const animate = (now) => {
      const progress = ((now - startedAt) % duration) / duration;
      const visitedStepCount = Math.min(pipelineSteps.length, Math.floor(progress * pipelineSteps.length) + 1);
      setPulseProgress(progress);
      setLitSteps(new Set(Array.from({ length: visitedStepCount }, (_, index) => index)));
      animationFrame = window.requestAnimationFrame(animate);
    };
    animationFrame = window.requestAnimationFrame(animate);
    return () => window.cancelAnimationFrame(animationFrame);
  }, []);

  return (
    <div className="app-shell">
      <nav className="site-nav">
        <div className="wrap nav-content">
          <Link className="brand" to="/"><span className="brand-dot" />MetricFlow</Link>
          <div className="nav-links"><a href="#features">Features</a><Link to="/dashboard">Dashboard</Link><Link to="/reports">Reports</Link><Link to="/about">About</Link></div>
          <div className="nav-actions">
            {user ? <Link className="profile-nav-link" to="/profile" title="Open profile" aria-label="Open profile"><span>{user.email?.charAt(0).toUpperCase() || "M"}</span><b>Profile</b></Link> : <><Link className="button" to="/login">Log in</Link><Link className="button button-primary" to="/register">Get started</Link></>}
          </div>
        </div>
      </nav>

      <main className="wrap">
        <section className="hero" id="about">
          <p className="eyebrow">local-first · no cloud required</p>
          <h1>Clean, deduped, <span>flowing</span> data — before you&apos;ve opened a spreadsheet.</h1>
          <p className="hero-copy">Drop in a CSV, TXT or LOG file. MetricFlow validates, cleans, dedupes and visualizes it through one pipeline, running entirely on your machine.</p>
          <div className="hero-actions"><Link className="button button-primary" to="/upload">Upload a file <span aria-hidden="true">→</span></Link><a className="button" href="#workflow">See the pipeline</a></div>

          <div className="flow-rail" id="workflow">
            <p className="code-label">// live pipeline</p>
            <div className="flow-track">
              <span className="flow-line" />
              <span className="pulse" style={{ left: `${pulseProgress * 100}%` }} />
              {pipelineSteps.map((step, index) => <div className={`flow-node ${litSteps.has(index) ? "active" : ""}`} key={step}><div className="step-ring">{String(index + 1).padStart(2, "0")}</div><span>{step}</span></div>)}
            </div>
          </div>
        </section>

        <section className="stat-strip" aria-label="MetricFlow statistics">
          <div className="stat-cell"><strong className="cyan">3</strong><span>file types supported</span></div>
          <div className="stat-cell"><strong className="violet">92%</strong><span>avg. success rate</span></div>
          <div className="stat-cell"><strong className="success">184</strong><span>duplicates caught</span></div>
          <div className="stat-cell"><strong className="cyan">0</strong><span>manual spreadsheet work</span></div>
        </section>

        <section id="features">
          <div className="section-head"><span>Capabilities</span><h2>Everything the pipeline handles</h2></div>
          <div className="feature-grid">{capabilities.map(([icon, title, description]) => <article className="feature-card" key={title}><div className="feature-icon">{icon}</div><h3>{title}</h3><p>{description}</p></article>)}</div>
        </section>

        <section className="dashboard-section">
          <div className="section-head"><span>Preview</span><h2>What lands on your dashboard</h2></div>
          <div className="dashboard-preview">
            <div className="preview-top"><div className="window-dots"><i /><i /><i /></div><span>dashboard.local</span></div>
            <div className="preview-grid">
              <div className="chart-card"><p>Records by status</p><div className="bars">{[90, 60, 35, 75, 20, 50].map((height, index) => <i key={index} style={{ height: `${height}%` }} />)}</div></div>
              <div className="mini-cards"><div><strong className="success">92%</strong><span>success</span></div><div><strong className="error">3%</strong><span>failed</span></div><div><strong className="warning">4%</strong><span>warning</span></div></div>
            </div>
          </div>
        </section>
      </main>
      <footer><div className="wrap"><span>MetricFlow — student project</span><span>github.com/raviranjanroy01/MetricFlow</span></div></footer>
    </div>
  );
}

export default Home;
