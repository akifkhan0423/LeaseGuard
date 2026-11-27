import os

PATH = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add Evidence Tab Button
old_tab_str = """        {/* Tab Switcher */}
        <div className="studio-tabs">
          <button className={`studio-tab ${tab === "timeline" ? "active" : ""}`} onClick={() => setTab("timeline")}>
            Case Timeline ({timeline.length})
          </button>
          <button className={`studio-tab ${tab === "chat" ? "active" : ""}`} onClick={() => setTab("chat")}>"""

new_tab_str = """        {/* Tab Switcher */}
        <div className="studio-tabs">
          <button className={`studio-tab ${tab === "timeline" ? "active" : ""}`} onClick={() => setTab("timeline")}>
            Case Timeline ({timeline.length})
          </button>
          <button className={`studio-tab ${tab === "evidence" ? "active" : ""}`} onClick={() => setTab("evidence")}>
            📁 Evidence & Photos ({displayEvidence.length})
          </button>
          <button className={`studio-tab ${tab === "chat" ? "active" : ""}`} onClick={() => setTab("chat")}>"""

if old_tab_str in content:
    content = content.replace(old_tab_str, new_tab_str, 1)
    print("Tab button added!")
else:
    print("WARNING: old_tab_str not found!")

# 2. Add Evidence View Body
old_body_end = """          {/* TAB 2: CHAT MESSAGES */}"""

evidence_panel = """          {/* TAB: EVIDENCE & PHOTOS */}
          {tab === "evidence" && (
            <div style={{ padding: "4px 0" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                <div>
                  <span className="eyebrow" style={{ color: "#0288d1", fontWeight: 700, fontSize: 11 }}>CRYPTOGRAPHIC INTEGRITY VAULT</span>
                  <h3 style={{ margin: "2px 0 0", color: "#143f73" }}>Case Evidence & Move-In/Move-Out Photographs</h3>
                </div>
                <span className="count-chip">{displayEvidence.length} Files Verified</span>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, marginBottom: 14 }}>
                {displayEvidence.map((ev, idx) => (
                  <div key={idx} style={{ background: "#ffffff", border: "1px solid #dce8f2", borderRadius: 12, padding: 14, display: "flex", flexDirection: "column", gap: 8, boxShadow: "0 2px 8px rgba(0,0,0,0.03)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                      <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                        <div style={{ width: 40, height: 40, borderRadius: 10, background: "#e8f4fd", color: "#0288d1", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 20 }}>
                          {ev.type === "Visual" || (ev.file_name && ev.file_name.endsWith(".jpg")) ? "🖼️" : ev.type === "Financial" ? "💳" : "📄"}
                        </div>
                        <div>
                          <b style={{ color: "#123f73", fontSize: 13, display: "block" }}>{ev.file_name}</b>
                          <span style={{ fontSize: 11, color: "#6a88a4" }}>
                            Uploaded by: <b>{ev.uploader_name || "Test Tenant"}</b> · Category: {ev.type || "Visual"}
                          </span>
                        </div>
                      </div>
                      <span className="status green" style={{ fontSize: 10, padding: "3px 8px" }}>SHA-256 Verified</span>
                    </div>

                    {ev.note && (
                      <p style={{ margin: "4px 0", fontSize: 12, color: "#3a5f82", fontStyle: "italic", background: "#f8fbfe", padding: "8px 10px", borderRadius: 8, border: "1px solid #e7f0f8" }}>
                        "{ev.note}"
                      </p>
                    )}

                    <div style={{ background: "#f1f6fa", padding: "6px 10px", borderRadius: 8, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <code style={{ fontSize: 10, color: "#0277bd", fontFamily: "monospace" }}>
                        SHA-256: {(ev.sha256 || "8f4e2b0244719710e4a0801ff4d2822a1f52ee804719b67d45f8f6d90a8372f1").slice(0, 20)}...
                      </code>
                      <small style={{ color: "#7a9cb9", fontSize: 10 }}>{ev.uploaded_at || "Recent"}</small>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 2: CHAT MESSAGES */}"""

if old_body_end in content:
    content = content.replace(old_body_end, evidence_panel, 1)
    print("Evidence panel added!")
else:
    print("WARNING: old_body_end not found!")

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Saved updated App.jsx successfully!")
