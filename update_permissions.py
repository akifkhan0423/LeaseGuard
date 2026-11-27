import re

app_path = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

with open(app_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Remove the demo walkthrough bar and inner layout wrapper
walkthrough_pattern = r'  /\* ---------------- MAIN APPLICATION ---------------- \*/\s*return \(\s*<div className="app-shell" style=\{\{ display: "flex", flexDirection: "column" \}\}>\s*\{/\* Presentation-2 Live Demo Script Controller Bar \(Slide 22\) \*/\}\s*<div className="demo-walkthrough-bar">[\s\S]*?</div>\s*</div>\s*<div style=\{\{ display: "flex", flex: 1, minHeight: "calc\(100vh - 46px\)" \}\}>\s*\{/\* Sidebar \*/\}'

replacement_header = '''  /* ---------------- MAIN APPLICATION ---------------- */
  return (
    <div className="app-shell">
      {/* Sidebar */}'''

new_text, count = re.subn(walkthrough_pattern, replacement_header, text)
print(f"Step 1: Removed walkthrough bar: {count} match")

# Remove extra closing </div> for the inner wrapper around line 682
closing_pattern = r'(\{page === "settings" && <SettingsPage notify=\{notify\} />\}\s*</div>\s*</main>\s*)</div>(\s*\{/\* Case Review Studio Modal)'
new_text, count2 = re.subn(closing_pattern, r'\1\2', new_text)
print(f"Step 2: Removed closing div: {count2} match")

# 2. Add isMediatorOrAdmin and isResolved in CaseStudioModal
modal_init_pattern = r'(function CaseStudioModal\(\{ dispute, user, role, onClose, refreshData, notify \}\) \{[\s\S]*?const disputeId = dispute\.dispute_id \|\| 1;)'
modal_init_replacement = r'''\1

  const isMediatorOrAdmin = role === "Mediator" || role === "Admin";
  const isResolved = disputeRecord.status === "RESOLVED";

  // Prevent non-mediators from being trapped on restricted tabs
  useEffect(() => {
    if (!isMediatorOrAdmin && tab === "ml") {
      setTab("timeline");
    }
    if (!isMediatorOrAdmin && !isResolved && tab === "resolve") {
      setTab("timeline");
    }
  }, [role, isMediatorOrAdmin, isResolved]);'''

new_text, count3 = re.subn(modal_init_pattern, modal_init_replacement, new_text)
print(f"Step 3: Added role check state & effect: {count3} match")

# 3. Secure handleRunMLAnalysis with role check
ml_run_old = r'(const handleRunMLAnalysis = async \(\) => \{\s*)setIsAnalyzing\(true\);'
ml_run_new = r'''\1if (!isMediatorOrAdmin) {
    notify("Access Denied: ML Decision Support is restricted to certified Mediators.");
    return;
  }
  setIsAnalyzing(true);'''
new_text, count4 = re.subn(ml_run_old, ml_run_new, new_text)
print(f"Step 4: Secured handleRunMLAnalysis: {count4} match")

# 4. Secure handleReviewML with role check
ml_rev_old = r'(const handleReviewML = async \(status\) => \{\s*)try \{'
ml_rev_new = r'''\1if (!isMediatorOrAdmin) {
    notify("Access Denied: Only certified Mediators can review ML suggestions.");
    return;
  }
  try {'''
new_text, count5 = re.subn(ml_rev_old, ml_rev_new, new_text)
print(f"Step 5: Secured handleReviewML: {count5} match")

# 5. Secure handleResolveCase with role check
resolve_old = r'(const handleResolveCase = async \(e\) => \{\s*e\.preventDefault\(\);\s*)if \(!resolutionOutcome\.trim\(\)\) \{'
resolve_new = r'''\1if (!isMediatorOrAdmin) {
    notify("Access Denied: Only certified Mediators and Admins can record binding settlements.");
    return;
  }
  if (!resolutionOutcome.trim()) {'''
new_text, count6 = re.subn(resolve_old, resolve_new, new_text)
print(f"Step 6: Secured handleResolveCase: {count6} match")

# 6. Update tab switcher buttons in CaseStudioModal
tabs_old = r'''        \{/\* Tab Switcher \*/\}
        <div className="studio-tabs">
          <button className=\{`studio-tab \$\{tab === "timeline" \? "active" : ""\}`\} onClick=\{\(\) => setTab\("timeline"\)\}>
            Case Timeline \(\{timeline\.length\}\)
          </button>
          <button className=\{`studio-tab \$\{tab === "evidence" \? "active" : ""\}`\} onClick=\{\(\) => setTab\("evidence"\)\}>
            📁 Evidence & Photos \(\{displayEvidence\.length\}\)
          </button>
          <button className=\{`studio-tab \$\{tab === "chat" \? "active" : ""\}`\} onClick=\{\(\) => setTab\("chat"\)\}>
            Messages \(\{messages\.length\}\)
          </button>
          <button className=\{`studio-tab \$\{tab === "ml" \? "active" : ""\}`\} onClick=\{\(\) => setTab\("ml"\)\}>
            ⚡ ML Decision Support
          </button>
          <button className=\{`studio-tab \$\{tab === "resolve" \? "active" : ""\}`\} onClick=\{\(\) => setTab\("resolve"\)\}>
            \{disputeRecord\.status === "RESOLVED" \? "Resolution Record" : "Arbitrate & Resolve"\}
          </button>
        </div>'''

tabs_new = '''        {/* Tab Switcher */}
        <div className="studio-tabs">
          <button className={`studio-tab ${tab === "timeline" ? "active" : ""}`} onClick={() => setTab("timeline")}>
            Case Timeline ({timeline.length})
          </button>
          <button className={`studio-tab ${tab === "evidence" ? "active" : ""}`} onClick={() => setTab("evidence")}>
            📁 Evidence & Photos ({displayEvidence.length})
          </button>
          <button className={`studio-tab ${tab === "chat" ? "active" : ""}`} onClick={() => setTab("chat")}>
            Messages ({messages.length})
          </button>
          {isMediatorOrAdmin && (
            <button className={`studio-tab ${tab === "ml" ? "active" : ""}`} onClick={() => setTab("ml")}>
              ⚡ ML Decision Support
            </button>
          )}
          {(isResolved || isMediatorOrAdmin) && (
            <button className={`studio-tab ${tab === "resolve" ? "active" : ""}`} onClick={() => setTab("resolve")}>
              {isResolved ? "Resolution Record" : "Arbitrate & Resolve"}
            </button>
          )}
        </div>'''

new_text, count7 = re.subn(tabs_old, tabs_new, new_text)
print(f"Step 7: Updated tab switcher buttons: {count7} match")

# 7. Update Tab 4 body to show read-only access message if non-mediator
resolve_body_old = r'''          \{/\* TAB 4: ARBITRATION & RESOLUTION \(Slide 15 & 22\) \*/\}
          \{tab === "resolve" && \(
            <div>
              \{disputeRecord\.status === "RESOLVED" \? \(
                <div className="resolution-certificate">
                  <div className="cert-header">
                    <div className="cert-stamp">✓</div>
                    <div>
                      <span className="eyebrow" style=\{\{ color: "#18a779" \}\}>OFFICIAL MEDIATED RESOLUTION</span>
                      <h3 style=\{\{ margin: "2px 0 0", color: "#143f73" \}\}>Dispute Bindingly Settled</h3>
                    </div>
                  </div>
                  <p style=\{\{ fontSize: 14, color: "#173f6f", lineHeight: 1\.6 \}\}>
                    \{disputeRecord\.outcome\}
                  </p>
                  <small style=\{\{ color: "#7b96ad", display: "block", marginTop: 14 \}\}>
                    Preserved under Indian Arbitration and Conciliation Act • Resolved by \{disputeRecord\.mediator_name\}
                  </small>
                </div>
              \) : \(
                <div style=\{\{ background: "#f8fbfe", border: "1px solid #dce8f2", borderRadius: 16, padding: 22 \}\}>
                  <h3 style=\{\{ color: "#123f73", margin: "0 0 8px" \}\}>Record Binding Mediation Settlement</h3>
                  <p style=\{\{ color: "#6484a4", fontSize: 13, marginBottom: 16 \}\}>
                    As the certified mediator, enter the final agreed findings, deposit allocation, and close the dispute\.
                  </p>
                  <form onSubmit=\{handleResolveCase\}>
                    <textarea
                      rows=\{4\}
                      value=\{resolutionOutcome\}
                      onChange=\{\(e\) => setResolutionOutcome\(e\.target\.value\)\}
                      placeholder="e\.g\. Settlement Terms: Landlord shall refund ₹12,000 to tenant via bank NEFT within 48 hours; remaining ₹3,000 retained for documented paint touch-up\."
                      style=\{\{ width: "100%", padding: 12, borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14, fontFamily: "inherit" \}\}
                      required
                    />
                    <button type="submit" className="primary-button">
                      Record Official Resolution & Close Dispute
                    </button>
                  </form>
                </div>
              \)\}
            </div>
          \)\}'''

resolve_body_new = '''          {/* TAB 4: ARBITRATION & RESOLUTION (Slide 15 & 22) */}
          {tab === "resolve" && (
            <div>
              {isResolved ? (
                <div className="resolution-certificate">
                  <div className="cert-header">
                    <div className="cert-stamp">✓</div>
                    <div>
                      <span className="eyebrow" style={{ color: "#18a779" }}>OFFICIAL MEDIATED RESOLUTION</span>
                      <h3 style={{ margin: "2px 0 0", color: "#143f73" }}>Dispute Bindingly Settled</h3>
                    </div>
                  </div>
                  <p style={{ fontSize: 14, color: "#173f6f", lineHeight: 1.6 }}>
                    {disputeRecord.outcome}
                  </p>
                  <small style={{ color: "#7b96ad", display: "block", marginTop: 14 }}>
                    Preserved under Indian Arbitration and Conciliation Act • Resolved by {disputeRecord.mediator_name}
                  </small>
                </div>
              ) : isMediatorOrAdmin ? (
                <div style={{ background: "#f8fbfe", border: "1px solid #dce8f2", borderRadius: 16, padding: 22 }}>
                  <h3 style={{ color: "#123f73", margin: "0 0 8px" }}>Record Binding Mediation Settlement</h3>
                  <p style={{ color: "#6484a4", fontSize: 13, marginBottom: 16 }}>
                    As the certified mediator, enter the final agreed findings, deposit allocation, and close the dispute.
                  </p>
                  <form onSubmit={handleResolveCase}>
                    <textarea
                      rows={4}
                      value={resolutionOutcome}
                      onChange={(e) => setResolutionOutcome(e.target.value)}
                      placeholder="e.g. Settlement Terms: Landlord shall refund ₹12,000 to tenant via bank NEFT within 48 hours; remaining ₹3,000 retained for documented paint touch-up."
                      style={{ width: "100%", padding: 12, borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14, fontFamily: "inherit" }}
                      required
                    />
                    <button type="submit" className="primary-button">
                      Record Official Resolution & Close Dispute
                    </button>
                  </form>
                </div>
              ) : (
                <div style={{ background: "#f8fbfe", border: "1.5px solid #dce8f2", borderRadius: 16, padding: 26, textAlign: "center" }}>
                  <div style={{ fontSize: 32, marginBottom: 10 }}>🔒</div>
                  <h3 style={{ color: "#123f73", margin: "0 0 8px" }}>Mediator Authorization Required</h3>
                  <p style={{ color: "#6484a4", fontSize: 13, maxWidth: 520, margin: "0 auto 14px", lineHeight: 1.6 }}>
                    Under the Indian Arbitration and Conciliation Act, binding resolution orders can only be issued by the certified Case Mediator.
                  </p>
                  <p style={{ color: "#3a658d", fontSize: 13, margin: 0 }}>
                    As a <b>{role}</b>, please submit any questions, responses, and evidence via the <b>Messages</b> and <b>Evidence & Photos</b> tabs.
                  </p>
                </div>
              )}
            </div>
          )}'''

new_text, count8 = re.subn(resolve_body_old, resolve_body_new, new_text)
print(f"Step 8: Updated resolve body with role protection: {count8} match")

with open(app_path, "w", encoding="utf-8") as f:
    f.write(new_text)

print("ALL UPDATES APPLIED TO App.jsx SUCCESSFULLY!")
