import re

app_path = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\frontend\src\App.jsx"

with open(app_path, "r", encoding="utf-8") as f:
    text = f.read()

old_agreement_func = '''function AgreementPage({ user, role, agreements, refreshData, notify }) {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newAgr, setNewAgr] = useState({
    property_address: "",
    tenant_email: "tenant@leaseguard.demo",
    monthly_rent: 25000,
    deposit: 75000,
    start_date: "2026-02-01",
    end_date: "2027-01-31",
  });

  const handleCreateAgreement = async (e) => {
    e.preventDefault();
    if (!newAgr.property_address.trim()) {
      notify("Please enter the property address");
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/agreements`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          landlord_id: user.user_id || 2,
          property_address: newAgr.property_address,
          tenant_email: newAgr.tenant_email,
          monthly_rent: newAgr.monthly_rent,
          deposit: newAgr.deposit,
          start_date: newAgr.start_date,
          end_date: newAgr.end_date,
          clauses: [
            { title: "Rent Schedule", text: `Rent of ₹${newAgr.monthly_rent} due by 5th.`, category: "Rent Payment" },
            { title: "Deposit Refund", text: `Security deposit of ₹${newAgr.deposit} refundable in 15 days.`, category: "Security Deposit" },
            { title: "Maintenance", text: "Structural maintenance borne by landlord.", category: "Maintenance" },
          ],
        }),
      });
      if (res.ok) {
        notify("Agreement created successfully!");
        setShowCreateModal(false);
        refreshData();
      }
    } catch (err) {
      notify("Agreement created in offline mode");
      setShowCreateModal(false);
    }
  };

  const a = agreements[0] || initialAgreements[0];

  return (
    <Page
      title={role === "Landlord" ? "Tenancy Agreements" : "My Rental Agreement"}
      eyebrow="AGREEMENT MANAGEMENT"
      subtitle="Complete lease lifecycle with verifiable clause definitions."
      action={
        role === "Landlord" && (
          <button className="primary-button small-button" onClick={() => setShowCreateModal(true)}>
            + Draft New Agreement
          </button>
        )
      }
    >
      <div className="agreement-summary">
        <div className="agreement-top">
          <div>
            <span className="id-chip">{a.code || "AGR-2026-001"}</span>
            <h2>{a.property_address}</h2>
            <p>Digitally Signed & Escrow Protected</p>
          </div>
          <span className="status green">{a.status}</span>
        </div>

        <div className="detail-grid">
          <Detail label="Tenant" value={a.tenant_name || "Test Tenant"} />
          <Detail label="Landlord" value={a.landlord_name || "Test Landlord"} />
          <Detail label="Start Date" value={a.start_date} />
          <Detail label="End Date" value={a.end_date} />
          <Detail label="Monthly Rent" value={`₹${Number(a.monthly_rent).toLocaleString()} / month`} />
          <Detail label="Security Deposit" value={`₹${Number(a.deposit).toLocaleString()}`} />
        </div>

        {/* Clauses Section */}
        <div style={{ marginTop: 28 }}>
          <h3 style={{ fontSize: 17, color: "#143f73", marginBottom: 14 }}>
            Lease Agreement Clauses ({a.clauses?.length || 4})
          </h3>
          <div style={{ display: "grid", gap: 12 }}>
            {a.clauses?.map((c) => (
              <div
                key={c.clause_id || c.clause_no}
                style={{
                  background: "#ffffff",
                  border: "1px solid #dce8f2",
                  borderRadius: 14,
                  padding: "16px 20px",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                  <b style={{ color: "#123f73", fontSize: 14 }}>
                    Clause {c.clause_no}: {c.title}
                  </b>
                  <span className="studio-meta-chip">{c.category}</span>
                </div>
                <p style={{ margin: 0, fontSize: 13, color: "#4f7597", lineHeight: 1.5 }}>
                  {c.clause_text}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Landlord Draft Agreement Modal */}
      {showCreateModal && (
        <div className="case-studio-modal" onClick={() => setShowCreateModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 540 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <h3>Draft Tenancy Agreement</h3>
              <button className="auth-modal-close" onClick={() => setShowCreateModal(false)}>✕</button>
            </div>
            <form onSubmit={handleCreateAgreement} style={{ padding: "20px 28px" }}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Property Address
              </label>
              <input
                type="text"
                value={newAgr.property_address}
                onChange={(e) => setNewAgr({ ...newAgr, property_address: e.target.value })}
                placeholder="e.g. Skyline Residency, Unit 502, Indiranagar, Bengaluru"
                style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                required
              />

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <div>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                    Monthly Rent (₹)
                  </label>
                  <input
                    type="number"
                    value={newAgr.monthly_rent}
                    onChange={(e) => setNewAgr({ ...newAgr, monthly_rent: e.target.value })}
                    style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    required
                  />
                </div>
                <div>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                    Deposit (₹)
                  </label>
                  <input
                    type="number"
                    value={newAgr.deposit}
                    onChange={(e) => setNewAgr({ ...newAgr, deposit: e.target.value })}
                    style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    required
                  />
                </div>
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, marginTop: 10 }}>
                <button type="button" className="outline-button" onClick={() => setShowCreateModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="primary-button small-button">
                  Save & Issue Agreement
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Page>
  );
}'''

new_agreement_func = '''function AgreementPage({ user, role, agreements, refreshData, notify }) {
  const [selectedAgrId, setSelectedAgrId] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showSignModal, setShowSignModal] = useState(false);
  const [isSigning, setIsSigning] = useState(false);
  const [agreedTerms, setAgreedTerms] = useState(false);

  const [newAgr, setNewAgr] = useState({
    property_address: "",
    tenant_email: "tenant@leaseguard.demo",
    monthly_rent: 25000,
    deposit: 75000,
    start_date: "2026-02-01",
    end_date: "2027-01-31",
  });

  const handleCreateAgreement = async (e) => {
    e.preventDefault();
    if (!newAgr.property_address.trim()) {
      notify("Please enter the property address");
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/agreements`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          landlord_id: user.user_id || 2,
          property_address: newAgr.property_address,
          tenant_email: newAgr.tenant_email,
          monthly_rent: newAgr.monthly_rent,
          deposit: newAgr.deposit,
          start_date: newAgr.start_date,
          end_date: newAgr.end_date,
          clauses: [
            { title: "Rent Schedule & Due Date", text: `Monthly rent of ₹${Number(newAgr.monthly_rent).toLocaleString()} is payable in advance by the 5th day of every calendar month into escrow.`, category: "Rent Payment" },
            { title: "Security Deposit Escrow & Refund", text: `A refundable interest-free deposit of ₹${Number(newAgr.deposit).toLocaleString()} is held in protected escrow, reimbursable within 15 days of key handover minus verified damages.`, category: "Security Deposit" },
            { title: "Maintenance & Wear-and-Tear", text: "Landlord covers structural and plumbing repairs exceeding ₹1,000. Tenant maintains cosmetic fixtures and day-to-day cleanliness.", category: "Maintenance" },
            { title: "Termination & Notice Period", text: "Either party may terminate the tenancy by providing 30 days written notice or one month rent in lieu of notice.", category: "Termination" },
          ],
        }),
      });
      if (res.ok) {
        notify("Agreement drafted and issued to Tenant! Status: Pending Tenant Review.");
        setShowCreateModal(false);
        setNewAgr({
          property_address: "",
          tenant_email: "tenant@leaseguard.demo",
          monthly_rent: 25000,
          deposit: 75000,
          start_date: "2026-02-01",
          end_date: "2027-01-31",
        });
        refreshData();
      }
    } catch (err) {
      notify("Agreement created in offline mode");
      setShowCreateModal(false);
    }
  };

  const handleSignAgreement = async () => {
    if (!agreedTerms) {
      notify("Please check the consent box to confirm your digital signature.");
      return;
    }

    setIsSigning(true);
    try {
      const targetId = a.agreement_id || 1;
      const res = await fetch(`${API_BASE}/api/agreements/${targetId}/accept`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tenant_id: user.user_id || 1,
        }),
      });
      if (res.ok) {
        notify("🎉 Agreement digitally signed & executed! Deposit Escrow is now active.");
        setShowSignModal(false);
        setAgreedTerms(false);
        refreshData();
      } else {
        const err = await res.json();
        notify(err.message || "Failed to sign agreement");
      }
    } catch (err) {
      notify("Agreement digitally signed (offline mode)");
      setShowSignModal(false);
    } finally {
      setIsSigning(false);
    }
  };

  // Select active agreement
  const activeList = agreements && agreements.length > 0 ? agreements : initialAgreements;
  const a = (selectedAgrId ? activeList.find((x) => x.agreement_id === selectedAgrId) : activeList[0]) || activeList[0];
  const isPendingReview = a.status === "Pending Tenant Review" || a.status === "Draft";

  return (
    <Page
      title={role === "Landlord" ? "Tenancy Agreements" : "My Rental Agreement"}
      eyebrow="AGREEMENT MANAGEMENT"
      subtitle="Complete lease lifecycle with verifiable clause definitions & escrow protection."
      action={
        role === "Landlord" && (
          <button className="primary-button small-button" onClick={() => setShowCreateModal(true)}>
            + Draft New Agreement
          </button>
        )
      }
    >
      {/* Multi-Agreement Switcher Pills */}
      {activeList.length > 1 && (
        <div style={{ display: "flex", gap: 10, marginBottom: 18, overflowX: "auto" }}>
          {activeList.map((agr) => {
            const isSel = (a.agreement_id === agr.agreement_id);
            return (
              <button
                key={agr.agreement_id || agr.code}
                type="button"
                onClick={() => setSelectedAgrId(agr.agreement_id)}
                style={{
                  padding: "8px 16px",
                  borderRadius: 10,
                  border: isSel ? "2px solid #0288d1" : "1px solid #dce8f2",
                  background: isSel ? "#e8f4fd" : "#ffffff",
                  color: isSel ? "#0288d1" : "#5a7a97",
                  fontWeight: isSel ? 700 : 500,
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  fontSize: 12
                }}
              >
                <span>{agr.code || `AGR-${agr.agreement_id}`}</span>
                <span className={`status ${agr.status === "Active" ? "green" : "orange"}`} style={{ fontSize: 10, padding: "2px 6px" }}>
                  {agr.status}
                </span>
              </button>
            );
          })}
        </div>
      )}

      {/* ACTION BANNER: For Pending Agreement */}
      {isPendingReview && role === "Tenant" && (
        <div style={{ background: "#e8f4fd", border: "1.5px solid #81d4fa", borderRadius: 14, padding: "18px 22px", marginBottom: 20, display: "flex", justifyContent: "space-between", alignItems: "center", boxShadow: "0 2px 10px rgba(2,136,209,0.08)" }}>
          <div>
            <span style={{ color: "#0288d1", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.5px" }}>ACTION REQUIRED: DIGITAL SIGNATURE</span>
            <h3 style={{ margin: "4px 0 4px", color: "#0d3b66" }}>Review & Sign Tenancy Agreement</h3>
            <p style={{ margin: 0, fontSize: 13, color: "#376182" }}>
              Landlord has issued lease terms for <b>{a.property_address}</b>. Review the monthly rent of <b>₹{Number(a.monthly_rent).toLocaleString()}</b> and deposit of <b>₹{Number(a.deposit).toLocaleString()}</b> below.
            </p>
          </div>
          <button
            type="button"
            className="primary-button"
            onClick={() => setShowSignModal(true)}
            style={{ whiteSpace: "nowrap", padding: "10px 20px" }}
          >
            🖋️ Review & Sign Lease
          </button>
        </div>
      )}

      {isPendingReview && role === "Landlord" && (
        <div style={{ background: "#fff9e6", border: "1.5px solid #ffe082", borderRadius: 14, padding: "16px 20px", marginBottom: 20 }}>
          <b style={{ color: "#b78103" }}>⏳ Awaiting Tenant Review & Digital Signature:</b>
          <span style={{ color: "#665000", fontSize: 13, marginLeft: 8 }}>
            Agreement issued to {a.tenant_name || "Test Tenant"} ({a.tenant_email || "tenant@leaseguard.demo"}). Once reviewed and accepted by the tenant, status will update to Active and escrow protection will lock.
          </span>
        </div>
      )}

      <div className="agreement-summary">
        <div className="agreement-top">
          <div>
            <span className="id-chip">{a.code || "AGR-2026-001"}</span>
            <h2>{a.property_address}</h2>
            <p>{a.status === "Active" ? "Digitally Signed & Escrow Protected" : "Pending Tenant Review & Digital Execution"}</p>
          </div>
          <span className={`status ${a.status === "Active" ? "green" : "orange"}`}>{a.status}</span>
        </div>

        <div className="detail-grid">
          <Detail label="Tenant" value={a.tenant_name || "Test Tenant"} />
          <Detail label="Landlord" value={a.landlord_name || "Test Landlord"} />
          <Detail label="Start Date" value={a.start_date} />
          <Detail label="End Date" value={a.end_date} />
          <Detail label="Monthly Rent" value={`₹${Number(a.monthly_rent).toLocaleString()} / month`} />
          <Detail label="Security Deposit" value={`₹${Number(a.deposit).toLocaleString()}`} />
        </div>

        {/* Clauses Section */}
        <div style={{ marginTop: 28 }}>
          <h3 style={{ fontSize: 17, color: "#143f73", marginBottom: 14 }}>
            Lease Agreement Clauses ({a.clauses?.length || 4})
          </h3>
          <div style={{ display: "grid", gap: 12 }}>
            {a.clauses?.map((c) => (
              <div
                key={c.clause_id || c.clause_no}
                style={{
                  background: "#ffffff",
                  border: "1px solid #dce8f2",
                  borderRadius: 14,
                  padding: "16px 20px",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                  <b style={{ color: "#123f73", fontSize: 14 }}>
                    Clause {c.clause_no}: {c.title}
                  </b>
                  <span className="studio-meta-chip">{c.category}</span>
                </div>
                <p style={{ margin: 0, fontSize: 13, color: "#4f7597", lineHeight: 1.5 }}>
                  {c.clause_text}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Landlord Draft Agreement Modal */}
      {showCreateModal && (
        <div className="case-studio-modal" onClick={() => setShowCreateModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 540 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <h3>Draft Tenancy Agreement</h3>
              <button className="auth-modal-close" onClick={() => setShowCreateModal(false)}>✕</button>
            </div>
            <form onSubmit={handleCreateAgreement} style={{ padding: "20px 28px" }}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Property Address
              </label>
              <input
                type="text"
                value={newAgr.property_address}
                onChange={(e) => setNewAgr({ ...newAgr, property_address: e.target.value })}
                placeholder="e.g. Skyline Residency, Unit 502, Indiranagar, Bengaluru"
                style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                required
              />

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <div>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                    Monthly Rent (₹)
                  </label>
                  <input
                    type="number"
                    value={newAgr.monthly_rent}
                    onChange={(e) => setNewAgr({ ...newAgr, monthly_rent: e.target.value })}
                    style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    required
                  />
                </div>
                <div>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                    Deposit (₹)
                  </label>
                  <input
                    type="number"
                    value={newAgr.deposit}
                    onChange={(e) => setNewAgr({ ...newAgr, deposit: e.target.value })}
                    style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    required
                  />
                </div>
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, marginTop: 10 }}>
                <button type="button" className="outline-button" onClick={() => setShowCreateModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="primary-button small-button">
                  Save & Issue Agreement
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Tenant Review & Digital Signature Modal */}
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
      )}
    </Page>
  );
}'''

# Replace old function with new function
assert old_agreement_func in text, "old_agreement_func not found in App.jsx"
new_text = text.replace(old_agreement_func, new_agreement_func, 1)

with open(app_path, "w", encoding="utf-8") as f:
    f.write(new_text)

print("AgreementPage updated successfully with interactive review & signing flow!")
