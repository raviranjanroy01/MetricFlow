import { Link } from "react-router-dom";

const principles = [
  ["01", "Local by default", "Your source files, processing steps, and exports stay on the computer where you run MetricFlow."],
  ["02", "Clear at every step", "Validation, cleanup, and deduplication are presented as one visible pipeline—not a black box."],
  ["03", "Useful from the start", "Upload common data files and receive a clean summary without setting up a spreadsheet workflow first."],
];

function About() {
  return (
    <main className="about-page">
      <nav className="workspace-nav">
        <Link className="brand" to="/"><span className="brand-dot" />MetricFlow</Link>
        <div className="workspace-links"><Link to="/about">About</Link><Link to="/dashboard">Dashboard</Link><Link to="/reports">Reports</Link></div>
        <Link className="button" to="/upload">Upload a file</Link>
      </nav>

      <div className="about-wrap">
        <header className="about-hero">
          <p className="eyebrow">about metricflow</p>
          <h1>Data cleanup should feel <span>private</span>, clear, and in motion.</h1>
          <p>MetricFlow is a local-first data processing workspace for turning messy CSV, TXT, and LOG files into clean, useful information—without sending the data to a cloud service.</p>
          <Link className="button button-primary" to="/upload">Start with a file →</Link>
        </header>

        <section className="about-statement">
          <span>// the idea</span>
          <p>Most data work begins with an unstructured file and a lot of manual spreadsheet effort. MetricFlow brings the repetitive parts into one simple pipeline: validate it, clean it, remove duplicates, measure the result, and export it.</p>
        </section>

        <section className="about-principles">
          <div className="section-head"><span>Principles</span><h2>Designed around your data.</h2></div>
          <div className="principle-grid">{principles.map(([number, title, description]) => <article key={number}><span>{number}</span><h3>{title}</h3><p>{description}</p></article>)}</div>
        </section>

        <section className="about-flow">
          <div><p className="eyebrow">the workflow</p><h2>One file. One local pipeline.</h2><p>Start from an upload, follow the processing path, and end with an export that is ready to use.</p></div>
          <div className="about-flow-steps"><span>Upload</span><i>→</i><span>Validate</span><i>→</i><span>Clean</span><i>→</i><span>Metrics</span><i>→</i><span>Export</span></div>
        </section>
      </div>
      <footer><div className="wrap"><span>MetricFlow — student project</span><span>Built for local data workflows</span></div></footer>
    </main>
  );
}

export default About;
