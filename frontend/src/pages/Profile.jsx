import { useState } from "react";
import Navbar from "../components/Navbar";
import { getStoredUser, updateStoredUser } from "../api";

function Profile() {
  const currentUser = getStoredUser();
  const [name, setName] = useState(currentUser?.name || "MetricFlow User");
  const [email, setEmail] = useState(currentUser?.email || "you@example.com");
  const [saved, setSaved] = useState(false);
  const [retainFiles, setRetainFiles] = useState(false);

  const saveProfile = (event) => {
    event.preventDefault();
    updateStoredUser({ ...currentUser, name });
    setSaved(true);
    window.setTimeout(() => setSaved(false), 2500);
  };

  return (
    <main className="profile-page">
      <Navbar />

      <div className="profile-wrap">
        <header className="profile-heading">
          <p className="eyebrow">account settings</p>
          <h1>Your profile.</h1>
          <p>Manage your workspace identity and local data preferences.</p>
        </header>

        <div className="profile-layout">
          <aside className="profile-summary">
            <div className="profile-avatar">M</div>
            <h2>{name || "MetricFlow User"}</h2>
            <span>{email || "you@example.com"}</span>
            <div className="local-badge"><i />Local workspace</div>
          </aside>

          <div className="profile-content">
            <form className="profile-card" onSubmit={saveProfile}>
              <div className="card-heading"><div><span>// identity</span><h2>Personal details</h2></div><p>Shown only inside this device.</p></div>
              <div className="profile-fields">
                <label htmlFor="profile-name">Display name<input id="profile-name" value={name} onChange={(event) => setName(event.target.value)} /></label>
                <label htmlFor="profile-email">Email address<input id="profile-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} readOnly aria-readonly="true" /></label>
              </div>
              <div className="profile-actions"><span className="saved-message">{saved ? "Changes saved locally." : ""}</span><button className="button button-primary" type="submit">Save changes</button></div>
            </form>

            <section className="profile-card">
              <div className="card-heading"><div><span>// privacy</span><h2>Processing preferences</h2></div><p>Your files remain on this device.</p></div>
              <div className="preference-row"><div><h3>Retain uploaded files</h3><p>Keep source files after processing completes.</p></div><button className={`toggle ${retainFiles ? "enabled" : ""}`} type="button" onClick={() => setRetainFiles(!retainFiles)} aria-pressed={retainFiles}><i /></button></div>
              <div className="preference-row"><div><h3>Local-only processing</h3><p>Data never leaves your computer.</p></div><span className="setting-value"><i />Enabled</span></div>
            </section>

            <section className="profile-card profile-activity">
              <div className="card-heading"><div><span>// workspace</span><h2>Activity</h2></div></div>
              <div className="activity-grid"><div><strong>0</strong><span>files processed</span></div><div><strong>0</strong><span>records cleaned</span></div><div><strong>0 MB</strong><span>local storage used</span></div></div>
            </section>
          </div>
        </div>
      </div>
    </main>
  );
}

export default Profile;
