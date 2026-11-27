import re

css_path = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\FullApp.css"
app_path = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

# 1. Update FullApp.css for .case-studio-modal
with open(css_path, "r", encoding="utf-8") as f:
    css_text = f.read()

old_modal_css = '''.case-studio-modal {
  position: fixed;
  inset: 0;
  background: rgba(18, 63, 115, 0.5);
  backdrop-filter: blur(6px);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}'''

new_modal_css = '''.case-studio-modal {
  position: fixed;
  inset: 0;
  background: rgba(18, 63, 115, 0.5);
  backdrop-filter: blur(6px);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow-y: auto;
  overscroll-behavior: contain;
}'''

assert old_modal_css in css_text, "old_modal_css not found"
css_text = css_text.replace(old_modal_css, new_modal_css, 1)

with open(css_path, "w", encoding="utf-8") as f:
    f.write(css_text)

print("[OK] FullApp.css updated with overscroll-behavior: contain and overflow-y: auto")

# 2. Update showSignModal in App.jsx
with open(app_path, "r", encoding="utf-8") as f:
    app_text = f.read()

old_sign_modal = '''      {/* Tenant Review & Digital Signature Modal */}
      {showSignModal && (
        <div className="case-studio-modal" onClick={() => setShowSignModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 560 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <div>
                <span className="studio-meta-chip">{a.code || "AGR-2026-001"}</span>
                <h3 style={{ margin: "4px 0 0", color: "#143f73" }}>Review & Sign Tenancy Agreement</h3>
              </div>
              <button className="auth-modal-close" onClick={() => setShowSignModal(false)}>✕</button>
            </div>

            <div style={{ padding: "20px 28px" }}>
              <p style={{ color: "#6484a4", fontSize: 13, marginBottom: 16 }}>
                Please verify the agreed financial allocation and statutory lease terms before executing your digital signature.
              </p>

              <div style={{ background: "#f8fbfe", border: "1px solid #dce8f2", borderRadius: 12, padding: 16, marginBottom: 18 }}>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 12 }}>
                  <div>
                    <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Agreed Monthly Rent</small>
                    <b style={{ color: "#143f73", fontSize: 17 }}>₹{Number(a.monthly_rent).toLocaleString()} / month</b>
                  </div>
                  <div>
                    <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Protected Escrow Deposit</small>
                    <b style={{ color: "#0288d1", fontSize: 17 }}>₹{Number(a.deposit).toLocaleString()}</b>
                  </div>
                </div>
                <div>
                  <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Property Address</small>
                  <b style={{ color: "#143f73", fontSize: 13 }}>{a.property_address}</b>
                </div>
              </div>

              <div style={{ background: "#ffffff", border: "1px solid #e1edf6", borderRadius: 10, padding: 12, marginBottom: 18, maxHeight: 140, overflowY: "auto" }}>
                <b style={{ fontSize: 12, color: "#123f73", display: "block", marginBottom: 6 }}>Key Covenant Summary:</b>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12, color: "#547594", lineHeight: 1.6 }}>
                  <li>Monthly rent of ₹{Number(a.monthly_rent).toLocaleString()} payable by the 5th of each month.</li>
                  <li>Security deposit of ₹{Number(a.deposit).toLocaleString()} locked in escrow under DigiLocker/IT Act guidelines.</li>
                  <li>Unilateral deposit withholdings prohibited without itemized repair bills.</li>
                  <li>30-day written notice required for tenancy termination.</li>
                </ul>
              </div>

              <div style={{ marginBottom: 20 }}>
                <label style={{ display: "flex", gap: 10, alignItems: "flex-start", cursor: "pointer", fontSize: 12, color: "#284d71", lineHeight: 1.5 }}>
                  <input
                    type="checkbox"
                    checked={agreedTerms}
                    onChange={(e) => setAgreedTerms(e.target.checked)}
                    style={{ marginTop: 2, accentColor: "#0288d1", width: 16, height: 16 }}
                  />
                  <span>
                    I confirm that I have reviewed the lease covenants, agree to the monthly rent of <b>₹{Number(a.monthly_rent).toLocaleString()}</b> and security deposit of <b>₹{Number(a.deposit).toLocaleString()}</b> to be protected in escrow, and electronically execute this tenancy agreement under the Information Technology Act, 2000.
                  </span>
                </label>
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="outline-button" onClick={() => setShowSignModal(false)}>
                  Cancel
                </button>
                <button
                  type="button"
                  className="primary-button"
                  disabled={!agreedTerms || isSigning}
                  onClick={handleSignAgreement}
                  style={{ opacity: agreedTerms ? 1 : 0.6 }}
                >
                  {isSigning ? "Signing..." : "🖋️ Confirm Digital Signature & Activate"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}'''

new_sign_modal = '''      {/* Tenant Review & Digital Signature Modal */}
      {showSignModal && (
        <div className="case-studio-modal" onClick={() => setShowSignModal(false)}>
          <div
            className="case-studio-content"
            style={{
              maxWidth: 580,
              maxHeight: "86vh",
              display: "flex",
              flexDirection: "column",
              borderRadius: 20,
              boxShadow: "0 24px 64px rgba(10, 30, 60, 0.35)",
              overflow: "hidden",
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div className="studio-header" style={{ padding: "16px 24px", borderBottom: "1px solid #e7f0f8", flexShrink: 0 }}>
              <div>
                <span className="studio-meta-chip">{a.code || "AGR-2026-001"}</span>
                <h3 style={{ margin: "4px 0 0", color: "#143f73", fontSize: 18 }}>Review & Sign Tenancy Agreement</h3>
              </div>
              <button className="auth-modal-close" onClick={() => setShowSignModal(false)}>✕</button>
            </div>

            {/* Scrollable Modal Body */}
            <div
              style={{
                padding: "18px 24px",
                overflowY: "auto",
                flex: 1,
                minHeight: 0,
                overscrollBehavior: "contain",
              }}
            >
              <p style={{ color: "#6484a4", fontSize: 13, margin: "0 0 12px", lineHeight: 1.4 }}>
                Please verify the agreed financial allocation and statutory lease terms before executing your digital signature.
              </p>

              {/* Financial Summary Box */}
              <div style={{ background: "#f8fbfe", border: "1px solid #dce8f2", borderRadius: 12, padding: "14px 18px", marginBottom: 12 }}>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 8 }}>
                  <div>
                    <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Agreed Monthly Rent</small>
                    <b style={{ color: "#143f73", fontSize: 17 }}>₹{Number(a.monthly_rent).toLocaleString()} / month</b>
                  </div>
                  <div>
                    <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Protected Escrow Deposit</small>
                    <b style={{ color: "#0288d1", fontSize: 17 }}>₹{Number(a.deposit).toLocaleString()}</b>
                  </div>
                </div>
                <div>
                  <small style={{ color: "#6a88a4", fontSize: 11, display: "block" }}>Property Address</small>
                  <b style={{ color: "#143f73", fontSize: 13 }}>{a.property_address}</b>
                </div>
              </div>

              {/* Covenant Summary Box */}
              <div style={{ background: "#ffffff", border: "1px solid #e1edf6", borderRadius: 10, padding: "10px 14px", marginBottom: 14, maxHeight: 110, overflowY: "auto" }}>
                <b style={{ fontSize: 12, color: "#123f73", display: "block", marginBottom: 4 }}>Key Covenant Summary:</b>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 11.5, color: "#547594", lineHeight: 1.5 }}>
                  <li>Monthly rent of ₹{Number(a.monthly_rent).toLocaleString()} payable by the 5th of each month.</li>
                  <li>Security deposit of ₹{Number(a.deposit).toLocaleString()} locked in escrow under DigiLocker/IT Act guidelines.</li>
                  <li>Unilateral deposit withholdings prohibited without itemized repair bills.</li>
                  <li>30-day written notice required for tenancy termination.</li>
                </ul>
              </div>

              {/* Checkbox Declaration */}
              <div style={{ background: "#f0f8ff", border: "1px solid #cce5ff", borderRadius: 10, padding: "12px 14px", marginBottom: 4 }}>
                <label style={{ display: "flex", gap: 10, alignItems: "flex-start", cursor: "pointer", fontSize: 12, color: "#173f6f", lineHeight: 1.45 }}>
                  <input
                    type="checkbox"
                    checked={agreedTerms}
                    onChange={(e) => setAgreedTerms(e.target.checked)}
                    style={{ marginTop: 2, accentColor: "#0288d1", width: 17, height: 17, flexShrink: 0, cursor: "pointer" }}
                  />
                  <span>
                    I confirm that I have reviewed the lease covenants, agree to the monthly rent of <b>₹{Number(a.monthly_rent).toLocaleString()}</b> and security deposit of <b>₹{Number(a.deposit).toLocaleString()}</b> to be protected in escrow, and electronically execute this tenancy agreement under the Information Technology Act, 2000.
                  </span>
                </label>
              </div>
            </div>

            {/* Docked Sticky Modal Footer */}
            <div
              style={{
                padding: "12px 24px",
                background: "#f8fafc",
                borderTop: "1px solid #e2e8f0",
                display: "flex",
                justifyContent: "flex-end",
                gap: 10,
                flexShrink: 0,
              }}
            >
              <button type="button" className="outline-button" onClick={() => setShowSignModal(false)}>
                Cancel
              </button>
              <button
                type="button"
                className="primary-button"
                disabled={!agreedTerms || isSigning}
                onClick={handleSignAgreement}
                style={{ opacity: agreedTerms ? 1 : 0.6, cursor: agreedTerms ? "pointer" : "not-allowed" }}
              >
                {isSigning ? "Signing..." : "🖋️ Confirm Digital Signature & Activate"}
              </button>
            </div>
          </div>
        </div>
      )}'''

assert old_sign_modal in app_text, "old_sign_modal not found in App.jsx"
app_text = app_text.replace(old_sign_modal, new_sign_modal, 1)

with open(app_path, "w", encoding="utf-8") as f:
    f.write(app_text)

print("[OK] App.jsx updated with docked footer and scrollable body for showSignModal!")
