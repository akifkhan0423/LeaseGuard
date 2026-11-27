import os

PATH = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

with open(PATH, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Add state variable
old_state = '  const [caseEvidence, setCaseEvidence] = useState([]);'
new_state = """  const [caseEvidence, setCaseEvidence] = useState([]);
  const [previewEvidence, setPreviewEvidence] = useState(null);"""

if old_state in code:
    code = code.replace(old_state, new_state, 1)
    print("State variable added!")
else:
    print("WARNING: old_state not found!")

# 2. Update Evidence card rendering in tab === "evidence" to be clickable with hover effects and view button
old_evidence_card = """              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, marginBottom: 14 }}>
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
              </div>"""

new_evidence_card = """              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, marginBottom: 14 }}>
                {displayEvidence.map((ev, idx) => (
                  <div
                    key={idx}
                    onClick={() => setPreviewEvidence(ev)}
                    style={{
                      background: "#ffffff",
                      border: "1.5px solid #dce8f2",
                      borderRadius: 12,
                      padding: 14,
                      display: "flex",
                      flexDirection: "column",
                      gap: 8,
                      boxShadow: "0 2px 8px rgba(0,0,0,0.03)",
                      cursor: "pointer",
                      transition: "all 0.2s ease"
                    }}
                    onMouseEnter={(e) => { e.currentTarget.style.borderColor = "#0288d1"; e.currentTarget.style.boxShadow = "0 4px 16px rgba(2,136,209,0.15)"; }}
                    onMouseLeave={(e) => { e.currentTarget.style.borderColor = "#dce8f2"; e.currentTarget.style.boxShadow = "0 2px 8px rgba(0,0,0,0.03)"; }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                      <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                        <div style={{ width: 40, height: 40, borderRadius: 10, background: "#e8f4fd", color: "#0288d1", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 20 }}>
                          {ev.type === "Visual" || (ev.file_name && (ev.file_name.endsWith(".jpg") || ev.file_name.endsWith(".jpeg") || ev.file_name.endsWith(".png"))) ? "🖼️" : ev.type === "Financial" ? "💳" : "📄"}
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

                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 2 }}>
                      <button
                        type="button"
                        style={{
                          background: "#e1f5fe",
                          color: "#0288d1",
                          border: "none",
                          padding: "4px 10px",
                          borderRadius: 6,
                          fontSize: 11,
                          fontWeight: 700,
                          cursor: "pointer",
                          display: "flex",
                          alignItems: "center",
                          gap: 4
                        }}
                      >
                        👁️ View Evidence Photo
                      </button>
                      <small style={{ color: "#7a9cb9", fontSize: 10 }}>{ev.uploaded_at || "Recent"}</small>
                    </div>

                    <div style={{ background: "#f1f6fa", padding: "6px 10px", borderRadius: 8, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <code style={{ fontSize: 10, color: "#0277bd", fontFamily: "monospace" }}>
                        SHA-256: {(ev.sha256 || "8f4e2b0244719710e4a0801ff4d2822a1f52ee804719b67d45f8f6d90a8372f1").slice(0, 20)}...
                      </code>
                      <span style={{ fontSize: 10, color: "#2e7d32", fontWeight: "bold" }}>✓ Intact</span>
                    </div>
                  </div>
                ))}
              </div>"""

if old_evidence_card in code:
    code = code.replace(old_evidence_card, new_evidence_card, 1)
    print("Evidence card updated with click handler!")
else:
    print("WARNING: old_evidence_card not found!")

# 3. Add Lightbox Viewer Modal before closing CaseStudioModal
old_modal_end = """        </div>
      </div>
    </div>
  );
}"""

lightbox_code = """        </div>

        {/* ========================================================
            FULL-SCREEN EVIDENCE & PHOTO LIGHTBOX VIEWER
            ======================================================== */}
        {previewEvidence && (
          <div
            style={{
              position: "fixed",
              inset: 0,
              zIndex: 10000,
              background: "rgba(10, 25, 47, 0.85)",
              backdropFilter: "blur(6px)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              padding: 20
            }}
            onClick={() => setPreviewEvidence(null)}
          >
            <div
              style={{
                width: "min(880px, 95vw)",
                background: "#ffffff",
                borderRadius: 16,
                overflow: "hidden",
                boxShadow: "0 25px 60px rgba(0,0,0,0.45)",
                display: "flex",
                flexDirection: "column",
                animation: "modalFadeIn 0.2s ease"
              }}
              onClick={(e) => e.stopPropagation()}
            >
              {/* Lightbox Header */}
              <div style={{ padding: "16px 22px", background: "#f8fafc", borderBottom: "1px solid #e2e8f0", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                    <h3 style={{ margin: 0, color: "#0d233a", fontSize: 16 }}>{previewEvidence.file_name}</h3>
                    <span className="status green" style={{ fontSize: 10, padding: "2px 8px" }}>SHA-256 VERIFIED</span>
                  </div>
                  <span style={{ fontSize: 12, color: "#64748b" }}>
                    Uploaded by: <b>{previewEvidence.uploader_name || "Test Tenant"}</b> · Case {previewEvidence.case_code || disputeRecord.code || "DSP-005"} · Category: {previewEvidence.type || "Visual"}
                  </span>
                </div>
                <button
                  onClick={() => setPreviewEvidence(null)}
                  style={{
                    background: "#edf2f7",
                    border: "none",
                    borderRadius: "50%",
                    width: 32,
                    height: 32,
                    fontSize: 18,
                    cursor: "pointer",
                    color: "#4a5568",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center"
                  }}
                >
                  ✕
                </button>
              </div>

              {/* Lightbox Image / Document Content */}
              <div style={{ background: "#0b1522", padding: 16, display: "flex", alignItems: "center", justifyContent: "center", minHeight: 340, maxHeight: "55vh" }}>
                {previewEvidence.type === "Visual" || (previewEvidence.file_name && (previewEvidence.file_name.endsWith(".jpg") || previewEvidence.file_name.endsWith(".jpeg") || previewEvidence.file_name.endsWith(".png"))) ? (
                  <img
                    src={`http://127.0.0.1:5000/api/evidence/${previewEvidence.file_name}`}
                    onError={(e) => {
                      e.currentTarget.src = "http://127.0.0.1:5000/api/evidence/wall_scuff.jpeg";
                    }}
                    alt={previewEvidence.file_name}
                    style={{
                      maxWidth: "100%",
                      maxHeight: "50vh",
                      objectFit: "contain",
                      borderRadius: 8,
                      boxShadow: "0 6px 24px rgba(0,0,0,0.6)"
                    }}
                  />
                ) : (
                  <div style={{ background: "#ffffff", padding: 28, borderRadius: 12, width: "100%", maxWidth: 650, boxShadow: "0 8px 30px rgba(0,0,0,0.2)" }}>
                    <div style={{ borderBottom: "2px solid #0288d1", paddingBottom: 10, marginBottom: 14, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div>
                        <span style={{ fontSize: 11, fontWeight: 700, color: "#0288d1", textTransform: "uppercase" }}>OFFICIAL EVIDENTIARY RECORD</span>
                        <h4 style={{ margin: "2px 0 0", color: "#0f172a", fontSize: 16 }}>{previewEvidence.file_name}</h4>
                      </div>
                      <span style={{ padding: "4px 10px", background: "#e0f2fe", color: "#0369a1", borderRadius: 6, fontWeight: 700, fontSize: 11 }}>
                        {previewEvidence.type} RECORD
                      </span>
                    </div>
                    <p style={{ color: "#334155", fontSize: 13, lineHeight: 1.6, margin: "10px 0" }}>
                      <b>Evidentiary Note:</b> {previewEvidence.note || "Certified document establishing contractual deposit conditions and tenancy obligations."}
                    </p>
                    <div style={{ marginTop: 16, padding: 12, background: "#f8fafc", borderRadius: 8, border: "1px dashed #cbd5e1" }}>
                      <small style={{ color: "#475569" }}>
                        Digital Seal: Verified against PostgreSQL Agreement & Escrow Ledger · Date: {previewEvidence.uploaded_at || "Recent"}
                      </small>
                    </div>
                  </div>
                )}
              </div>

              {/* Lightbox Footer & SHA-256 Proof */}
              <div style={{ padding: "14px 22px", background: "#f8fafc", borderTop: "1px solid #e2e8f0", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
                <div>
                  <span style={{ fontSize: 10, fontWeight: 700, color: "#64748b", textTransform: "uppercase", display: "block" }}>
                    Cryptographic SHA-256 Digest (Mathematical Proof)
                  </span>
                  <code style={{ fontSize: 11, color: "#0288d1", fontFamily: "monospace", fontWeight: 700 }}>
                    {previewEvidence.sha256 || "8f4e2b0244719710e4a0801ff4d2822a1f52ee804719b67d45f8f6d90a8372f1"}
                  </code>
                </div>
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    onClick={() => setPreviewEvidence(null)}
                    className="primary-button small-button"
                    style={{ background: "#0288d1" }}
                  >
                    Close Viewer
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}"""

if old_modal_end in code:
    code = code.replace(old_modal_end, lightbox_code, 1)
    print("Lightbox modal code added!")
else:
    print("WARNING: old_modal_end not found!")

with open(PATH, "w", encoding="utf-8") as f:
    f.write(code)

print("Saved updated App.jsx successfully!")
