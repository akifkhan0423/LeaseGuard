import re

app_path = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

with open(app_path, "r", encoding="utf-8") as f:
    text = f.read()

# Pass setPage to AgreementPage
text = text.replace(
'''            {page === "agreement" && (
              <AgreementPage
                user={user}
                role={role}
                agreements={agreements}
                refreshData={refreshData}
                notify={notify}
              />
            )}''',
'''            {page === "agreement" && (
              <AgreementPage
                user={user}
                role={role}
                agreements={agreements}
                refreshData={refreshData}
                notify={notify}
                setPage={setPage}
              />
            )}'''
)

# Update AgreementPage signature
old_sig = 'function AgreementPage({ user, role, agreements, refreshData, notify }) {'
new_sig = '''function AgreementPage({ user, role, agreements, refreshData, notify, setPage }) {
  const [showDeductionModal, setShowDeductionModal] = useState(false);
  const [deductionForm, setDeductionForm] = useState({ amount: 25000, reason: "Wall repainting and scuff marks left in living room" });'''

assert old_sig in text, "old_sig not found"
text = text.replace(old_sig, new_sig, 1)

# Add deduction handlers
old_handlers_anchor = '    } finally {\n      setIsSigning(false);\n    }\n  };'
new_handlers = '''    } finally {
      setIsSigning(false);
    }
  };

  const handleFileDeduction = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${a.agreement_id}/deduction-claim`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          amount: Number(deductionForm.amount),
          reason: deductionForm.reason,
          landlord_id: user.user_id || 2,
        }),
      });
      if (res.ok) {
        notify("Move-out deduction claim submitted! Tenant notified.");
        setShowDeductionModal(false);
        refreshData();
      }
    } catch (err) {
      notify("Deduction claim filed (offline mode)");
      setShowDeductionModal(false);
    }
  };

  const handleDisputeDeduction = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${a.agreement_id}/dispute-deduction`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tenant_id: user.user_id || 1,
        }),
      });
      if (res.ok) {
        notify("⚖️ Deduction contested! Dispute case escalated to Case Mediator.");
        refreshData();
        if (setPage) setPage("disputes");
      }
    } catch (err) {
      notify("Deduction disputed (offline mode)");
      if (setPage) setPage("disputes");
    }
  };

  const handleAcceptDeduction = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${a.agreement_id}/accept-deduction`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tenant_id: user.user_id || 1,
        }),
      });
      if (res.ok) {
        notify("Deduction accepted. Remaining deposit released from escrow.");
        refreshData();
      }
    } catch (err) {
      notify("Deduction accepted (offline mode)");
    }
  };'''

assert old_handlers_anchor in text, "old_handlers_anchor not found"
text = text.replace(old_handlers_anchor, new_handlers, 1)

# Update action prop of Page in AgreementPage
old_action = '''      action={
        role === "Landlord" && (
          <button className="primary-button small-button" onClick={() => setShowCreateModal(true)}>
            + Draft New Agreement
          </button>
        )
      }'''

new_action = '''      action={
        role === "Landlord" && (
          <div style={{ display: "flex", gap: 10 }}>
            {a.status === "Active" && (!a.deduction_status || a.deduction_status === "None" || a.deduction_status === "Settled") && (
              <button
                type="button"
                className="primary-button small-button"
                style={{ background: "#e65100", borderColor: "#e65100" }}
                onClick={() => setShowDeductionModal(true)}
              >
                ⚠️ Claim Deposit Deduction
              </button>
            )}
            <button className="primary-button small-button" onClick={() => setShowCreateModal(true)}>
              + Draft New Agreement
            </button>
          </div>
        )
      }'''

assert old_action in text, "old_action not found"
text = text.replace(old_action, new_action, 1)

# Add deduction banners after multi-agreement switcher
old_banner_anchor = '{/* ACTION BANNER: For Pending Agreement */}'
new_banners = '''{/* ACTION BANNER: For Deduction Claim */}
      {a.deduction_status === "Pending Tenant Review" && role === "Tenant" && (
        <div style={{ background: "#fff3e0", border: "1.5px solid #ffb74d", borderRadius: 14, padding: "18px 22px", marginBottom: 20, boxShadow: "0 2px 10px rgba(230,81,0,0.08)" }}>
          <span style={{ color: "#e65100", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.5px" }}>MOVE-OUT DEPOSIT DEDUCTION CLAIM</span>
          <h3 style={{ margin: "4px 0 4px", color: "#bf360c" }}>Landlord Filed a Deduction Claim of ₹{Number(a.deduction_claim_amount || 25000).toLocaleString()}</h3>
          <p style={{ margin: "0 0 14px", fontSize: 13, color: "#5d4037" }}>
            <b>Reason Cited:</b> "{a.deduction_claim_reason || "Wall repainting and scuff mark repair"}". Under Clause 2, deductions must be verified against move-in checklists and require itemized tax receipts.
          </p>
          <div style={{ display: "flex", gap: 10 }}>
            <button
              type="button"
              className="primary-button"
              style={{ background: "#d32f2f", borderColor: "#c62828" }}
              onClick={handleDisputeDeduction}
            >
              ⚖️ Contest & Dispute Claim (Escalate to Mediation)
            </button>
            <button
              type="button"
              className="outline-button"
              onClick={handleAcceptDeduction}
            >
              ✓ Accept Deduction (Refund Remaining ₹{Number((a.deposit || 75000) - (a.deduction_claim_amount || 25000)).toLocaleString()})
            </button>
          </div>
        </div>
      )}

      {a.deduction_status === "Pending Tenant Review" && role === "Landlord" && (
        <div style={{ background: "#fff8e1", border: "1.5px solid #ffe082", borderRadius: 14, padding: "16px 20px", marginBottom: 20 }}>
          <b style={{ color: "#b78103" }}>⏳ Move-Out Deduction Claim Submitted:</b>
          <span style={{ color: "#665000", fontSize: 13, marginLeft: 8 }}>
            You claimed a deposit deduction of <b>₹{Number(a.deduction_claim_amount || 25000).toLocaleString()}</b> for <i>"{a.deduction_claim_reason || "Wall repainting"}"</i>. The tenant has been notified to accept or contest this claim.
          </span>
        </div>
      )}

      {a.deduction_status === "Disputed" && (
        <div style={{ background: "#fef2f2", border: "1.5px solid #fca5a5", borderRadius: 14, padding: "16px 20px", marginBottom: 20 }}>
          <b style={{ color: "#b91c1c" }}>⚖️ Deduction Contested by Tenant:</b>
          <span style={{ color: "#7f1d1d", fontSize: 13, marginLeft: 8 }}>
            The tenant contested the ₹{Number(a.deduction_claim_amount || 25000).toLocaleString()} deduction claim. An official dispute case has been opened and assigned to Case Mediator.
          </span>
        </div>
      )}

      {/* ACTION BANNER: For Pending Agreement */}'''

assert old_banner_anchor in text, "old_banner_anchor not found"
text = text.replace(old_banner_anchor, new_banners, 1)

# Add showDeductionModal JSX before </Page>
old_page_end = '      {/* Tenant Review & Digital Signature Modal */}'
deduction_modal_jsx = '''      {/* Landlord File Deduction Claim Modal */}
      {showDeductionModal && (
        <div className="case-studio-modal" onClick={() => setShowDeductionModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 540 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <div>
                <span className="studio-meta-chip">{a.code}</span>
                <h3 style={{ margin: "4px 0 0", color: "#143f73" }}>File Move-Out Deposit Deduction Claim</h3>
              </div>
              <button className="auth-modal-close" onClick={() => setShowDeductionModal(false)}>✕</button>
            </div>
            <form onSubmit={handleFileDeduction} style={{ padding: "20px 28px" }}>
              <p style={{ color: "#6484a4", fontSize: 13, marginBottom: 16 }}>
                Under platform escrow rules, enter the proposed deduction amount and damage justification. The tenant will be given the option to accept or contest.
              </p>

              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Claimed Deduction Amount (₹) (Max Deposit: ₹{Number(a.deposit || 75000).toLocaleString()})
              </label>
              <input
                type="number"
                value={deductionForm.amount}
                onChange={(e) => setDeductionForm({ ...deductionForm, amount: e.target.value })}
                max={a.deposit || 75000}
                style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                required
              />

              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Damage Description & Repair Justification
              </label>
              <textarea
                rows={3}
                value={deductionForm.reason}
                onChange={(e) => setDeductionForm({ ...deductionForm, reason: e.target.value })}
                placeholder="e.g. Wall painting scuff marks and plaster touch-up required in living room..."
                style={{ width: "100%", padding: 12, borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 18, fontFamily: "inherit", fontSize: 13 }}
                required
              />

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="outline-button" onClick={() => setShowDeductionModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="primary-button" style={{ background: "#e65100", borderColor: "#e65100" }}>
                  Submit Claim to Tenant
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Tenant Review & Digital Signature Modal */}'''

assert old_page_end in text, "old_page_end not found"
text = text.replace(old_page_end, deduction_modal_jsx, 1)

with open(app_path, "w", encoding="utf-8") as f:
    f.write(text)

print("[OK] App.jsx updated with complete Deposit Deduction Claim and Dispute flow!")
