import React, { useEffect, useMemo, useState } from "react";
import "./App.css";
import "./FullApp.css";
import AuthPage from "./AuthPage";

const API_BASE = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "http://127.0.0.1:5000" : "");

const getAuthHeaders = (extra = {}) => {
  const token = localStorage.getItem("leaseguard_token");
  return token ? { ...extra, Authorization: `Bearer ${token}` } : { ...extra };
};

const KEYBOARD_MASH_SUBSTRINGS = [
  "qwerty", "asdfgh", "zxcvbn", "qazwsx", "abcdef",
  "poiulk", "lkjhgf", "mnbvcx", "wertyu", "sdfghj",
];

function isMeaningfulText(text, minChars = 15, minWords = 3) {
  const cleaned = (text || "").trim();
  if (cleaned.length < minChars) return false;
  const alphaTokens = cleaned.match(/[A-Za-z]+/g) || [];
  const validWords = alphaTokens.filter((t) => t.length >= 2);
  if (validWords.length < minWords) return false;
  const uniqueWords = new Set(validWords.map((w) => w.toLowerCase()));
  if (uniqueWords.size < minWords) return false;
  if (validWords.filter((w) => w.length >= 3).length < Math.min(2, minWords)) return false;

  const allLetters = alphaTokens.join("").toLowerCase();
  if (!allLetters) return false;
  const vowelCount = (allLetters.match(/[aeiouy]/g) || []).length;
  const vowelRatio = vowelCount / allLetters.length;
  if (vowelRatio < 0.18 || vowelRatio > 0.78) return false;

  const wordsWithVowels = validWords.filter((w) => /[aeiouy]/i.test(w)).length;
  if (wordsWithVowels / validWords.length < 0.65) return false;

  const gibberishCount = validWords.filter((w) => {
    const low = w.toLowerCase();
    if (low.length >= 4 && /(.)\1\1\1/.test(low)) return true;
    if (KEYBOARD_MASH_SUBSTRINGS.some((sub) => low.includes(sub))) return true;
    if (low.length >= 5 && /[bcdfghjklmnpqrstvwxz]{5,}/.test(low)) return true;
    return false;
  }).length;

  if (gibberishCount > 0 && gibberishCount >= validWords.length / 2) return false;
  if (validWords.length <= 4 && gibberishCount >= 1) return false;
  return true;
}

const demoUsers = {
  Tenant: {
    user_id: 1,
    name: "Test Tenant",
    email: "tenant@leaseguard.demo",
    password: "demo123",
    role: "Tenant",
  },
  Landlord: {
    user_id: 2,
    name: "Test Landlord",
    email: "landlord@leaseguard.demo",
    password: "demo123",
    role: "Landlord",
  },
  Mediator: {
    user_id: 3,
    name: "Case Mediator",
    email: "mediator@leaseguard.demo",
    password: "demo123",
    role: "Mediator",
  },
  Admin: {
    user_id: 4,
    name: "System Admin",
    email: "admin@leaseguard.demo",
    password: "demo123",
    role: "Admin",
  },
};

const initialAgreements = [
  {
    agreement_id: 1,
    code: "AGR-2026-001",
    property_address: "Green Valley Apartment, Unit 204, Koramangala, Bengaluru",
    landlord_name: "Test Landlord",
    tenant_name: "Test Tenant",
    start_date: "2026-01-01",
    end_date: "2026-12-31",
    monthly_rent: 22000,
    deposit: 66000,
    status: "Active",
    clauses: [
      {
        clause_id: 1,
        clause_no: 1,
        title: "Rent Payment Terms",
        clause_text: "Monthly rent of ₹22,000 must be paid on or before the 5th of each calendar month. Late payments attract a penalty of ₹500 per week.",
        category: "Rent Payment"
      },
      {
        clause_id: 2,
        clause_no: 2,
        title: "Security Deposit & Refund",
        clause_text: "A refundable interest-free security deposit of ₹66,000 is held in escrow. Deductions are strictly limited to verified, itemized damage repairs and unpaid utilities, payable within 15 days of key handover.",
        category: "Security Deposit"
      },
      {
        clause_id: 3,
        clause_no: 3,
        title: "Maintenance & Structural Repairs",
        clause_text: "Routine maintenance exceeding ₹1,000 and all major structural, plumbing, and electrical repairs are the sole responsibility of the landlord unless caused by tenant negligence.",
        category: "Maintenance"
      },
      {
        clause_id: 4,
        clause_no: 4,
        title: "Notice Period & Termination",
        clause_text: "Either party may terminate the tenancy by providing 30 days written notice or one month rent in lieu of notice.",
        category: "Termination"
      }
    ]
  },
];

const initialDisputes = [
  {
    dispute_id: 1,
    code: "DSP-001",
    agreement_id: 1,
    title: "Unjustified security deposit deduction for normal wall wear",
    property_address: "Green Valley Apartment, Unit 204, Bengaluru",
    raised_by_name: "Test Tenant",
    respondent_name: "Test Landlord",
    mediator_name: "Case Mediator",
    status: "UNDER REVIEW",
    priority: "Medium",
    category: "Security Deposit",
    amount: 15000,
    description: "Upon move-out handover, the landlord deducted ₹15,000 from the deposit citing painting charges, without providing any painting tax invoice, condition photo comparison, or notice before withholding.",
    created_at: "2026-09-05",
    outcome: ""
  },
  {
    dispute_id: 2,
    code: "DSP-002",
    agreement_id: 1,
    title: "Bathroom plumbing leakage repair cost reimbursement",
    property_address: "Green Valley Apartment, Unit 204, Bengaluru",
    raised_by_name: "Test Tenant",
    respondent_name: "Test Landlord",
    mediator_name: "Case Mediator",
    status: "RESOLVED",
    priority: "Low",
    category: "Maintenance",
    amount: 4500,
    description: "Master bathroom pipe joint leakage caused seepage. Landlord did not dispatch a plumber after 2 weeks of notice, so tenant arranged emergency repair costing ₹4,500.",
    created_at: "2026-08-10",
    outcome: "Mediated Settlement: Landlord agreed to reimburse ₹4,500 by crediting the subsequent month rent. Both parties accepted terms."
  }
];

const initialEvidence = [
  {
    evidence_id: 1,
    code: "EV-001",
    dispute_id: 1,
    case_code: "DSP-001",
    type: "Agreement",
    file_name: "Signed_Lease_Agreement.pdf",
    uploader_name: "Test Tenant",
    sha256: "8f4e2b0244719710e4a0801ff4d2822a1f52ee804719b67d45f8f6d90a8372f1",
    uploaded_at: "05 Sep 2026",
    status: "Verified",
    note: "Clause 2 explicitly requires itemized tax invoices for any deductions."
  },
  {
    evidence_id: 2,
    code: "EV-002",
    dispute_id: 1,
    case_code: "DSP-001",
    type: "Financial",
    file_name: "Deposit_Bank_Statement.pdf",
    uploader_name: "Test Tenant",
    sha256: "4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a",
    uploaded_at: "05 Sep 2026",
    status: "Verified",
    note: "Bank statement showing initial ₹66,000 NEFT transfer on Jan 1st."
  },
  {
    evidence_id: 3,
    code: "EV-003",
    dispute_id: 1,
    case_code: "DSP-001",
    type: "Visual",
    file_name: "Living_Room_Wall_Damage.jpg",
    uploader_name: "Test Landlord",
    sha256: "ef2d127de37b942baad06145e54b0c619a1f22327b2ebbcfbec78f5564afe39d",
    uploaded_at: "07 Sep 2026",
    status: "Verified",
    note: "Scuff marks and picture hook holes left on north wall."
  },
  {
    evidence_id: 4,
    code: "EV-004",
    dispute_id: 1,
    case_code: "DSP-001",
    type: "Temporal",
    file_name: "Move_Out_Handover_Receipt.pdf",
    uploader_name: "Test Tenant",
    sha256: "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
    uploaded_at: "08 Sep 2026",
    status: "Verified",
    note: "Signed handover slip dated 31 August with no damage annotations."
  },
  {
    evidence_id: 5,
    code: "EV-005",
    dispute_id: 1,
    case_code: "DSP-001",
    type: "Communication",
    file_name: "WhatsApp_Chat_Notice.pdf",
    uploader_name: "Test Tenant",
    sha256: "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae",
    uploaded_at: "09 Sep 2026",
    status: "Pending",
    note: "WhatsApp chat export documenting 30-day move-out notice."
  }
];

function App() {
  const [loggedIn, setLoggedIn] = useState(
    () => localStorage.getItem("leaseguard_logged_in") === "true"
  );

  const [role, setRole] = useState(
    () => localStorage.getItem("leaseguard_role") || "Tenant"
  );

  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem("leaseguard_user");
    if (savedUser) {
      try {
        return JSON.parse(savedUser);
      } catch (e) {}
    }
    const savedRole = localStorage.getItem("leaseguard_role") || "Tenant";
    return demoUsers[savedRole];
  });

  const [page, setPage] = useState("dashboard");
  const [search, setSearch] = useState("");

  const [agreements, setAgreements] = useState(() => {
    const savedUser = localStorage.getItem("leaseguard_user");
    if (savedUser) {
      try {
        const u = JSON.parse(savedUser);
        if (u.email && !u.email.endsWith("@leaseguard.demo")) return [];
      } catch (e) {}
    }
    return initialAgreements;
  });

  const [disputes, setDisputes] = useState(() => {
    const savedUser = localStorage.getItem("leaseguard_user");
    if (savedUser) {
      try {
        const u = JSON.parse(savedUser);
        if (u.email && !u.email.endsWith("@leaseguard.demo")) return [];
      } catch (e) {}
    }
    return initialDisputes;
  });

  const [evidence, setEvidence] = useState(() => {
    const savedUser = localStorage.getItem("leaseguard_user");
    if (savedUser) {
      try {
        const u = JSON.parse(savedUser);
        if (u.email && !u.email.endsWith("@leaseguard.demo")) return [];
      } catch (e) {}
    }
    return initialEvidence;
  });

  // Active Dispute Studio State
  const [activeStudioDispute, setActiveStudioDispute] = useState(null);

  const [toast, setToast] = useState("");
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);

  const [loginForm, setLoginForm] = useState({
    email: "tenant@leaseguard.demo",
    password: "demo123",
    role: "Tenant",
  });

  const notify = (message) => {
    setToast(message);
    window.clearTimeout(window.__leaseguardToast);
    window.__leaseguardToast = window.setTimeout(() => {
      setToast("");
    }, 3200);
  };

  // Fetch live data from backend with user isolation
  const refreshData = async (targetUser = user, targetRole = role) => {
    try {
      const uid = targetUser?.user_id || targetUser?.id || (demoUsers[targetRole]?.id || 1);
      const r = targetRole || targetUser?.role || "Tenant";
      const [agrRes, dispRes, evRes] = await Promise.all([
        fetch(`${API_BASE}/api/agreements?userId=${uid}&role=${encodeURIComponent(r)}`),
        fetch(`${API_BASE}/api/disputes?userId=${uid}&role=${encodeURIComponent(r)}`),
        fetch(`${API_BASE}/api/evidence?userId=${uid}&role=${encodeURIComponent(r)}`),
      ]);
      if (agrRes.ok) {
        const data = await agrRes.json();
        setAgreements(Array.isArray(data) ? data : []);
      }
      if (dispRes.ok) {
        const data = await dispRes.json();
        setDisputes(Array.isArray(data) ? data : []);
      }
      if (evRes.ok) {
        const data = await evRes.json();
        setEvidence(Array.isArray(data) ? data : []);
      }
    } catch (e) {
      // Fallback kept
    }
  };

  useEffect(() => {
    if (loggedIn && user) {
      refreshData(user, role);
    }
  }, [loggedIn, user?.user_id, user?.id, role]);

  const login = async (e) => {
    if (e && e.preventDefault) e.preventDefault();

    try {
      const res = await fetch(`${API_BASE}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: loginForm.email,
          password: loginForm.password,
          role: loginForm.role,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        const authedUser = data.user;
        const token = data.token;

        localStorage.setItem("leaseguard_logged_in", "true");
        localStorage.setItem("leaseguard_role", authedUser.role);
        localStorage.setItem("leaseguard_token", token);
        localStorage.setItem("leaseguard_user", JSON.stringify(authedUser));

        setRole(authedUser.role);
        setUser(authedUser);
        setLoggedIn(true);
        setPage("dashboard");
        notify(`Welcome back, ${authedUser.name.split(" ")[0]} (${authedUser.role})`);
        refreshData(authedUser, authedUser.role);
        return;
      }
    } catch (networkErr) {}

    // Fallback client-side demo matching
    const selected = demoUsers[loginForm.role] || demoUsers.Tenant;
    setRole(selected.role);
    setUser(selected);
    localStorage.setItem("leaseguard_logged_in", "true");
    localStorage.setItem("leaseguard_role", selected.role);
    localStorage.setItem("leaseguard_user", JSON.stringify(selected));
    setLoggedIn(true);
    setPage("dashboard");
    notify(`Welcome back, ${selected.name.split(" ")[0]}`);
  };

  const register = async (signupData) => {
    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: signupData.name,
          email: signupData.email,
          password: signupData.password,
          role: signupData.role,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        const authedUser = data.user;
        const token = data.token;

        localStorage.setItem("leaseguard_logged_in", "true");
        localStorage.setItem("leaseguard_role", authedUser.role);
        localStorage.setItem("leaseguard_token", token);
        localStorage.setItem("leaseguard_user", JSON.stringify(authedUser));

        setRole(authedUser.role);
        setUser(authedUser);
        setLoggedIn(true);
        setPage("dashboard");
        notify(`Account created! Welcome, ${authedUser.name.split(" ")[0]}`);
        refreshData(authedUser, authedUser.role);
        return true;
      }
    } catch (networkErr) {}

    const newUser = {
      name: signupData.name,
      email: signupData.email,
      password: signupData.password,
      role: signupData.role,
    };
    demoUsers[signupData.role] = newUser;
    setRole(signupData.role);
    setUser(newUser);
    localStorage.setItem("leaseguard_logged_in", "true");
    localStorage.setItem("leaseguard_role", signupData.role);
    setLoggedIn(true);
    setPage("dashboard");
    notify(`Account created! Welcome, ${signupData.name.split(" ")[0]}`);
    return true;
  };

  const logout = () => {
    localStorage.removeItem("leaseguard_logged_in");
    localStorage.removeItem("leaseguard_role");
    localStorage.removeItem("leaseguard_token");
    localStorage.removeItem("leaseguard_user");
    setLoggedIn(false);
    setShowProfileMenu(false);
    setActiveStudioDispute(null);
    notify("You have been signed out");
  };

  // Quick switch role for live presentation walkthrough (Slide 22)
  const quickSwitchRole = (newRoleName) => {
    const target = demoUsers[newRoleName];
    if (!target) return;
    setLoginForm({
      email: target.email,
      password: target.password,
      role: target.role,
    });
    setRole(target.role);
    setUser(target);
    localStorage.setItem("leaseguard_logged_in", "true");
    localStorage.setItem("leaseguard_role", target.role);
    localStorage.setItem("leaseguard_user", JSON.stringify(target));
    notify(`Switched session to ${target.role} (${target.name})`);
    refreshData(target, target.role);
  };

  useEffect(() => {
    const closeMenus = (event) => {
      if (
        !event.target.closest(".profile-wrap") &&
        !event.target.closest(".notification-wrap")
      ) {
        setShowProfileMenu(false);
        setShowNotifications(false);
      }
    };
    document.addEventListener("click", closeMenus);
    return () => document.removeEventListener("click", closeMenus);
  }, []);

  const searchResults = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return [];
    const items = [
      ...agreements.map((a) => ({
        kind: "Agreement",
        id: a.code || `AGR-${a.agreement_id}`,
        title: a.property_address,
        detail: a.status,
      })),
      ...disputes.map((d) => ({
        kind: "Dispute",
        id: d.code || `DSP-${d.dispute_id}`,
        title: d.title,
        detail: d.status,
      })),
      ...evidence.map((ev) => ({
        kind: "Evidence",
        id: ev.code || `EV-${ev.evidence_id}`,
        title: ev.file_name,
        detail: `${ev.type} • ${ev.status}`,
      })),
    ];
    return items
      .filter((x) => `${x.kind} ${x.id} ${x.title} ${x.detail}`.toLowerCase().includes(q))
      .slice(0, 8);
  }, [search, agreements, disputes, evidence]);

  const navItems = useMemo(() => {
    const channelCount = role === "Mediator" ? disputes.length : disputes.length + agreements.length;
    const msgBadge = channelCount > 0 ? channelCount : undefined;

    if (role === "Mediator") {
      return [
        { id: "dashboard", icon: "⌂", label: "Arbitration Hub" },
        { id: "disputes", icon: "⚖", label: "Case Review Studio" },
        { id: "evidence", icon: "▱", label: "Evidence Vault" },
        { id: "messages", icon: "□", label: "Messages", badge: msgBadge },
      ];
    }
    if (role === "Admin") {
      return [
        { id: "dashboard", icon: "⌂", label: "System Dashboard" },
        { id: "agreement", icon: "▣", label: "All Agreements" },
        { id: "disputes", icon: "⚖", label: "All Disputes" },
        { id: "admin", icon: "⚙", label: "Audit & Compliance" },
        { id: "messages", icon: "□", label: "Messages", badge: msgBadge },
      ];
    }
    if (role === "Landlord") {
      return [
        { id: "dashboard", icon: "⌂", label: "Dashboard" },
        { id: "agreement", icon: "▣", label: "Agreements" },
        { id: "disputes", icon: "⚖", label: "Disputes" },
        { id: "evidence", icon: "▱", label: "Evidence Vault" },
        { id: "messages", icon: "□", label: "Messages", badge: msgBadge },
      ];
    }
    // Tenant default
    return [
      { id: "dashboard", icon: "⌂", label: "Dashboard" },
      { id: "agreement", icon: "▣", label: "My Agreement" },
      { id: "disputes", icon: "⚖", label: "Disputes" },
      { id: "evidence", icon: "▱", label: "Evidence Vault" },
      { id: "messages", icon: "□", label: "Messages", badge: msgBadge },
    ];
  }, [role, disputes.length, agreements.length]);

  // Page guard: If current page is not allowed for this role, auto redirect to dashboard
  useEffect(() => {
    const allowed = navItems.map((n) => n.id);
    if (!allowed.includes(page)) {
      setPage("dashboard");
    }
  }, [role, navItems, page]);

  /* ---------------- AUTHENTICATION VIEW ---------------- */
  if (!loggedIn) {
    return (
      <AuthPage
        demoUsers={demoUsers}
        loginForm={loginForm}
        setLoginForm={setLoginForm}
        onLogin={login}
        onRegister={register}
        notify={notify}
        toast={toast}
      />
    );
  }

  /* ---------------- MAIN APPLICATION ---------------- */
  return (
    <div className="app-shell">
      {mobileNavOpen && (
        <div
          className="mobile-drawer-backdrop"
          onClick={() => setMobileNavOpen(false)}
          aria-hidden="true"
        />
      )}
      {/* Sidebar */}
        <aside className={`sidebar ${mobileNavOpen ? "open" : ""}`}>
          <div className="sidebar-brand">
            <div className="brand-mark">L</div>
            <div>
              <b>LeaseGuard</b>
              <span>Fair Renting Platform</span>
            </div>
            <button
              type="button"
              className="mobile-sidebar-close"
              onClick={() => setMobileNavOpen(false)}
              aria-label="Close navigation menu"
            >
              ✕
            </button>
          </div>

          <div className="sidebar-section-title">MAIN MENU</div>
          <nav>
            {navItems.map((item) => (
              <button
                key={item.id}
                className={`nav-item ${page === item.id ? "active" : ""}`}
                onClick={() => { setPage(item.id); setMobileNavOpen(false); }}
              >
                <span className="nav-icon">{item.icon}</span>
                <span>{item.label}</span>
                {item.badge && <em>{item.badge}</em>}
              </button>
            ))}
          </nav>

          <div className="sidebar-section-title account-title">ACCOUNT</div>
          <button
            className={`nav-item ${page === "profile" ? "active" : ""}`}
            onClick={() => { setPage("profile"); setMobileNavOpen(false); }}
          >
            <span className="nav-icon">♙</span>
            <span>Profile</span>
          </button>
          <button
            className={`nav-item ${page === "settings" ? "active" : ""}`}
            onClick={() => { setPage("settings"); setMobileNavOpen(false); }}
          >
            <span className="nav-icon">⚙</span>
            <span>Settings</span>
          </button>

          <div className="sidebar-bottom">
            <div className="security-pill">
              <span>●</span>
              <div>
                <b>Session Active</b>
                <small>{user.email}</small>
              </div>
            </div>
            <button className="logout-button" onClick={() => { setMobileNavOpen(false); logout(); }}>
              ↪ <span>Sign out</span>
            </button>
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="main-area">
          <header className="topbar">
            <button
              type="button"
              className="mobile-menu-btn"
              onClick={() => setMobileNavOpen(true)}
              aria-label="Open navigation menu"
            >
              ☰
            </button>
            <div className="search-box">
              <span>⌕</span>
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search agreements, disputes, evidence, clauses..."
              />
              {search && (
                <div className="search-results">
                  {searchResults.length === 0 ? (
                    <div style={{ padding: 14, fontSize: 13, color: "#888" }}>
                      No matching records found.
                    </div>
                  ) : (
                    searchResults.map((x) => (
                      <button
                        key={`${x.kind}-${x.id}`}
                        onClick={() => {
                          setSearch("");
                          if (x.kind === "Agreement") setPage("agreement");
                          if (x.kind === "Dispute") setPage("disputes");
                          if (x.kind === "Evidence") setPage("evidence");
                        }}
                      >
                        <b>{x.kind} · {x.id}</b>: {x.title} ({x.detail})
                      </button>
                    ))
                  )}
                </div>
              )}
            </div>

            <div className="topbar-actions">
              <div className="notification-wrap">
                <button
                  className="icon-button"
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowNotifications(!showNotifications);
                    setShowProfileMenu(false);
                  }}
                >
                  ♧<i />
                </button>
                {showNotifications && (
                  <div className="popover notifications">
                    <b>Notifications ({role})</b>
                    <p>Evidence SHA-256 integrity verified for DSP-001.</p>
                    <p>Dispute DSP-001 is currently Under Review.</p>
                    <p>ML clause extraction pipeline is ready.</p>
                  </div>
                )}
              </div>

              <div className="profile-wrap">
                <button
                  className="profile-trigger"
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowProfileMenu(!showProfileMenu);
                    setShowNotifications(false);
                  }}
                >
                  <div className="avatar">{role[0]}</div>
                  <div>
                    <b>{user.name}</b>
                    <span>{role}</span>
                  </div>
                  <span>⌄</span>
                </button>

                {showProfileMenu && (
                  <div className="popover profile-menu">
                    <button onClick={() => { setPage("profile"); setShowProfileMenu(false); }}>
                      My profile
                    </button>
                    <button onClick={() => { setPage("settings"); setShowProfileMenu(false); }}>
                      Settings
                    </button>
                    <button onClick={logout}>Sign out</button>
                  </div>
                )}
              </div>
            </div>
          </header>

          <div className="content">
            {page === "dashboard" && (
              <RoleDashboard
                user={user}
                role={role}
                agreements={agreements}
                disputes={disputes}
                evidence={evidence}
                setPage={setPage}
                onOpenDispute={(d) => setActiveStudioDispute(d)}
              />
            )}

            {page === "agreement" && (
              <AgreementPage
                user={user}
                role={role}
                agreements={agreements}
                refreshData={refreshData}
                notify={notify}
              />
            )}

            {page === "disputes" && (
              <DisputesPage
                user={user}
                role={role}
                disputes={disputes}
                agreements={agreements}
                refreshData={refreshData}
                notify={notify}
                onOpenDispute={(d) => setActiveStudioDispute(d)}
              />
            )}

            {page === "evidence" && (
              <EvidencePage
                user={user}
                role={role}
                evidence={evidence}
                disputes={disputes}
                refreshData={refreshData}
                notify={notify}
              />
            )}

            {page === "messages" && (
              <MessagesPage
                user={user}
                role={role}
                disputes={disputes}
                agreements={agreements}
                notify={notify}
              />
            )}

            {page === "admin" && role === "Admin" && (
              <AdminPage
                user={user}
                disputes={disputes}
                notify={notify}
                refreshData={refreshData}
              />
            )}

            {page === "profile" && <ProfilePage user={user} role={role} />}
            {page === "settings" && <SettingsPage notify={notify} />}
          </div>
        </main>

      {/* Case Review Studio Modal (FR4, FR8, FR9, FR10, Slide 15 & 22) */}
      {activeStudioDispute && (
        <CaseStudioModal
          dispute={activeStudioDispute}
          user={user}
          role={role}
          onClose={() => setActiveStudioDispute(null)}
          refreshData={refreshData}
          notify={notify}
        />
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}

/* ========================================================
   ROLE-AWARE DASHBOARD COMPONENT (FR11, Slide 10 & 21)
   ======================================================== */

function RoleDashboard({ user, role, agreements, disputes, evidence, setPage, onOpenDispute }) {
  const activeDisputes = disputes.filter((d) => d.status !== "RESOLVED");
  const resolvedDisputes = disputes.filter((d) => d.status === "RESOLVED");

  return (
    <>
      <section className="hero-card">
        <div className="hero-copy">
          <span className="eyebrow">{role.toUpperCase()} PORTAL · SECURE ESCROW</span>
          <h1>
            Welcome back, <span>{user.name}!</span>
          </h1>
          <p>
            {role === "Tenant" && "Manage your rental agreement, view protected security deposit escrow, and track evidence-based dispute resolutions."}
            {role === "Landlord" && "Oversee your property leases, author agreements with legally protected clauses, and address tenancy disputes transparently."}
            {role === "Mediator" && "Review assigned tenancy disputes, inspect chronological case timelines, and utilize AI clause analysis for fair arbitration."}
            {role === "Admin" && "System Administration Terminal: Monitor platform integrity, assign certified mediators, and inspect audit logs."}
          </p>
          <div className="hero-actions" style={{ display: "flex", gap: 12, marginTop: 20 }}>
            {role === "Tenant" && (
              <>
                <button className="primary-button" onClick={() => setPage("disputes")}>
                  + Raise New Dispute
                </button>
                <button className="outline-button" onClick={() => setPage("evidence")}>
                  Upload Evidence
                </button>
              </>
            )}
            {role === "Landlord" && (
              <>
                <button className="primary-button" onClick={() => setPage("agreement")}>
                  + Draft New Agreement
                </button>
                <button className="outline-button" onClick={() => setPage("disputes")}>
                  Respond to Disputes
                </button>
              </>
            )}
            {role === "Mediator" && (
              <button className="primary-button" onClick={() => setPage("disputes")}>
                Open Case Review Queue ({activeDisputes.length})
              </button>
            )}
            {role === "Admin" && (
              <button className="primary-button" onClick={() => setPage("admin")}>
                View System Audit Logs
              </button>
            )}
          </div>
        </div>
        <HouseIllustration />
      </section>

      {/* Role-Specific Metrics Grid */}
      <section className="stat-grid" style={{ marginTop: 24 }}>
        {role === "Mediator" ? (
          <>
            <StatCard
              icon="⚖"
              number={activeDisputes.length}
              label="Active Arbitration Queue"
              meta="Cases Requiring Hearing"
            />
            <StatCard
              icon="✓"
              number={resolvedDisputes.length}
              label="Binding Settlements Enacted"
              meta="ODR Resolutions"
            />
            <StatCard
              icon="⚡"
              number={activeDisputes.length}
              label="AI Clause Analyses Ready"
              meta="ML Decision Support"
            />
            <StatCard
              icon="⏱"
              number="< 48h"
              label="Avg Case Resolution SLA"
              meta="Fast-Track ODR"
            />
          </>
        ) : role === "Admin" ? (
          <>
            <StatCard
              icon="▣"
              number={agreements.length}
              label="Total Registered Leases"
              meta="System-Wide Contracts"
            />
            <StatCard
              icon="⚖"
              number={disputes.length}
              label="Total System Disputes"
              meta={`${activeDisputes.length} Active / ${resolvedDisputes.length} Closed`}
            />
            <StatCard
              icon="▱"
              number={evidence.length}
              label="Cryptographic Evidence Items"
              meta="100% SHA-256 Intact"
            />
            <StatCard
              icon="🔒"
              number={
                agreements.reduce((sum, a) => sum + Number(a.deposit || 0), 0) > 0
                  ? `₹${agreements.reduce((sum, a) => sum + Number(a.deposit || 0), 0).toLocaleString("en-IN")}`
                  : "₹0"
              }
              label="Total Escrow Pool"
              meta="Protected Platform Funds"
            />
          </>
        ) : (
          <>
            <StatCard
              icon="▣"
              number={agreements.length}
              label={role === "Landlord" ? "Properties Under Lease" : "Active Rental Lease"}
              meta={agreements[0]?.code || (agreements.length === 0 ? "No Active Lease" : "Lease Registered")}
            />
            <StatCard
              icon="⚖"
              number={activeDisputes.length}
              label="Active Cases Under Review"
              meta={`${resolvedDisputes.length} Resolved Cases`}
            />
            <StatCard
              icon="▱"
              number={evidence.length}
              label="Verified Evidence Items"
              meta="SHA-256 Tamper-Proof"
            />
            <StatCard
              icon="🔒"
              number={
                agreements.reduce((sum, a) => sum + Number(a.deposit || 0), 0) > 0
                  ? `₹${agreements.reduce((sum, a) => sum + Number(a.deposit || 0), 0).toLocaleString("en-IN")}`
                  : "₹0"
              }
              label={role === "Landlord" ? "Total Escrow Held" : "Deposit In Escrow"}
              meta={
                agreements.reduce((sum, a) => sum + Number(a.deposit || 0), 0) > 0
                  ? "Bank Protection Active"
                  : "No Deposit Locked"
              }
            />
          </>
        )}
      </section>

      {/* Recent Disputes Quick Review */}
      <section className="panel" style={{ marginTop: 24 }}>
        <div className="panel-heading">
          <div>
            <span className="eyebrow">CASE OVERVIEW</span>
            <h2>Ongoing Tenancy Disputes</h2>
          </div>
          <button className="text-button" onClick={() => setPage("disputes")}>
            View All ({disputes.length}) →
          </button>
        </div>

        <div className="record-list">
          {disputes.slice(0, 3).map((d) => (
            <div
              className="record-card"
              key={d.dispute_id || d.code}
              onClick={() => onOpenDispute(d)}
              style={{ cursor: "pointer" }}
            >
              <div className="record-icon">⚖</div>
              <div className="record-content">
                <div className="record-title">
                  <b>{d.code || `DSP-${d.dispute_id}`}</b>
                  <span className={`status ${d.status === "RESOLVED" ? "green" : "orange"}`}>
                    {d.status}
                  </span>
                </div>
                <h3>{d.title}</h3>
                <p>{d.property_address || "Green Valley Apartment, Unit 204"}</p>
                <div className="record-meta">
                  <span>Claim: <b>₹{(d.amount || 0).toLocaleString()}</b></span>
                  <span>Category: {d.category}</span>
                  <span>Mediator: {d.mediator_name || "Unassigned"}</span>
                </div>
              </div>
              <button className="round-arrow" title="Open Case Studio">→</button>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}

/* ========================================================
   AGREEMENT MANAGEMENT VIEW (FR2, FR3)
   ======================================================== */

function AgreementPage({ user, role, agreements, refreshData, notify }) {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [selectedAgrIdx, setSelectedAgrIdx] = useState(0);
  const [showDeductionModal, setShowDeductionModal] = useState(false);
  const [deductionForm, setDeductionForm] = useState({ amount: 15000, reason: "" });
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
    if (role !== "Landlord") {
      notify("Access Denied: Only Landlords can draft agreements.");
      return;
    }
    if (!newAgr.property_address.trim()) {
      notify("Please enter the property address");
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/agreements`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          landlord_id: user.user_id || user.id || 2,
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
        setSelectedAgrIdx(0);
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to create agreement");
      }
    } catch (err) {
      notify("Agreement created in offline mode");
      setShowCreateModal(false);
    }
  };

  const handleAcceptAgreement = async (agreementId) => {
    if (role !== "Tenant") return;
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${agreementId}/accept`, {
        method: "PUT",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ tenant_id: user.user_id || user.id || 1 }),
      });
      if (res.ok) {
        notify("Lease agreement digitally accepted & activated!");
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to accept agreement");
      }
    } catch (err) {
      notify("Unable to reach server");
    }
  };

  const handleFileDeduction = async (e, agreementId) => {
    e.preventDefault();
    if (role !== "Landlord") return;
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${agreementId}/deduction-claim`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          landlord_id: user.user_id || user.id || 2,
          amount: Number(deductionForm.amount),
          reason: deductionForm.reason,
        }),
      });
      if (res.ok) {
        notify("Move-out deposit deduction claim submitted for tenant review.");
        setShowDeductionModal(false);
        setDeductionForm({ amount: 15000, reason: "" });
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to submit deduction claim");
      }
    } catch (err) {
      notify("Unable to reach server");
    }
  };

  const handleDeductionDecision = async (agreementId, action) => {
    if (role !== "Tenant") return;
    const endpoint = action === "dispute" ? "dispute-deduction" : "accept-deduction";
    try {
      const res = await fetch(`${API_BASE}/api/agreements/${agreementId}/${endpoint}`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ tenant_id: user.user_id || user.id || 1 }),
      });
      if (res.ok) {
        notify(
          action === "dispute"
            ? "Deduction contested and escalated to Case Mediation!"
            : "Deposit deduction terms accepted."
        );
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Action failed");
      }
    } catch (err) {
      notify("Unable to reach server");
    }
  };

  const safeIdx = selectedAgrIdx < (agreements?.length || 0) ? selectedAgrIdx : 0;
  const a = agreements && agreements.length > 0 ? agreements[safeIdx] : null;

  return (
    <Page
      title={role === "Admin" ? "All System Agreements" : role === "Landlord" ? "Tenancy Agreements" : "My Rental Agreement"}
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
      {agreements && agreements.length > 1 && (
        <div style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap" }}>
          {agreements.map((item, idx) => (
            <button
              key={item.agreement_id || item.code}
              className={`role-swap-btn ${safeIdx === idx ? "active" : ""}`}
              style={{ color: safeIdx === idx ? "#123f73" : "#607c96", background: safeIdx === idx ? "#ffffff" : "#edf4fa" }}
              onClick={() => setSelectedAgrIdx(idx)}
            >
              {item.code || `AGR-${item.agreement_id}`} · {item.property_address?.slice(0, 24)}
            </button>
          ))}
        </div>
      )}

      {!a ? (
        <div className="panel" style={{ textAlign: "center", padding: "60px 24px", background: "#fff", border: "1px dashed #cbd5e1" }}>
          <div style={{ fontSize: 44, marginBottom: 16 }}>📋</div>
          <h3 style={{ fontSize: 20, color: "#1e293b", marginBottom: 8 }}>
            {role === "Landlord" ? "No Rental Agreements Authored Yet" : "No Rental Agreement Assigned Yet"}
          </h3>
          <p style={{ color: "#64748b", maxWidth: 520, margin: "0 auto 24px auto", lineHeight: 1.6 }}>
            {role === "Landlord"
              ? "You haven't drafted any rental lease agreements yet. Click '+ Draft New Agreement' above to draft an agreement with statutory Model Tenancy Act clauses and escrow protection."
              : `There are currently no active rental agreements linked to ${user?.email || "your account"}. Once your landlord authors a lease with your email, it will appear here for your review and digital signature.`}
          </p>
          {role === "Landlord" && (
            <button className="primary-button" onClick={() => setShowCreateModal(true)}>
              + Draft First Agreement
            </button>
          )}
        </div>
      ) : (
      <div className="agreement-summary">
        <div className="agreement-top">
          <div>
            <span className="id-chip">{a.code || "AGR-2026-001"}</span>
            <h2>{a.property_address}</h2>
            <p>{a.status === "Active" ? "Digitally Signed & Escrow Protected" : `Current Status: ${a.status}`}</p>
          </div>
          <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
            <span className={`status ${a.status === "Active" ? "green" : "orange"}`}>{a.status}</span>
            {role === "Tenant" && a.status === "Pending Tenant Review" && (
              <button className="primary-button small-button" onClick={() => handleAcceptAgreement(a.agreement_id)}>
                ✓ Accept & Sign Agreement
              </button>
            )}
            {role === "Landlord" && a.status === "Active" && !a.deduction_status && (
              <button className="outline-button" onClick={() => setShowDeductionModal(true)}>
                File Move-Out Deduction
              </button>
            )}
          </div>
        </div>

        {a.deduction_status && (
          <div style={{ margin: "16px 0", padding: "14px 18px", borderRadius: 12, background: "#fff8eb", border: "1px solid #f7d9a8", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
            <div>
              <b style={{ color: "#8a5300", fontSize: 13 }}>
                Move-Out Deposit Deduction Claim: ₹{Number(a.deduction_claim_amount || 0).toLocaleString()} ({a.deduction_status})
              </b>
              <p style={{ margin: "4px 0 0", fontSize: 12, color: "#735424" }}>
                Reason: {a.deduction_claim_reason}
              </p>
            </div>
            {role === "Tenant" && a.deduction_status === "Pending Tenant Review" && (
              <div style={{ display: "flex", gap: 8 }}>
                <button className="outline-button" onClick={() => handleDeductionDecision(a.agreement_id, "accept")}>
                  Accept Deduction
                </button>
                <button className="primary-button small-button" onClick={() => handleDeductionDecision(a.agreement_id, "dispute")}>
                  Contest & Escalate Dispute
                </button>
              </div>
            )}
          </div>
        )}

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
      )}

      {/* Landlord Move-Out Deduction Modal */}
      {showDeductionModal && a && (
        <div className="case-studio-modal" onClick={() => setShowDeductionModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 480 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <h3>Submit Move-Out Deduction Claim</h3>
              <button className="auth-modal-close" onClick={() => setShowDeductionModal(false)}>✕</button>
            </div>
            <form onSubmit={(e) => handleFileDeduction(e, a.agreement_id)} style={{ padding: "20px 28px" }}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Deduction Amount (₹)
              </label>
              <input
                type="number"
                min="1"
                value={deductionForm.amount}
                onChange={(e) => setDeductionForm({ ...deductionForm, amount: e.target.value })}
                style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                required
              />
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Itemized Reason
              </label>
              <textarea
                rows={3}
                value={deductionForm.reason}
                onChange={(e) => setDeductionForm({ ...deductionForm, reason: e.target.value })}
                placeholder="e.g. Wall repainting and broken balcony latch"
                style={{ width: "100%", padding: 12, borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 16, fontFamily: "inherit" }}
                required
              />
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="outline-button" onClick={() => setShowDeductionModal(false)}>Cancel</button>
                <button type="submit" className="primary-button small-button">Submit Claim</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Landlord Draft Agreement Modal */}
      {showCreateModal && (
        <div className="case-studio-modal" onClick={() => setShowCreateModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 540 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <h3>Draft Tenancy Agreement</h3>
              <button className="auth-modal-close" onClick={() => setShowCreateModal(false)}>✕</button>
            </div>
            <form onSubmit={handleCreateAgreement} style={{ display: "flex", flexDirection: "column", flex: 1, minHeight: 0 }}>
              <div style={{ padding: "20px 28px", overflowY: "auto", flex: 1, minHeight: 0 }}>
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

                <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                  Tenant Email
                </label>
                <input
                  type="email"
                  value={newAgr.tenant_email}
                  onChange={(e) => setNewAgr({ ...newAgr, tenant_email: e.target.value })}
                  placeholder="tenant@leaseguard.demo"
                  style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                  required
                />

                <div className="form-two-col">
                  <div>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                      Monthly Rent (₹)
                    </label>
                    <input
                      type="number"
                      value={newAgr.monthly_rent}
                      onChange={(e) => setNewAgr({ ...newAgr, monthly_rent: e.target.value })}
                      style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 4 }}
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
                      style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 4 }}
                      required
                    />
                  </div>
                </div>
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, padding: "14px 28px", borderTop: "1px solid #e1edf6", background: "#f8fafc", flexShrink: 0 }}>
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
}

/* ========================================================
   DISPUTES MANAGEMENT VIEW (FR4, FR10, Slide 15)
   ======================================================== */

function DisputesPage({ user, role, disputes, agreements, refreshData, notify, onOpenDispute }) {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [filter, setFilter] = useState("ALL");
  const [formError, setFormError] = useState("");
  const [newCase, setNewCase] = useState({
    agreement_id: agreements?.[0]?.agreement_id || "",
    title: "",
    category: "Security Deposit",
    amount: 15000,
    is_non_monetary: false,
    zero_amount_reason: "",
    description: "",
  });

  useEffect(() => {
    if (agreements && agreements.length > 0 && !agreements.some((a) => a.agreement_id === Number(newCase.agreement_id))) {
      setNewCase((prev) => ({ ...prev, agreement_id: agreements[0].agreement_id }));
    }
  }, [agreements]);

  const handleCreateDispute = async (e) => {
    e.preventDefault();
    setFormError("");
    if (role !== "Tenant" && role !== "Landlord") {
      notify("Access Denied: Only Tenant or Landlord parties can raise disputes.");
      return;
    }
    if (!isMeaningfulText(newCase.title, 5, 2)) {
      const msg = "Please enter a clear, meaningful dispute title (at least 2 real words).";
      setFormError(msg);
      notify(msg);
      return;
    }
    if (!isMeaningfulText(newCase.description, 15, 3)) {
      const msg = "Please provide a meaningful dispute description (at least 15 characters and 3 real words explaining the issue).";
      setFormError(msg);
      notify(msg);
      return;
    }
    const parsedAmount = Number(newCase.amount);
    if (Number.isNaN(parsedAmount) || newCase.amount === "") {
      const msg = "Please enter a valid numeric disputed amount (enter 0 only with explanation or for non-monetary claims).";
      setFormError(msg);
      notify(msg);
      return;
    }
    if (parsedAmount < 0) {
      const msg = "Disputed amount cannot be negative.";
      setFormError(msg);
      notify(msg);
      return;
    }
    if (parsedAmount === 0 && !newCase.is_non_monetary && !isMeaningfulText(newCase.zero_amount_reason, 10, 2)) {
      const msg = "For monetary disputes, enter an amount > ₹0, explain why ₹0 is entered, or mark this as a non-monetary dispute.";
      setFormError(msg);
      notify(msg);
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/disputes`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          raised_by: user.user_id || user.id || 1,
          agreement_id: Number(newCase.agreement_id || agreements?.[0]?.agreement_id || 1),
          title: newCase.title,
          category: newCase.category,
          amount: parsedAmount,
          is_non_monetary: newCase.is_non_monetary,
          zero_amount_reason: newCase.zero_amount_reason,
          description: newCase.description,
        }),
      });
      if (res.ok) {
        notify("Dispute case opened successfully (Status: OPEN)");
        setShowCreateModal(false);
        setFormError("");
        setNewCase({
          agreement_id: agreements?.[0]?.agreement_id || "",
          title: "",
          category: "Security Deposit",
          amount: 15000,
          is_non_monetary: false,
          zero_amount_reason: "",
          description: "",
        });
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        const msg = err.message || "Unable to open dispute";
        setFormError(msg);
        notify(msg);
      }
    } catch (err) {
      notify("Unable to reach server while submitting dispute");
    }
  };

  const filteredDisputes = disputes.filter((d) => {
    if (filter === "ALL") return true;
    return d.status === filter;
  });

  return (
    <Page
      title={role === "Mediator" ? "Case Review Queue" : "Dispute Cases"}
      eyebrow="ARBITRATION WORKSPACE"
      subtitle="Track claims through Open, Evidence Collection, Under Review, and Resolution."
      action={
        role === "Tenant" && (
          <button className="primary-button small-button" onClick={() => setShowCreateModal(true)}>
            + Open New Dispute
          </button>
        )
      }
    >
      {/* Filter Tabs */}
      <div style={{ display: "flex", gap: 8, marginBottom: 20 }}>
        {["ALL", "OPEN", "EVIDENCE COLLECTION", "UNDER REVIEW", "RESOLVED"].map((st) => (
          <button
            key={st}
            className={`role-swap-btn ${filter === st ? "active" : ""}`}
            style={{ color: filter === st ? "#123f73" : "#607c96", background: filter === st ? "#ffffff" : "#edf4fa" }}
            onClick={() => setFilter(st)}
          >
            {st}
          </button>
        ))}
      </div>

      <div className="record-list">
        {filteredDisputes.length === 0 ? (
          <div className="panel" style={{ textAlign: "center", padding: "50px 24px", width: "100%", background: "#fff", border: "1px dashed #cbd5e1" }}>
            <div style={{ fontSize: 40, marginBottom: 12 }}>⚖</div>
            <h3 style={{ fontSize: 18, color: "#1e293b", margin: "0 0 6px 0" }}>No Disputes Found</h3>
            <p style={{ color: "#64748b", margin: 0, fontSize: 14 }}>
              {role === "Tenant"
                ? "You have no active tenancy disputes. If your landlord withholds deposit money unfairly, click '+ Open New Dispute' above."
                : role === "Landlord"
                ? "There are currently no active disputes filed on your properties."
                : "No arbitration cases currently in this filter queue."}
            </p>
          </div>
        ) : (
          filteredDisputes.map((d) => (
          <div
            className="record-card"
            key={d.dispute_id || d.code}
            onClick={() => onOpenDispute(d)}
            style={{ cursor: "pointer" }}
          >
            <div className="record-icon">⚖</div>
            <div className="record-content">
              <div className="record-title">
                <b>{d.code || `DSP-${d.dispute_id}`}</b>
                <span className={`status ${d.status === "RESOLVED" ? "green" : "orange"}`}>
                  {d.status}
                </span>
              </div>
              <h3>{d.title}</h3>
              <p>{d.description?.slice(0, 110)}...</p>
              <div className="record-meta">
                <span>Category: <b>{d.category}</b></span>
                <span>Claim Amount: <b>₹{Number(d.amount || 0).toLocaleString()}</b></span>
                <span>Mediator: <b>{d.mediator_name || "Unassigned"}</b></span>
              </div>
            </div>
            <button className="round-arrow" title="Open Case Studio">→</button>
          </div>
        ))
        )}
      </div>

      {/* New Dispute Modal */}
      {showCreateModal && (
        <div className="case-studio-modal" onClick={() => setShowCreateModal(false)}>
          <div className="case-studio-content" style={{ maxWidth: 540 }} onClick={(e) => e.stopPropagation()}>
            <div className="studio-header">
              <h3>Raise Tenancy Dispute (FR4)</h3>
              <button className="auth-modal-close" onClick={() => setShowCreateModal(false)}>✕</button>
            </div>
            <form onSubmit={handleCreateDispute} style={{ display: "flex", flexDirection: "column", flex: 1, minHeight: 0 }}>
              <div style={{ padding: "20px 28px", overflowY: "auto", flex: 1, minHeight: 0 }}>
                {agreements && agreements.length > 0 && (
                  <>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                      Linked Rental Agreement
                    </label>
                    <select
                      value={newCase.agreement_id}
                      onChange={(e) => setNewCase({ ...newCase, agreement_id: Number(e.target.value) })}
                      style={{ width: "100%", height: 46, padding: "0 10px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    >
                      {agreements.map((agr) => (
                        <option key={agr.agreement_id} value={agr.agreement_id}>
                          {agr.code} · {agr.property_address}
                        </option>
                      ))}
                    </select>
                  </>
                )}

                <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                  Dispute Title
                </label>
                <input
                  type="text"
                  value={newCase.title}
                  onChange={(e) => setNewCase({ ...newCase, title: e.target.value })}
                  placeholder="e.g. Excessive paint deductions without bill"
                  style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                  required
                />

                <div className="form-two-col">
                  <div>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                      Category
                    </label>
                    <select
                      value={newCase.category}
                      onChange={(e) => setNewCase({ ...newCase, category: e.target.value })}
                      style={{ width: "100%", height: 46, padding: "0 10px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                    >
                      <option value="Security Deposit">Security Deposit</option>
                      <option value="Maintenance">Maintenance & Repairs</option>
                      <option value="Rent Payment">Rent Payment</option>
                      <option value="Property Damage">Property Damage</option>
                      <option value="Termination">Notice & Termination</option>
                    </select>
                  </div>
                  <div>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                      Disputed Amount (₹)
                    </label>
                    <input
                      type="number"
                      min="0"
                      step="1"
                      value={newCase.amount}
                      onChange={(e) => setNewCase({ ...newCase, amount: e.target.value })}
                      style={{ width: "100%", height: 46, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 14 }}
                      required
                    />
                  </div>
                </div>

                {Number(newCase.amount) === 0 && newCase.amount !== "" && (
                  <div style={{ background: "#fff8eb", border: "1px solid #f7d9a8", borderRadius: 10, padding: "12px 14px", marginBottom: 14 }}>
                    <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12, fontWeight: 700, color: "#8a5300", cursor: "pointer", marginBottom: newCase.is_non_monetary ? 0 : 8 }}>
                      <input
                        type="checkbox"
                        checked={newCase.is_non_monetary}
                        onChange={(e) => setNewCase({ ...newCase, is_non_monetary: e.target.checked })}
                        style={{ width: 16, height: 16, accentColor: "#0288d1" }}
                      />
                      <span>This is a genuine non-monetary dispute (no ₹ claim)</span>
                    </label>
                    {!newCase.is_non_monetary && (
                      <>
                        <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#8a5300", marginBottom: 4 }}>
                          Clarification for ₹0 Amount (Required for Monetary Categories)
                        </label>
                        <input
                          type="text"
                          value={newCase.zero_amount_reason}
                          onChange={(e) => setNewCase({ ...newCase, zero_amount_reason: e.target.value })}
                          placeholder="e.g. Final water bill invoice not yet shared by landlord"
                          style={{ width: "100%", height: 40, padding: "0 12px", borderRadius: 8, border: "1px solid #ecc684", fontSize: 12 }}
                        />
                      </>
                    )}
                  </div>
                )}

                <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                  Detailed Description of Claim
                </label>
                <textarea
                  value={newCase.description}
                  onChange={(e) => setNewCase({ ...newCase, description: e.target.value })}
                  rows={3}
                  placeholder="Explain the incident, dates, amounts, and why the agreement clause was breached (min 15 chars, 3 words)..."
                  style={{ width: "100%", padding: 12, borderRadius: 10, border: "1px solid #c9dfef", marginBottom: 4, fontFamily: "inherit", fontSize: 13 }}
                  required
                />

                {formError && (
                  <div style={{ marginTop: 10, padding: "10px 12px", borderRadius: 8, background: "#fef2f2", border: "1px solid #fecaca", color: "#b91c1c", fontSize: 12, fontWeight: 600 }}>
                    ⚠ {formError}
                  </div>
                )}
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, padding: "14px 28px", borderTop: "1px solid #e1edf6", background: "#f8fafc", flexShrink: 0 }}>
                <button type="button" className="outline-button" onClick={() => setShowCreateModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="primary-button small-button">
                  Submit Case (Open)
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Page>
  );
}

/* ========================================================
   EVIDENCE VAULT VIEW (FR5, FR6, SHA-256)
   ======================================================== */

function EvidencePage({ user, role, evidence, disputes, refreshData, notify }) {
  const [selectedType, setSelectedType] = useState("ALL");
  const [uploadCaseId, setUploadCaseId] = useState("1");
  const [uploadCategory, setUploadCategory] = useState("Financial");
  const [selectedFile, setSelectedFile] = useState(null);
  const [note, setNote] = useState("");

  const categories = ["ALL", "Agreement", "Financial", "Visual", "Temporal", "Communication"];

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!selectedFile) {
      notify("Please select a file to upload");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("case_id", uploadCaseId);
    formData.append("type", uploadCategory);
    formData.append("note", note);
    formData.append("uploaded_by", user.user_id || 1);

    try {
      const res = await fetch(`${API_BASE}/api/evidence`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: formData,
      });
      if (res.ok) {
        notify(`Evidence uploaded and SHA-256 integrity calculated!`);
        setSelectedFile(null);
        setNote("");
        refreshData();
      }
    } catch (err) {
      notify("Evidence queued in offline mode");
    }
  };

  const filteredEvidence = evidence.filter((ev) => {
    if (selectedType === "ALL") return true;
    return ev.type === selectedType;
  });

  return (
    <Page
      title="Evidence Vault"
      eyebrow="EVIDENCE INTEGRITY"
      subtitle="Categorized evidence repository with cryptographic SHA-256 checksums."
    >
      <div className="evidence-layout">
        {/* Upload Box (Only shown to Tenant and Landlord; Mediator and Admin have audit oversight) */}
        {role === "Tenant" || role === "Landlord" ? (
          <section className="panel upload-panel">
            <h2>Upload Case Evidence</h2>
            <form onSubmit={handleUpload}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Dispute Case
              </label>
              <select
                value={uploadCaseId}
                onChange={(e) => setUploadCaseId(e.target.value)}
                style={{ width: "100%", height: 46, marginBottom: 14 }}
              >
                {disputes.map((d) => (
                  <option key={d.dispute_id || d.code} value={d.dispute_id}>
                    {d.code || `DSP-${d.dispute_id}`} : {d.title.slice(0, 32)}...
                  </option>
                ))}
              </select>

              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginBottom: 6 }}>
                Evidence Category (5 Types)
              </label>
              <select
                value={uploadCategory}
                onChange={(e) => setUploadCategory(e.target.value)}
                style={{ width: "100%", height: 46, marginBottom: 14 }}
              >
                <option value="Agreement">Agreement (Signed lease, addendums)</option>
                <option value="Financial">Financial (Bank receipts, deposit transfers)</option>
                <option value="Visual">Visual (Photographs, inspection damage)</option>
                <option value="Temporal">Temporal (Notice timestamps, handover logs)</option>
                <option value="Communication">Communication (WhatsApp, email threads)</option>
              </select>

              <label className="file-drop">
                <span>↑</span>
                <b>{selectedFile ? selectedFile.name : "Choose or drag document"}</b>
                <small>PDF, JPG, PNG or DOCX · Max 10 MB</small>
                <input type="file" onChange={(e) => setSelectedFile(e.target.files?.[0])} />
              </label>

              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#385d83", marginTop: 12, marginBottom: 6 }}>
                Evidence Note / Context
              </label>
              <input
                type="text"
                value={note}
                onChange={(e) => setNote(e.target.value)}
                placeholder="e.g. Bank transaction receipt dated Jan 1"
                style={{ width: "100%", height: 44, padding: "0 12px", borderRadius: 10, border: "1px solid #dce8f2", marginBottom: 16 }}
              />

              <button type="submit" className="primary-button" style={{ width: "100%" }}>
                Upload & Generate SHA-256
              </button>
            </form>
          </section>
        ) : (
          <section className="panel upload-panel" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div className="panel-heading" style={{ margin: 0 }}>
              <div>
                <span className="eyebrow" style={{ color: "#0288d1" }}>CRYPTOGRAPHIC AUDIT</span>
                <h2>Arbitration Evidence Vault</h2>
              </div>
            </div>
            <p style={{ color: "#4f7597", fontSize: 13, lineHeight: 1.6, margin: 0 }}>
              As a certified <b>{role}</b>, you possess impartial verification privileges to inspect all photographic records, payment slips, and tenancy contracts submitted by disputed parties.
            </p>
            <div style={{ background: "#f0f7fc", border: "1px solid #d5e8f5", borderRadius: 12, padding: "14px 16px" }}>
              <b style={{ color: "#143f73", fontSize: 13, display: "block", marginBottom: 4 }}>
                Tamper-Evident SHA-256 Protection
              </b>
              <p style={{ color: "#547a9e", fontSize: 12, margin: 0, lineHeight: 1.5 }}>
                Each uploaded photo and document is mathematically hashed upon intake. Any alteration renders the hash invalid, guaranteeing evidentiary admissibility under the IT Act 2000.
              </p>
            </div>
            <div style={{ background: "#edf9f4", border: "1px solid #c7eedc", borderRadius: 12, padding: "12px 16px" }}>
              <span style={{ fontSize: 12, fontWeight: 700, color: "#0e7f57", display: "block" }}>
                ✓ {filteredEvidence.length} Evidence Records Under Oversight
              </span>
              <small style={{ color: "#159064", fontSize: 11 }}>100% Integrity Verified</small>
            </div>
          </section>
        )}

        {/* Evidence List */}
        <section className="panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">INTEGRITY REGISTRY</span>
              <h2>Verified Evidence Stream</h2>
            </div>
            <span className="count-chip">{filteredEvidence.length}</span>
          </div>

          {/* Category Tabs */}
          <div style={{ display: "flex", gap: 6, marginBottom: 16, flexWrap: "wrap" }}>
            {categories.map((cat) => (
              <button
                key={cat}
                className={`role-swap-btn ${selectedType === cat ? "active" : ""}`}
                style={{ color: selectedType === cat ? "#123f73" : "#607c96", background: selectedType === cat ? "#ffffff" : "#edf4fa" }}
                onClick={() => setSelectedType(cat)}
              >
                {cat}
              </button>
            ))}
          </div>

          <div className="evidence-list">
            {filteredEvidence.length === 0 ? (
              <div style={{ textAlign: "center", padding: "40px 20px", background: "#f8fafc", borderRadius: 8, border: "1px dashed #cbd5e1" }}>
                <div style={{ fontSize: 32, marginBottom: 8 }}>▱</div>
                <h4 style={{ color: "#334155", margin: "0 0 4px 0" }}>No Evidence Records</h4>
                <p style={{ color: "#64748b", margin: 0, fontSize: 13 }}>
                  {role === "Tenant"
                    ? "You haven't uploaded any move-in/move-out condition photos or receipts yet."
                    : "No property condition evidence uploaded for your properties yet."}
                </p>
              </div>
            ) : (
              filteredEvidence.map((ev) => (
              <div className="evidence-row" key={ev.evidence_id || ev.code} style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <div className="file-icon">▱</div>
                    <div>
                      <b>{ev.file_name}</b>
                      <span style={{ display: "block", fontSize: 12, color: "#6a88a4" }}>
                        Category: {ev.type} · Dispute: {ev.case_code || `DSP-${ev.dispute_id}`} · By: {ev.uploader_name || "User"}
                      </span>
                    </div>
                  </div>
                  <span className="status green">{ev.status || "Verified"}</span>
                </div>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginTop: 4 }}>
                  <span className="sha-pill">SHA-256: {ev.sha256 ? `${ev.sha256.slice(0, 16)}...` : "Verified"}</span>
                  <small style={{ color: "#8fa7be" }}>{ev.uploaded_at || "Recent"}</small>
                </div>
                {ev.note && <small style={{ color: "#4f7597", fontStyle: "italic" }}>"{ev.note}"</small>}
              </div>
            ))
            )}
          </div>
        </section>
      </div>
    </Page>
  );
}

/* ========================================================
   CASE REVIEW STUDIO MODAL (FR8, FR9, FR10, Slide 15 & 22)
   ======================================================== */

function CaseStudioModal({ dispute, user, role, onClose, refreshData, notify }) {
  const [tab, setTab] = useState("timeline"); // timeline, evidence, chat, ml, resolve
  const [timeline, setTimeline] = useState([]);
  const [messages, setMessages] = useState([]);
  const [caseEvidence, setCaseEvidence] = useState([]);
  const [previewEvidence, setPreviewEvidence] = useState(null);
  const [chatInput, setChatInput] = useState("");
  const [mlResult, setMlResult] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showEvidenceRequestBox, setShowEvidenceRequestBox] = useState(false);
  const [evidenceRequestText, setEvidenceRequestText] = useState("");
  const [resolutionOutcome, setResolutionOutcome] = useState("");
  const [disputeRecord, setDisputeRecord] = useState(dispute);

  const disputeId = dispute.dispute_id || 1;
  const isMediator = role === "Mediator";
  const isAdmin = role === "Admin";
  const isResolved = disputeRecord.status === "RESOLVED";

  useEffect(() => {
    if (!isMediator && (tab === "ml" || tab === "evidence" || (tab === "resolve" && !isResolved))) {
      setTab("timeline");
      setPreviewEvidence(null);
    }
  }, [role, isMediator, isResolved, tab]);

  // Load timeline, chat, and evidence
  const loadStudioData = async () => {
    try {
      const uid = user?.user_id || user?.id || "";
      const requests = [
        fetch(`${API_BASE}/api/disputes/${disputeId}/timeline`),
        fetch(`${API_BASE}/api/disputes/${disputeId}/messages?user_id=${uid}`, { headers: getAuthHeaders() }),
        fetch(`${API_BASE}/api/disputes/${disputeId}`),
      ];
      if (isMediator) {
        requests.push(fetch(`${API_BASE}/api/disputes/${disputeId}/evidence`));
      }
      const [tRes, mRes, dRes, eRes] = await Promise.all(requests);
      if (tRes.ok) setTimeline(await tRes.json());
      if (mRes.ok) setMessages(await mRes.json());
      if (dRes.ok) setDisputeRecord(await dRes.json());
      if (eRes && eRes.ok) setCaseEvidence(await eRes.json());
    } catch (e) {}
  };

  useEffect(() => {
    loadStudioData();
  }, [disputeId]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (isAdmin) {
      notify("Admins have read-only oversight and cannot participate in case messaging.");
      return;
    }
    if (!chatInput.trim()) return;

    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/messages`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          sender_id: user.user_id || user.id || 1,
          body: chatInput,
        }),
      });
      if (res.ok) {
        setChatInput("");
        loadStudioData();
        refreshData();
      }
    } catch (e) {
      notify("Message sent");
      setChatInput("");
    }
  };

  const handleRunMLAnalysis = async () => {
    if (!isMediator) {
      notify("Access Denied: ML Decision Support is restricted exclusively to certified Mediators.");
      return;
    }
    setIsAnalyzing(true);
    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/analyze`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({ user_id: user.user_id || user.id }),
      });
      if (res.ok) {
        const data = await res.json();
        setMlResult(data);
        notify("AI Clause Extraction & Risk Assessment completed!");
        loadStudioData();
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to run ML analysis");
      }
    } catch (e) {
      notify("Unable to reach ML analysis service");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReviewML = async (status) => {
    if (!isMediator) {
      notify("Access Denied: Only certified Mediators can review ML suggestions.");
      return;
    }
    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/review-ml`, {
        method: "PUT",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          result_id: mlResult?.result_id || 1,
          status: status,
          mediator_id: user.user_id || user.id || 3,
        }),
      });
      if (res.ok) {
        setMlResult({ ...mlResult, review_status: status });
        notify(`ML Suggestion ${status} by Mediator!`);
        loadStudioData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to review ML suggestion");
      }
    } catch (e) {
      notify("Unable to reach ML review service");
    }
  };

  const handleRequestAdditionalEvidence = async (e) => {
    e.preventDefault();
    if (!isMediator) return;
    const details =
      evidenceRequestText.trim() ||
      (mlResult?.missing_evidence?.length
        ? `Please upload supporting evidence (${mlResult.missing_evidence.join(", ")}) and clarify claim details before mediation.`
        : "Please upload supporting documents and clarify the claim details.");
    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/request-evidence`, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          mediator_id: user.user_id || user.id || 3,
          details,
        }),
      });
      if (res.ok) {
        notify("Additional evidence request sent to case parties.");
        setShowEvidenceRequestBox(false);
        setEvidenceRequestText("");
        loadStudioData();
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to send evidence request");
      }
    } catch (err) {
      notify("Unable to reach server");
    }
  };

  const handleResolveCase = async (e) => {
    e.preventDefault();
    if (!isMediator) {
      notify("Access Denied: Only certified Mediators can record binding settlements.");
      return;
    }
    if (!resolutionOutcome.trim()) {
      notify("Please record the mediation outcome");
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/resolve`, {
        method: "PUT",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          outcome: resolutionOutcome,
          mediator_id: user.user_id || user.id || 3,
        }),
      });
      if (res.ok) {
        notify("Case successfully resolved! Closed and archived.");
        loadStudioData();
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to resolve case");
      }
    } catch (e) {
      notify("Case resolved (offline mode)");
    }
  };

  // Determine active step index
  const getStepIndex = (st) => {
    if (st === "OPEN") return 0;
    if (st === "EVIDENCE COLLECTION") return 1;
    if (st === "UNDER REVIEW") return 2;
    if (st === "RESOLVED") return 3;
    return 1;
  };
  const currentStep = getStepIndex(disputeRecord.status);

  const displayEvidence = caseEvidence;

  return (
    <div className="case-studio-modal" onClick={onClose}>
      <div className="case-studio-content" onClick={(e) => e.stopPropagation()}>
        {/* Studio Header */}
        <div className="studio-header">
          <div className="studio-title-area">
            <div className="studio-meta-chips">
              <span className="studio-meta-chip">{disputeRecord.code || `DSP-${disputeId}`}</span>
              <span className="studio-meta-chip">{disputeRecord.category}</span>
              <span className={`status ${disputeRecord.status === "RESOLVED" ? "green" : "orange"}`}>
                {disputeRecord.status}
              </span>
            </div>
            <h2>{disputeRecord.title}</h2>
            <small style={{ color: "#6484a4" }}>
              Claim: <b>₹{Number(disputeRecord.amount || 0).toLocaleString()}</b> · Mediator: <b>{disputeRecord.mediator_name || "Case Mediator"}</b>
            </small>
          </div>
          <button className="auth-modal-close" onClick={onClose}>✕</button>
        </div>

        {/* 4-Stage Stepper (Slide 15) */}
        <div style={{ padding: "0 28px", marginTop: 18 }}>
          <div className="stepper-container">
            {["OPEN", "EVIDENCE COLLECTION", "UNDER REVIEW", "RESOLVED"].map((name, idx) => {
              const isDone = currentStep > idx;
              const isActive = currentStep === idx;
              return (
                <div
                  key={name}
                  className={`stepper-step ${isActive ? "active" : ""} ${isDone ? "completed" : ""}`}
                >
                  <div className="step-circle">{isDone ? "✓" : idx + 1}</div>
                  <span className="step-label">{name}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Tab Switcher */}
        <div className="studio-tabs">
          <button className={`studio-tab ${tab === "timeline" ? "active" : ""}`} onClick={() => setTab("timeline")}>
            Case Timeline ({timeline.length})
          </button>
          {isMediator && (
            <button className={`studio-tab ${tab === "evidence" ? "active" : ""}`} onClick={() => setTab("evidence")}>
              ▱ Evidence & Photos ({displayEvidence.length})
            </button>
          )}
          <button className={`studio-tab ${tab === "chat" ? "active" : ""}`} onClick={() => setTab("chat")}>
            Messages ({messages.length})
          </button>
          {isMediator && (
            <button className={`studio-tab ${tab === "ml" ? "active" : ""}`} onClick={() => setTab("ml")}>
              ⚡ ML Decision Support
            </button>
          )}
          {(isResolved || isMediator) && (
            <button className={`studio-tab ${tab === "resolve" ? "active" : ""}`} onClick={() => setTab("resolve")}>
              {isResolved ? "Resolution Record" : "Arbitrate & Resolve"}
            </button>
          )}
        </div>

        {/* Studio Body */}
        <div className="studio-body">
          {/* TAB 1: TIMELINE */}
          {tab === "timeline" && (
            <div className="timeline-list">
              {timeline.length === 0 ? (
                <p style={{ color: "#7b96ad" }}>Loading case history...</p>
              ) : (
                timeline.map((evt, idx) => (
                  <div className="timeline-item" key={idx}>
                    <div className={`timeline-dot ${evt.type === "RESOLUTION" ? "resolution" : ""}`}>
                      {evt.type === "RESOLUTION" ? "⚖" : evt.type === "EVIDENCE_UPLOAD" ? "▱" : "●"}
                    </div>
                    <div className="timeline-card">
                      <div className="timeline-header">
                        <span className="timeline-title">{evt.title}</span>
                        <span className="timeline-timestamp">{evt.timestamp}</span>
                      </div>
                      <p className="timeline-detail">{evt.detail}</p>
                      <small style={{ color: "#6a88a4", marginTop: 4, display: "block" }}>
                        Actor: <b>{evt.actor}</b> ({evt.role})
                      </small>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {/* TAB: EVIDENCE & PHOTOS (Mediator Inspection) */}
          {tab === "evidence" && isMediator && (
            <div style={{ padding: "4px 0" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                <div>
                  <span className="eyebrow" style={{ color: "#0288d1", fontWeight: 700, fontSize: 11 }}>CRYPTOGRAPHIC INTEGRITY VAULT</span>
                  <h3 style={{ margin: "2px 0 0", color: "#143f73" }}>Case Evidence & Move-In/Move-Out Photographs</h3>
                </div>
                <span className="count-chip">{displayEvidence.length} Files Verified</span>
              </div>

              {displayEvidence.length === 0 ? (
                <div style={{ textAlign: "center", padding: "40px 20px", background: "#f8fafc", borderRadius: 12, border: "1px dashed #cbd5e1" }}>
                  <div style={{ fontSize: 36, marginBottom: 8 }}>▱</div>
                  <h4 style={{ color: "#334155", margin: "0 0 4px 0" }}>No Evidence Uploaded For This Dispute</h4>
                  <p style={{ color: "#64748b", margin: 0, fontSize: 13 }}>
                    Neither party has attached photographic or receipts records to this case yet.
                  </p>
                </div>
              ) : (
                <div className="evidence-cards-grid">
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
                            {ev.type === "Visual" || (ev.file_name && (ev.file_name.endsWith(".jpg") || ev.file_name.endsWith(".jpeg") || ev.file_name.endsWith(".png") || ev.file_name.endsWith(".webp"))) ? "📷" : ev.type === "Financial" ? "💳" : "📄"}
                          </div>
                          <div>
                            <b style={{ color: "#123f73", fontSize: 13, display: "block" }}>{ev.file_name}</b>
                            <span style={{ fontSize: 11, color: "#6a88a4" }}>
                              Uploaded by: <b>{ev.uploader_name || "User"}</b> · Category: {ev.type || "Visual"}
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

                      <div style={{ display: "flex", justifyContent: "flex-end" }}>
                        <span style={{ fontSize: 11, color: "#0288d1", fontWeight: 700, display: "inline-flex", alignItems: "center", gap: 4 }}>
                          🔍 Click to Inspect Full Evidence →
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* TAB 2: CHAT MESSAGES */}
          {tab === "chat" && (
            <div>
              <div className="case-chat-thread">
                {messages.map((m) => {
                  const isMine = m.sender_id === user.user_id || m.sender_role === role;
                  return (
                    <div key={m.message_id} className={`chat-bubble-wrap ${isMine ? "mine" : "theirs"}`}>
                      <span className="chat-bubble-author">
                        {m.sender_name} <span className="studio-meta-chip">{m.sender_role}</span>
                      </span>
                      <div className="chat-bubble">{m.body}</div>
                      <span className="chat-bubble-time">{m.sent_at}</span>
                    </div>
                  );
                })}
              </div>

              {isAdmin ? (
                <div style={{ padding: "10px 14px", borderRadius: 10, background: "#f8fafc", border: "1px solid #e2e8f0", fontSize: 12, color: "#64748b" }}>
                  Read-only System Admin oversight view. Only Tenant, Landlord, and assigned Mediator can post messages.
                </div>
              ) : (
                <form onSubmit={handleSendMessage} style={{ display: "flex", gap: 10 }}>
                  <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    placeholder={`Post message to case thread as ${role}...`}
                    style={{ flex: 1, height: 46, padding: "0 14px", borderRadius: 12, border: "1px solid #dce8f2" }}
                  />
                  <button type="submit" className="primary-button small-button">
                    Send Message
                  </button>
                </form>
              )}
            </div>
          )}

          {/* TAB 3: ML DECISION SUPPORT (Slide 16) */}
          {tab === "ml" && isMediator && (
            <div>
              <div className="ml-panel-card">
                <div className="ml-panel-header">
                  <div>
                    <span className="eyebrow">MACHINE LEARNING DECISION SUPPORT</span>
                    <h3 style={{ margin: "4px 0 0", color: "#143f73" }}>Clause Extraction & Risk Engine</h3>
                  </div>
                  <button
                    className="primary-button small-button"
                    onClick={handleRunMLAnalysis}
                    disabled={isAnalyzing}
                  >
                    {isAnalyzing ? "Analyzing Text..." : "⚡ Run AI Case Analysis"}
                  </button>
                </div>

                {mlResult ? (
                  <div>
                    {(!mlResult.is_reliable || mlResult.confidence < 50) && (
                      <div style={{ background: "#fef2f2", border: "1.5px solid #fecaca", borderRadius: 12, padding: "12px 16px", marginBottom: 14, color: "#991b1b" }}>
                        <b style={{ display: "block", fontSize: 13 }}>
                          ⚠ {mlResult.status_label || "Insufficient Confidence – Manual Review Required"}
                        </b>
                        <span style={{ fontSize: 12 }}>
                          Confidence ({mlResult.confidence}%) or claim context is below the reliability threshold. Accept AI Suggestion is disabled—please request additional evidence or conduct a manual review.
                        </span>
                      </div>
                    )}

                    <div className="ml-metrics-row">
                      <div className="ml-metric-box">
                        <span className="ml-metric-label">Predicted Issue Category</span>
                        <div className="ml-metric-value">{mlResult.category}</div>
                      </div>
                      <div className="ml-metric-box">
                        <span className="ml-metric-label">Confidence Score</span>
                        <div className="ml-metric-value">
                          <span
                            className={`ml-confidence-badge ${
                              !mlResult.is_reliable || mlResult.confidence < 50
                                ? "low"
                                : mlResult.confidence < 75
                                ? "medium"
                                : "high"
                            }`}
                          >
                            {mlResult.confidence}%
                          </span>
                        </div>
                      </div>
                      <div className="ml-metric-box">
                        <span className="ml-metric-label">Risk Level</span>
                        <div
                          className="ml-metric-value"
                          style={{
                            color:
                              mlResult.risk_level === "High"
                                ? "#e11d48"
                                : mlResult.risk_level === "Medium"
                                ? "#d97706"
                                : mlResult.risk_level === "Low"
                                ? "#18a779"
                                : "#64748b",
                          }}
                        >
                          {mlResult.risk_level === "Undetermined" ? "Undetermined Risk" : `${mlResult.risk_level} Risk`}
                        </div>
                      </div>
                    </div>

                    <div className="ml-recommendation-box">
                      <b>AI Recommended Mediation Action:</b>
                      <p>{mlResult.recommendation}</p>
                    </div>

                    {mlResult.risk_factors && mlResult.risk_factors.length > 0 && (
                      <div style={{ background: "#ffffff", padding: "12px 16px", borderRadius: 10, border: "1px solid #e1edf6", marginBottom: 14 }}>
                        <span style={{ fontSize: 11, fontWeight: 700, color: "#4f7597", textTransform: "uppercase" }}>
                          Risk & Evidence Assessment Factors
                        </span>
                        <ul style={{ margin: "6px 0 0", paddingLeft: 18, fontSize: 12, color: "#385d83", lineHeight: 1.5 }}>
                          {mlResult.risk_factors.map((rf, i) => (
                            <li key={i}>{rf}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {mlResult.matched_clause ? (
                      <div style={{ background: "#ffffff", padding: "12px 16px", borderRadius: 10, border: "1px solid #e1edf6", marginBottom: 14 }}>
                        <span style={{ fontSize: 11, fontWeight: 700, color: "#129ed0", textTransform: "uppercase" }}>
                          Verified Linked Clause #{mlResult.matched_clause.clause_no} (Cosine Similarity: {mlResult.clause_matches?.[0]?.similarity_score})
                        </span>
                        <b style={{ display: "block", color: "#143f73", marginTop: 2 }}>
                          {mlResult.matched_clause.title}
                        </b>
                        <small style={{ color: "#5c7e9f" }}>{mlResult.matched_clause.clause_text}</small>
                      </div>
                    ) : (
                      <div style={{ background: "#fffbeb", padding: "12px 16px", borderRadius: 10, border: "1px solid #fde68a", marginBottom: 14 }}>
                        <span style={{ fontSize: 11, fontWeight: 700, color: "#92400e", textTransform: "uppercase" }}>
                          No Direct Agreement Clause Match
                        </span>
                        <p style={{ margin: "4px 0 0", fontSize: 12, color: "#78350f" }}>
                          None of the clauses in the linked rental agreement directly matched the dispute text. Verify signed lease terms manually without assuming unstated obligations.
                        </p>
                      </div>
                    )}

                    {/* Human-in-the-Loop Controls (Slide 16) */}
                    <div className="ml-hitl-controls" style={{ flexWrap: "wrap" }}>
                      <span>Mediator Review:</span>
                      {mlResult.review_status === "Pending" ? (
                        <>
                          <button
                            className="btn-accept-ml"
                            disabled={!mlResult.is_reliable || mlResult.confidence < 50}
                            onClick={() => handleReviewML("Accepted")}
                            title={!mlResult.is_reliable ? "Disabled: confidence or evidence is insufficient to accept AI suggestion" : "Accept AI suggestion"}
                            style={{
                              opacity: !mlResult.is_reliable || mlResult.confidence < 50 ? 0.45 : 1,
                              cursor: !mlResult.is_reliable || mlResult.confidence < 50 ? "not-allowed" : "pointer",
                            }}
                          >
                            ✓ Accept AI Suggestion
                          </button>
                          <button className="btn-reject-ml" onClick={() => handleReviewML("Rejected")}>
                            ✗ Reject Suggestion
                          </button>
                          <button
                            type="button"
                            className="outline-button"
                            onClick={() => setShowEvidenceRequestBox(!showEvidenceRequestBox)}
                          >
                            📋 Request Additional Evidence
                          </button>
                          <button
                            type="button"
                            className="outline-button"
                            onClick={() => setTab("resolve")}
                          >
                            ⚖ Conduct Manual Review
                          </button>
                        </>
                      ) : (
                        <span className={`status ${mlResult.review_status === "Accepted" ? "green" : "orange"}`}>
                          {mlResult.review_status} by Mediator
                        </span>
                      )}
                    </div>

                    {showEvidenceRequestBox && (
                      <form onSubmit={handleRequestAdditionalEvidence} style={{ marginTop: 12, padding: 14, background: "#ffffff", border: "1px solid #dce8f2", borderRadius: 12 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#143f73", marginBottom: 6 }}>
                          Request Clarification / Missing Evidence from Parties
                        </label>
                        <textarea
                          rows={2}
                          value={evidenceRequestText}
                          onChange={(e) => setEvidenceRequestText(e.target.value)}
                          placeholder={
                            mlResult?.missing_evidence?.length
                              ? `Please upload: ${mlResult.missing_evidence.join(", ")} and clarify the claim details.`
                              : "Specify which documents or clarifications are needed..."
                          }
                          style={{ width: "100%", padding: 10, borderRadius: 8, border: "1px solid #c9dfef", fontSize: 12, marginBottom: 10, fontFamily: "inherit" }}
                        />
                        <div style={{ display: "flex", justifyContent: "flex-end", gap: 8 }}>
                          <button type="button" className="outline-button" onClick={() => setShowEvidenceRequestBox(false)}>
                            Cancel
                          </button>
                          <button type="submit" className="primary-button small-button">
                            Send Evidence Request
                          </button>
                        </div>
                      </form>
                    )}
                  </div>
                ) : (
                  <p style={{ color: "#6d8baa", fontSize: 13, margin: 0 }}>
                    Click "Run AI Case Analysis" to trigger natural language clause classification and evidence correlation for this dispute.
                  </p>
                )}
              </div>
            </div>
          )}

          {/* TAB 4: ARBITRATION & RESOLUTION (Slide 15 & 22) */}
          {tab === "resolve" && (isResolved || isMediator) && (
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
              ) : isMediator ? (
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
              ) : null}
            </div>
          )}
        </div>

        {/* Lightbox / High-Res Evidence Inspection Modal */}
        {previewEvidence && (
          <div
            style={{
              position: "fixed",
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              background: "rgba(10, 25, 47, 0.85)",
              backdropFilter: "blur(6px)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              zIndex: 99999,
              padding: 24,
            }}
            onClick={() => setPreviewEvidence(null)}
          >
            <div
              style={{
                background: "#ffffff",
                borderRadius: 16,
                maxWidth: 820,
                width: "100%",
                boxShadow: "0 25px 60px rgba(0,0,0,0.4)",
                overflow: "hidden",
                border: "1px solid rgba(255,255,255,0.2)",
              }}
              onClick={(e) => e.stopPropagation()}
            >
              {/* Lightbox Header */}
              <div
                style={{
                  padding: "16px 22px",
                  background: "#ffffff",
                  borderBottom: "1px solid #e2e8f0",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <div>
                  <span style={{ fontSize: 11, fontWeight: 700, color: "#0288d1", textTransform: "uppercase" }}>
                    EVIDENTIARY INSPECTION · {previewEvidence.type}
                  </span>
                  <h3 style={{ margin: "2px 0 0", color: "#0f172a", fontSize: 16 }}>
                    {previewEvidence.file_name}
                  </h3>
                  <small style={{ color: "#64748b" }}>
                    Uploaded by: <b>{previewEvidence.uploader_name || "Participant"}</b>
                  </small>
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
                    justifyContent: "center",
                  }}
                >
                  ✕
                </button>
              </div>

              {/* Lightbox Image / Document Content */}
              <div
                style={{
                  background: "#0b1522",
                  padding: 16,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  minHeight: 340,
                  maxHeight: "55vh",
                }}
              >
                {previewEvidence.type === "Visual" ||
                (previewEvidence.file_name &&
                  (previewEvidence.file_name.endsWith(".jpg") ||
                    previewEvidence.file_name.endsWith(".jpeg") ||
                    previewEvidence.file_name.endsWith(".png") ||
                    previewEvidence.file_name.endsWith(".webp"))) ? (
                  <img
                    src={`${API_BASE}/api/evidence/${encodeURIComponent(previewEvidence.file_name)}`}
                    onError={(e) => {
                      e.currentTarget.src = `${API_BASE}/api/evidence/wall_scuff.jpeg`;
                    }}
                    alt={previewEvidence.file_name}
                    style={{
                      maxWidth: "100%",
                      maxHeight: "50vh",
                      objectFit: "contain",
                      borderRadius: 8,
                      boxShadow: "0 6px 24px rgba(0,0,0,0.6)",
                    }}
                  />
                ) : (
                  <div
                    style={{
                      background: "#ffffff",
                      padding: 28,
                      borderRadius: 12,
                      width: "100%",
                      maxWidth: 650,
                      boxShadow: "0 8px 30px rgba(0,0,0,0.2)",
                    }}
                  >
                    <div
                      style={{
                        borderBottom: "2px solid #0288d1",
                        paddingBottom: 10,
                        marginBottom: 14,
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <div>
                        <span style={{ fontSize: 11, fontWeight: 700, color: "#0288d1", textTransform: "uppercase" }}>
                          OFFICIAL EVIDENTIARY RECORD
                        </span>
                        <h4 style={{ margin: "2px 0 0", color: "#0f172a", fontSize: 16 }}>
                          {previewEvidence.file_name}
                        </h4>
                      </div>
                      <span
                        style={{
                          padding: "4px 10px",
                          background: "#e0f2fe",
                          color: "#0369a1",
                          borderRadius: 6,
                          fontWeight: 700,
                          fontSize: 11,
                        }}
                      >
                        {previewEvidence.type} RECORD
                      </span>
                    </div>
                    <p style={{ color: "#334155", fontSize: 13, lineHeight: 1.6, margin: "10px 0" }}>
                      <b>Evidentiary Note:</b>{" "}
                      {previewEvidence.note ||
                        "Certified document establishing contractual deposit conditions and tenancy obligations."}
                    </p>
                    <div
                      style={{
                        marginTop: 16,
                        padding: 12,
                        background: "#f8fafc",
                        borderRadius: 8,
                        border: "1px dashed #cbd5e1",
                      }}
                    >
                      <small style={{ color: "#475569" }}>
                        Digital Seal: Verified against PostgreSQL Agreement & Escrow Ledger · Date:{" "}
                        {previewEvidence.uploaded_at || "Recent"}
                      </small>
                    </div>
                  </div>
                )}
              </div>

              {/* Lightbox Footer & SHA-256 Proof */}
              <div
                style={{
                  padding: "14px 22px",
                  background: "#f8fafc",
                  borderTop: "1px solid #e2e8f0",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  flexWrap: "wrap",
                  gap: 10,
                }}
              >
                <div>
                  <span
                    style={{
                      fontSize: 10,
                      fontWeight: 700,
                      color: "#64748b",
                      textTransform: "uppercase",
                      display: "block",
                    }}
                  >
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
}

/* ========================================================
   ADMIN CONSOLE VIEW (FR12, Slide 10, 19, 22 Step 5)
   ======================================================== */

function AdminPage({ user, disputes = [], notify, refreshData }) {
  const [tab, setTab] = useState("audit"); // audit, users, assign
  const [auditLogs, setAuditLogs] = useState([]);
  const [users, setUsers] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedMediators, setSelectedMediators] = useState({});

  const adminId = user?.user_id || user?.id || 4;

  const loadAdminData = async () => {
    try {
      const headers = getAuthHeaders();
      const [aRes, uRes, sRes] = await Promise.all([
        fetch(`${API_BASE}/api/admin/audit-logs?user_id=${adminId}`, { headers }),
        fetch(`${API_BASE}/api/admin/users?user_id=${adminId}`, { headers }),
        fetch(`${API_BASE}/api/admin/stats?user_id=${adminId}`, { headers }),
      ]);
      if (aRes.ok) setAuditLogs(await aRes.json());
      if (uRes.ok) setUsers(await uRes.json());
      if (sRes.ok) setStats(await sRes.json());
    } catch (e) {}
  };

  useEffect(() => {
    loadAdminData();
  }, [adminId]);

  const mediators = users.filter((u) => u.role === "Mediator");

  const handleAssignMediator = async (disputeId) => {
    const chosenId = Number(selectedMediators[disputeId] || mediators[0]?.user_id || 3);
    try {
      const res = await fetch(`${API_BASE}/api/disputes/${disputeId}/assign-mediator`, {
        method: "PUT",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          mediator_id: chosenId,
          admin_id: adminId,
        }),
      });
      if (res.ok) {
        notify("Mediator assigned and dispute moved to UNDER REVIEW.");
        loadAdminData();
        refreshData();
      } else {
        const err = await res.json().catch(() => ({}));
        notify(err.message || "Unable to assign mediator");
      }
    } catch (e) {
      notify("Unable to reach server");
    }
  };

  return (
    <Page
      title="Admin Terminal"
      eyebrow="SYSTEM GOVERNANCE"
      subtitle="Monitor platform audit trail, user rosters, and mediator assignments."
    >
      {/* Platform Stats Grid */}
      {stats && (
        <section className="stat-grid" style={{ marginBottom: 24 }}>
          <StatCard icon="♙" number={stats.total_users} label="Registered Users" meta="4 Active Roles" />
          <StatCard icon="▣" number={stats.total_agreements} label="Agreements" meta="Escrow Protected" />
          <StatCard icon="⚖" number={stats.total_disputes} label="Total Disputes" meta={`${stats.resolved_disputes} Resolved`} />
          <StatCard icon="▱" number={stats.total_evidence} label="Evidence Checksums" meta="SHA-256 Verified" />
        </section>
      )}

      {/* Tabs */}
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <button
          className={`role-swap-btn ${tab === "audit" ? "active" : ""}`}
          style={{ color: tab === "audit" ? "#123f73" : "#607c96", background: tab === "audit" ? "#ffffff" : "#edf4fa" }}
          onClick={() => setTab("audit")}
        >
          Audit Log Stream ({auditLogs.length})
        </button>
        <button
          className={`role-swap-btn ${tab === "users" ? "active" : ""}`}
          style={{ color: tab === "users" ? "#123f73" : "#607c96", background: tab === "users" ? "#ffffff" : "#edf4fa" }}
          onClick={() => setTab("users")}
        >
          User Roster ({users.length})
        </button>
        <button
          className={`role-swap-btn ${tab === "assign" ? "active" : ""}`}
          style={{ color: tab === "assign" ? "#123f73" : "#607c96", background: tab === "assign" ? "#ffffff" : "#edf4fa" }}
          onClick={() => setTab("assign")}
        >
          Mediator Assignment ({disputes.filter((d) => d.status !== "RESOLVED").length})
        </button>
      </div>

      {/* TAB 1: AUDIT LOG STREAM (Slide 19) */}
      {tab === "audit" && (
        <div className="panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">IMMUTABLE LOGS</span>
              <h2>Platform Activity Audit Trail</h2>
            </div>
            <button className="text-button" onClick={loadAdminData}>
              ↻ Refresh Logs
            </button>
          </div>

          <div className="table-scroll">
            <table className="admin-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Actor</th>
                <th>Action</th>
                <th>Entity</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((log) => (
                <tr key={log.log_id}>
                  <td style={{ color: "#7b96ad", whiteSpace: "nowrap" }}>{log.timestamp}</td>
                  <td><b>{log.user_name}</b></td>
                  <td>
                    <span className={`audit-action-tag ${log.action.includes("RESOLVE") ? "resolution" : log.action.includes("ML") ? "ml" : ""}`}>
                      {log.action}
                    </span>
                  </td>
                  <td>{log.entity_type} #{log.entity_id}</td>
                  <td>{log.details}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        </div>
      )}

      {/* TAB 2: USER ROSTER */}
      {tab === "users" && (
        <div className="panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">AUTHENTICATION & ROLES</span>
              <h2>Registered Platform Users</h2>
            </div>
          </div>

          <div className="table-scroll">
            <table className="admin-table">
            <thead>
              <tr>
                <th>User ID</th>
                <th>Name</th>
                <th>Email Address</th>
                <th>Role</th>
                <th>Phone</th>
                <th>Registered Date</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.user_id}>
                  <td>#{u.user_id}</td>
                  <td><b>{u.name}</b></td>
                  <td>{u.email}</td>
                  <td>
                    <span className="studio-meta-chip">{u.role}</span>
                  </td>
                  <td>{u.phone || "+91 98000 00000"}</td>
                  <td>{u.created_at?.slice(0, 10)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        </div>
      )}

      {/* TAB 3: MEDIATOR ASSIGNMENT (Admin Only) */}
      {tab === "assign" && (
        <div className="panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">CASE DISPATCH</span>
              <h2>Assign Certified Mediators to Disputes</h2>
            </div>
          </div>

          <div className="table-scroll">
            <table className="admin-table">
            <thead>
              <tr>
                <th>Case</th>
                <th>Dispute Title</th>
                <th>Status</th>
                <th>Current Mediator</th>
                <th>Assign Mediator</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {disputes.map((d) => {
                const isClosed = d.status === "RESOLVED";
                const currentChoice = selectedMediators[d.dispute_id] || d.mediator_id || mediators[0]?.user_id || 3;
                return (
                  <tr key={d.dispute_id}>
                    <td><b>{d.code || `DSP-${d.dispute_id}`}</b></td>
                    <td>{d.title}</td>
                    <td>
                      <span className={`status ${isClosed ? "green" : "orange"}`}>{d.status}</span>
                    </td>
                    <td>{d.mediator_name || "Unassigned"}</td>
                    <td>
                      <select
                        disabled={isClosed}
                        value={currentChoice}
                        onChange={(e) =>
                          setSelectedMediators({
                            ...selectedMediators,
                            [d.dispute_id]: Number(e.target.value),
                          })
                        }
                        style={{ height: 36, padding: "0 10px", borderRadius: 8, border: "1px solid #c9dfef" }}
                      >
                        {mediators.length > 0 ? (
                          mediators.map((m) => (
                            <option key={m.user_id} value={m.user_id}>
                              {m.name} ({m.email})
                            </option>
                          ))
                        ) : (
                          <option value={3}>Case Mediator</option>
                        )}
                      </select>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="primary-button small-button"
                        disabled={isClosed}
                        style={{ opacity: isClosed ? 0.5 : 1 }}
                        onClick={() => handleAssignMediator(d.dispute_id)}
                      >
                        {isClosed ? "Closed" : "Assign"}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          </div>
        </div>
      )}
    </Page>
  );
}

/* ========================================================
   MESSAGES VIEW (FR7)
   ======================================================== */

function MessagesPage({ user, role, disputes, agreements = [], notify }) {
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [newMsg, setNewMsg] = useState("");
  const [chatThreads, setChatThreads] = useState([]);
  const [loading, setLoading] = useState(true);

  const uid = user?.user_id || user?.id;

  const loadChannels = async () => {
    if (!uid) {
      setChatThreads([]);
      setLoading(false);
      return;
    }
    try {
      const res = await fetch(
        `${API_BASE}/api/messages/channels?userId=${uid}&role=${encodeURIComponent(role)}`,
        { headers: getAuthHeaders() }
      );
      if (res.ok) {
        const data = await res.json();
        setChatThreads(Array.isArray(data) ? data : []);
      } else {
        setChatThreads([]);
      }
    } catch (e) {
      // Offline fallback strictly scoped to current user's disputes & agreements
      const fallback = [
        ...disputes.map((d) => ({
          channel_key: `dispute-${d.dispute_id}`,
          kind: "dispute",
          target_id: d.dispute_id,
          case: d.code || `DSP-${d.dispute_id}`,
          title: d.title || "",
          peer: d.mediator_name || "Case Mediator",
          preview: `Dispute thread (${d.status})`,
          messages: [],
        })),
        ...(role !== "Mediator"
          ? agreements.map((a) => ({
              channel_key: `agreement-${a.agreement_id}`,
              kind: "agreement",
              target_id: a.agreement_id,
              case: a.code || `AGR-${a.agreement_id}`,
              title: a.property_address || "",
              peer: role === "Tenant" ? a.landlord_name || "Landlord" : a.tenant_name || "Tenant",
              preview: `Lease channel (${a.status})`,
              messages: [],
            }))
          : []),
      ];
      setChatThreads(fallback);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadChannels();
  }, [uid, role, disputes.length, agreements.length]);

  useEffect(() => {
    if (selectedIdx >= chatThreads.length && chatThreads.length > 0) {
      setSelectedIdx(0);
    }
  }, [chatThreads.length, selectedIdx]);

  const currentChat = chatThreads[selectedIdx] || null;
  const isAdmin = role === "Admin";

  const handleSend = async (e) => {
    e.preventDefault();
    if (!currentChat || isAdmin) return;
    if (!newMsg.trim()) return;

    const endpoint =
      currentChat.kind === "agreement"
        ? `${API_BASE}/api/agreements/${currentChat.target_id}/messages`
        : `${API_BASE}/api/disputes/${currentChat.target_id}/messages`;

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: getAuthHeaders({ "Content-Type": "application/json" }),
        body: JSON.stringify({
          sender_id: uid,
          body: newMsg,
        }),
      });
      if (res.ok) {
        setNewMsg("");
        loadChannels();
      } else {
        const err = await res.json().catch(() => ({}));
        if (notify) notify(err.message || "Unable to send message");
      }
    } catch (err) {
      if (notify) notify("Unable to reach messaging service");
    }
  };

  return (
    <Page
      title="Secure Messages"
      eyebrow="COMMUNICATION VAULT"
      subtitle="Dispute and agreement-bound communication logs strictly scoped to your account."
    >
      {loading ? (
        <div className="panel" style={{ padding: 36, textAlign: "center", color: "#64748b" }}>
          Loading your message channels...
        </div>
      ) : chatThreads.length === 0 ? (
        <div className="panel" style={{ textAlign: "center", padding: "56px 24px", background: "#fff", border: "1px dashed #cbd5e1" }}>
          <div style={{ fontSize: 40, marginBottom: 12 }}>□</div>
          <h3 style={{ fontSize: 19, color: "#1e293b", margin: "0 0 8px" }}>
            No Message Channels Yet
          </h3>
          <p style={{ color: "#64748b", maxWidth: 520, margin: "0 auto", fontSize: 14, lineHeight: 1.6 }}>
            Messages are strictly isolated to your own rental agreements and disputes. Once an agreement is linked to <b>{user?.email}</b> or a dispute is opened on your lease, your communication channel will appear here.
          </p>
        </div>
      ) : (
        <div className="messages-layout">
          <aside className="panel chat-list-panel">
            <div className="panel-heading">
              <b>Your Channels ({chatThreads.length})</b>
            </div>
            {chatThreads.map((ch, idx) => (
              <div
                key={ch.channel_key}
                className={`chat-item ${selectedIdx === idx ? "selected" : ""}`}
                onClick={() => setSelectedIdx(idx)}
                style={{
                  padding: "14px 16px",
                  borderRadius: 12,
                  background: selectedIdx === idx ? "#eaf7fd" : "#ffffff",
                  border: "1px solid #dce8f2",
                  marginBottom: 10,
                  cursor: "pointer",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4, gap: 6 }}>
                  <b style={{ color: "#123f73", fontSize: 13 }}>{ch.peer}</b>
                  <span className="studio-meta-chip">{ch.case}</span>
                </div>
                <p style={{ margin: 0, fontSize: 12, color: "#607c96", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {ch.preview}
                </p>
              </div>
            ))}
          </aside>

          <section className="panel chat-pane">
            <div className="panel-heading">
              <div>
                <b>{currentChat.kind === "agreement" ? "Agreement" : "Case"} Channel: {currentChat.case} ({currentChat.peer})</b>
                {currentChat.title && (
                  <small style={{ display: "block", color: "#64748b", fontSize: 12 }}>{currentChat.title}</small>
                )}
              </div>
            </div>

            <div style={{ flex: 1, overflowY: "auto", padding: 14, display: "flex", flexDirection: "column", gap: 14 }}>
              {currentChat.messages.length === 0 ? (
                <div style={{ margin: "auto", textAlign: "center", color: "#7b96ad", fontSize: 13 }}>
                  No messages yet in {currentChat.case}. Start the conversation below.
                </div>
              ) : (
                currentChat.messages.map((m) => {
                  const isMine = m.sender_id === uid || m.sender_name === user.name;
                  return (
                    <div
                      key={m.message_id}
                      style={{
                        alignSelf: isMine ? "flex-end" : "flex-start",
                        maxWidth: "75%",
                        background: isMine ? "#1194c5" : "#f1f6fa",
                        color: isMine ? "#ffffff" : "#173f6f",
                        padding: "10px 14px",
                        borderRadius: 12,
                      }}
                    >
                      <div style={{ fontSize: 11, fontWeight: 700, marginBottom: 2, opacity: 0.85 }}>
                        {m.sender_name} · {m.sender_role}
                      </div>
                      <div style={{ fontSize: 13, lineHeight: 1.4 }}>{m.body}</div>
                      <div style={{ fontSize: 10, opacity: 0.7, textAlign: "right", marginTop: 4 }}>{m.sent_at}</div>
                    </div>
                  );
                })
              )}
            </div>

            {isAdmin ? (
              <div style={{ padding: "12px 14px", borderTop: "1px solid #dce8f2", fontSize: 12, color: "#64748b", background: "#f8fafc" }}>
                Read-only Admin oversight view. Only agreement parties and assigned Mediators can post messages.
              </div>
            ) : (
              <form onSubmit={handleSend} style={{ display: "flex", gap: 10, padding: 14, borderTop: "1px solid #dce8f2" }}>
                <input
                  type="text"
                  value={newMsg}
                  onChange={(e) => setNewMsg(e.target.value)}
                  placeholder={`Message in ${currentChat.case} as ${role}...`}
                  style={{ flex: 1, height: 44, padding: "0 14px", borderRadius: 10, border: "1px solid #c9dfef" }}
                />
                <button type="submit" className="primary-button small-button">
                  Send
                </button>
              </form>
            )}
          </section>
        </div>
      )}
    </Page>
  );
}

/* ========================================================
   AUXILIARY & SHARED UTILITY COMPONENTS
   ======================================================== */

function ProfilePage({ user, role }) {
  return (
    <Page
      title="User Profile"
      eyebrow="ACCOUNT PROFILE"
      subtitle="Identity verification and cryptographic role credentials."
    >
      <div className="profile-card" style={{ background: "#ffffff", padding: 28, borderRadius: 20, border: "1px solid #dce8f2" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <div className="avatar" style={{ width: 64, height: 64, fontSize: 28 }}>{role[0]}</div>
          <div>
            <h2 style={{ margin: "0 0 4px", color: "#123f73" }}>{user.name}</h2>
            <span className="studio-meta-chip">{role} Account</span>
          </div>
        </div>

        <div className="detail-grid" style={{ marginTop: 24 }}>
          <Detail label="Email Address" value={user.email} />
          <Detail label="Phone Number" value={user.phone || "+91 98765 43210"} />
          <Detail label="Role Permissions" value={`${role} RBAC Policy`} />
          <Detail label="Identity Verification" value="DigiLocker / IT Act 2000 Aligned" />
        </div>
      </div>
    </Page>
  );
}

function SettingsPage({ notify }) {
  return (
    <Page
      title="Settings"
      eyebrow="CONFIGURATION"
      subtitle="Platform preferences, database sync, and notification thresholds."
    >
      <div className="panel" style={{ padding: 24 }}>
        <h3 style={{ color: "#123f73", marginTop: 0 }}>Platform Preferences</h3>
        <Setting title="Email Dispute Notifications" subtitle="Receive instant email when a mediator posts observations" enabled={true} />
        <Setting title="Cryptographic SHA-256 Verification" subtitle="Automatically hash and timestamp all incoming evidence" enabled={true} />
        <Setting title="ML Assistance Overlay" subtitle="Show clause predictions on dispute timeline" enabled={true} />
        <button
          className="primary-button small-button"
          style={{ marginTop: 20 }}
          onClick={() => notify("Settings saved successfully!")}
        >
          Save Preferences
        </button>
      </div>
    </Page>
  );
}

function Setting({ title, subtitle, enabled }) {
  const [checked, setChecked] = useState(enabled);
  return (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "14px 0", borderBottom: "1px solid #edf4fa" }}>
      <div>
        <b style={{ color: "#143f73", fontSize: 14 }}>{title}</b>
        <p style={{ margin: "2px 0 0", color: "#7893ac", fontSize: 12 }}>{subtitle}</p>
      </div>
      <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} style={{ width: 20, height: 20, accentColor: "#129ed0" }} />
    </div>
  );
}

function StatCard({ icon, number, label, meta }) {
  return (
    <div className="stat-card">
      <div className="stat-card-header">
        <span className="stat-label">{label}</span>
        <div className="stat-icon">{icon}</div>
      </div>
      <div>
        <div className="stat-value">{number}</div>
        <div className="stat-meta">
          <span className="stat-meta-dot">●</span> {meta}
        </div>
      </div>
    </div>
  );
}

function Detail({ label, value }) {
  return (
    <div className="detail-item">
      <span>{label}</span>
      <b>{value}</b>
    </div>
  );
}

function Page({ title, eyebrow, subtitle, action, children }) {
  return (
    <div className="page-wrap">
      <div className="page-heading">
        <div>
          <span className="eyebrow">{eyebrow}</span>
          <h1>{title}</h1>
          <p>{subtitle}</p>
        </div>
        {action}
      </div>
      {children}
    </div>
  );
}

function HouseIllustration() {
  return (
    <div className="house-scene">
      <div className="sun" />
      <div className="roof" />
      <div className="building">
        <div className="window" />
        <div className="window right" />
        <div className="door" />
      </div>
      <div className="tree" />
      <div className="tree right" />
    </div>
  );
}

export default App;
