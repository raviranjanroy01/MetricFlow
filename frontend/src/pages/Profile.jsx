import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { API_BASE_URL, authFetch } from "../utils/authFetch";

function Profile() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [saved, setSaved] = useState("");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [retainFiles, setRetainFiles] = useState(false);

  useEffect(() => {
    const loadProfile = async () => {
      const response = await authFetch(`${API_BASE_URL}/me`);
      const user = await response.json();
      if (response.ok) {
        setName(user.display_name || "");
        setEmail(user.email);
        window.localStorage.setItem("metricflowUser", JSON.stringify(user));
      }
    };
    loadProfile().catch(() => setSaved("Could not load your profile."));
  }, []);

  const saveProfile = async (event) => {
    event.preventDefault();
    const response = await authFetch(`${API_BASE_URL}/me`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ display_name: name }),
    });
    const user = await response.json();
    if (!response.ok) {
      setSaved(user.detail || "Could not save changes.");
      return;
    }
    window.localStorage.setItem("metricflowUser", JSON.stringify(user));
    setSaved("Changes saved.");
  };

  const changePassword = async (event) => {
    event.preventDefault();
    const response = await authFetch(`${API_BASE_URL}/me/change-password`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
    });
    const data = await response.json();
    setSaved(response.ok ? data.message : data.detail || "Could not change password.");
    if (response.ok) {
      setCurrentPassword("");
      setNewPassword("");
    }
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
            <span>{email}</span>
            <div className="local-badge"><i />Local workspace</div>
          </aside>

          <div className="profile-content">
            <form className="profile-card" onSubmit={saveProfile}>
              <div className="card-heading"><div><span>// identity</span><h2>Personal details</h2></div><p>Shown only inside this device.</p></div>
              <div className="profile-fields">
                <label htmlFor="profile-name">Display name<input id="profile-name" value={name} onChange={(event) => setName(event.target.value)} /></label>
                <label htmlFor="profile-email">Email address<input id="profile-email" type="email" value={email} disabled /></label>
              </div>
              <div className="profile-actions"><span className="saved-message">{saved}</span><button className="button button-primary" type="submit">Save changes</button></div>
            </form>

            <form className="profile-card" onSubmit={changePassword}>
              <div className="card-heading"><div><span>// security</span><h2>Change password</h2></div><p>Use at least eight characters.</p></div>
              <div className="profile-fields">
                <label>Current password<input type="password" value={currentPassword} onChange={(event) => setCurrentPassword(event.target.value)} required /></label>
                <label>New password<input type="password" minLength="8" value={newPassword} onChange={(event) => setNewPassword(event.target.value)} required /></label>
              </div>
              <div className="profile-actions"><button className="button" type="submit">Update password</button></div>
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
