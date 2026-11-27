import React, { useState } from "react";
import "./Auth.css";

// SVG Icons
const Icons = {
  ShieldLogo: () => (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path
        d="M12 2L3 6V11C3 16.55 6.84 21.74 12 23C17.16 21.74 21 16.55 21 11V6L12 2Z"
        fill="url(#shieldGrad)"
        stroke="#ffffff"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M9 11.5L11 13.5L15 9.5"
        stroke="#ffffff"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <defs>
        <linearGradient id="shieldGrad" x1="3" y1="2" x2="21" y2="23" gradientUnits="userSpaceOnUse">
          <stop stopColor="#1ba8dc" />
          <stop stopColor="#143f73" />
        </linearGradient>
      </defs>
    </svg>
  ),
  Mail: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="20" height="16" x="2" y="4" rx="2" />
      <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
    </svg>
  ),
  Lock: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="18" height="11" x="3" y="11" rx="2" ry="2" />
      <path d="M7 11V7a5 5 0 0 1 10 0v4" />
    </svg>
  ),
  Eye: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  ),
  EyeOff: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9.88 9.88a3 3 0 1 0 4.24 4.24" />
      <path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68" />
      <path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61" />
      <line x1="2" x2="22" y1="2" y2="22" />
    </svg>
  ),
  User: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" />
    </svg>
  ),
  Building: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="16" height="20" x="4" y="2" rx="2" ry="2" />
      <path d="M9 22v-4h6v4" />
      <path d="M8 6h.01" />
      <path d="M16 6h.01" />
      <path d="M8 10h.01" />
      <path d="M16 10h.01" />
      <path d="M8 14h.01" />
      <path d="M16 14h.01" />
    </svg>
  ),
  Scale: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
      <path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
      <path d="M7 21h10" />
      <path d="M12 3v18" />
      <path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2" />
    </svg>
  ),
  Shield: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10" />
    </svg>
  ),
  Bolt: () => (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
      <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z" />
    </svg>
  ),
  Check: () => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12" />
    </svg>
  ),
  ArrowRight: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M5 12h14" />
      <path d="m12 5 7 7-7 7" />
    </svg>
  ),
  Google: () => (
    <svg width="17" height="17" viewBox="0 0 24 24">
      <path
        fill="#EA4335"
        d="M12 5c1.6 0 3 .6 4.1 1.7l3.1-3.1C17.3 1.8 14.8 1 12 1 7.5 1 3.7 3.6 1.9 7.3l3.7 2.9C6.5 7.4 9 5 12 5z"
      />
      <path
        fill="#4285F4"
        d="M23.5 12.3c0-.8-.1-1.7-.2-2.3H12v4.6h6.5c-.3 1.5-1.1 2.8-2.4 3.7l3.7 2.9c2.2-2 3.7-5 3.7-8.9z"
      />
      <path
        fill="#FBBC05"
        d="M5.6 14.8c-.2-.7-.4-1.5-.4-2.3 0-.8.1-1.6.4-2.3L1.9 7.3C.7 9.7 0 12.3 0 15.2s.7 5.5 1.9 7.9l3.7-2.9c-.2-.7-.4-1.5-.4-2.4z"
      />
      <path
        fill="#34A853"
        d="M12 23.5c3.2 0 6-1.1 8-3l-3.7-2.9c-1.1.7-2.5 1.2-4.3 1.2-3 0-5.5-2-6.4-4.8L1.9 17c1.8 3.6 5.6 6.5 10.1 6.5z"
      />
    </svg>
  ),
  DigiLocker: () => (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#129ed0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="18" height="18" x="3" y="3" rx="2" />
      <path d="M7 7h10" />
      <path d="M7 12h10" />
      <path d="M7 17h6" />
    </svg>
  ),
  Pin: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z" />
      <circle cx="12" cy="10" r="3" />
    </svg>
  ),
  Vault: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect width="18" height="18" x="3" y="3" rx="2" />
      <circle cx="12" cy="12" r="4" />
      <line x1="12" x2="12" y1="3" y2="5" />
      <line x1="12" x2="12" y1="19" y2="21" />
      <line x1="3" x2="5" y1="12" y2="12" />
      <line x1="19" x2="21" y1="12" y2="12" />
    </svg>
  ),
  FileCheck: () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <path d="m9 15 2 2 4-4" />
    </svg>
  ),
  Close: () => (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <line x1="18" y1="6" x2="6" y2="18" />
      <line x1="6" y1="6" x2="18" y2="18" />
    </svg>
  ),
};

const roleMetadata = [
  {
    id: "Tenant",
    label: "Tenant",
    icon: Icons.User,
    subtitle: "Renter & deposit security",
  },
  {
    id: "Landlord",
    label: "Landlord",
    icon: Icons.Building,
    subtitle: "Property & tenancy manager",
  },
  {
    id: "Mediator",
    label: "Mediator",
    icon: Icons.Scale,
    subtitle: "Case dispute arbitrator",
  },
  {
    id: "Admin",
    label: "Admin",
    icon: Icons.Shield,
    subtitle: "Platform & audit overseer",
  },
];

export default function AuthPage({
  demoUsers,
  loginForm,
  setLoginForm,
  onLogin,
  onRegister,
  notify,
  toast,
}) {
  const [authMode, setAuthMode] = useState("signin"); // "signin" | "signup"
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showForgotModal, setShowForgotModal] = useState(false);
  const [forgotEmail, setForgotEmail] = useState("");

  // Sign up local state
  const [signupForm, setSignupForm] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: "",
    role: "Tenant",
    agreeTerms: true,
  });

  const handleRoleSelect = (roleName) => {
    const demo = demoUsers[roleName];
    setLoginForm({
      role: roleName,
      email: demo ? demo.email : "",
      password: "demo123",
    });
  };

  const handleDirectDemoLogin = (roleName) => {
    const demo = demoUsers[roleName];
    if (!demo) return;
    setLoginForm({
      role: roleName,
      email: demo.email,
      password: demo.password,
    });
    // Trigger login directly
    setIsSubmitting(true);
    setTimeout(() => {
      onLogin({
        preventDefault: () => {},
      });
      setIsSubmitting(false);
    }, 200);
  };

  const handleSignInSubmit = (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setTimeout(() => {
      onLogin(e);
      setIsSubmitting(false);
    }, 250);
  };

  const handleSignUpSubmit = async (e) => {
    e.preventDefault();
    if (!signupForm.name.trim()) {
      notify("Please enter your full name");
      return;
    }
    if (!signupForm.email.trim()) {
      notify("Please enter your email address");
      return;
    }
    if (!signupForm.password) {
      notify("Please create a password");
      return;
    }
    if (signupForm.password !== signupForm.confirmPassword) {
      notify("Passwords do not match");
      return;
    }
    if (!signupForm.agreeTerms) {
      notify("Please accept the Terms of Service to continue");
      return;
    }

    setIsSubmitting(true);
    if (onRegister) {
      await onRegister(signupForm);
      setIsSubmitting(false);
      return;
    }

    setTimeout(() => {
      // Register temporary demo user and sign them in
      demoUsers[signupForm.role] = {
        name: signupForm.name,
        email: signupForm.email,
        password: signupForm.password,
      };

      setLoginForm({
        role: signupForm.role,
        email: signupForm.email,
        password: signupForm.password,
      });

      notify(`Account created! Welcome, ${signupForm.name.split(" ")[0]}`);

      onLogin({
        preventDefault: () => {},
      });
      setIsSubmitting(false);
    }, 450);
  };

  const handleForgotPasswordSubmit = (e) => {
    e.preventDefault();
    if (!forgotEmail) {
      notify("Please enter your registered email");
      return;
    }
    notify(`Password reset instructions sent to ${forgotEmail}`);
    setShowForgotModal(false);
    setForgotEmail("");
  };

  return (
    <div className="auth-viewport">
      {/* Background ambient orbs */}
      <div className="auth-ambient-sphere sphere-top-left" />
      <div className="auth-ambient-sphere sphere-bottom-right" />
      <div className="auth-ambient-sphere sphere-center-accent" />

      {/* =========================================
          LEFT BRAND HERO PANEL
          ========================================= */}
      <section className="auth-hero-panel">
        <header className="auth-brand-header">
          <div className="auth-brand-logo">
            <Icons.ShieldLogo />
          </div>
          <div className="auth-brand-title">
            <div className="auth-brand-name">
              Lease<span>Guard</span>
            </div>
            <div className="auth-brand-tagline">
              Fair Renting & Deposit Protection Platform
            </div>
          </div>
        </header>

        <div className="auth-hero-content">
          <div className="auth-eyebrow-badge">
            <span className="pulse-dot" />
            SECURE ESCROW & RENTAL RESOLUTION
          </div>

          <h1 className="auth-hero-title">
            Rental Agreements.
            <br />
            <span className="highlight">Dispute-Proof.</span>
          </h1>

          <p className="auth-hero-desc">
            A single, transparent workspace for tenants, landlords, and certified mediators
            to lock deposits, record condition evidence, and resolve disputes swiftly.
          </p>

          {/* Live Trust & Escrow Architecture Hub */}
          <div className="auth-snapshot-card">
            <div className="trust-hub-header">
              <div className="trust-hub-badge">
                <Icons.Shield />
                <span>Online Dispute Resolution & Escrow Infrastructure</span>
              </div>
              <span className="trust-live-pill">
                <span className="pulse-dot" />
                Live Protection
              </span>
            </div>

            <div className="trust-hub-grid">
              <div className="trust-hub-tile">
                <div className="trust-tile-icon-wrap" style={{ background: "#e0f2fe", color: "#0288d1" }}>
                  <Icons.Vault />
                </div>
                <div>
                  <div className="trust-tile-val">₹2.4 Cr+</div>
                  <div className="trust-tile-title">Protected Escrow</div>
                  <div className="trust-tile-sub">Zero unilateral withholdings</div>
                </div>
              </div>

              <div className="trust-hub-tile">
                <div className="trust-tile-icon-wrap" style={{ background: "#ecfdf5", color: "#059669" }}>
                  <Icons.FileCheck />
                </div>
                <div>
                  <div className="trust-tile-val">100% SHA-256</div>
                  <div className="trust-tile-title">Evidence Vault</div>
                  <div className="trust-tile-sub">Cryptographic photo hashes</div>
                </div>
              </div>

              <div className="trust-hub-tile">
                <div className="trust-tile-icon-wrap" style={{ background: "#fef3c7", color: "#d97706" }}>
                  <Icons.Scale />
                </div>
                <div>
                  <div className="trust-tile-val">&lt; 48 Hours</div>
                  <div className="trust-tile-title">Fast-Track ODR</div>
                  <div className="trust-tile-sub">Binding mediator settlement</div>
                </div>
              </div>

              <div className="trust-hub-tile">
                <div className="trust-tile-icon-wrap" style={{ background: "#f3e8ff", color: "#7c3aed" }}>
                  <Icons.Bolt />
                </div>
                <div>
                  <div className="trust-tile-val">98.2% Accuracy</div>
                  <div className="trust-tile-title">ML Clause Engine</div>
                  <div className="trust-tile-sub">Model Tenancy Act compliance</div>
                </div>
              </div>
            </div>

            <div className="trust-hub-footer">
              <div className="trust-compliance-item">
                <Icons.Check />
                <span>Model Tenancy Act 2021 Compliant</span>
              </div>
              <div className="trust-compliance-item">
                <Icons.Check />
                <span>DigiLocker & IT Act 2000 Aligned</span>
              </div>
            </div>
          </div>

          {/* Three Feature Pillars */}
          <div className="auth-feature-pillars">
            <div className="feature-pillar-card">
              <div className="pillar-icon-box">
                <Icons.Vault />
              </div>
              <b className="pillar-title">Deposit Escrow</b>
              <span className="pillar-caption">
                Funds safely protected until mutual vacating checklist.
              </span>
            </div>

            <div className="feature-pillar-card">
              <div className="pillar-icon-box">
                <Icons.FileCheck />
              </div>
              <b className="pillar-title">Evidence Vault</b>
              <span className="pillar-caption">
                Tamper-evident photographic & receipt timestamp trail.
              </span>
            </div>

            <div className="feature-pillar-card">
              <div className="pillar-icon-box">
                <Icons.Scale />
              </div>
              <b className="pillar-title">Fair Mediation</b>
              <span className="pillar-caption">
                Certified human mediator arbitration in &lt; 48 hours.
              </span>
            </div>
          </div>
        </div>

        <footer className="auth-hero-footer">
          <div className="auth-security-stamp">
            <Icons.Shield />
            <span>256-Bit SSL Encryption • Indian Rent Control Standard</span>
          </div>
          <span>© 2026 LeaseGuard Inc.</span>
        </footer>
      </section>

      {/* =========================================
          RIGHT AUTHENTICATION FORM PANEL
          ========================================= */}
      <section className="auth-form-panel">
        <div className="auth-card-container">
          {/* Mobile Header (displayed on mobile viewports) */}
          <div className="auth-mobile-header">
            <div className="auth-brand-logo" style={{ width: 42, height: 42 }}>
              <Icons.ShieldLogo />
            </div>
            <div>
              <div className="auth-brand-name" style={{ fontSize: 20 }}>
                Lease<span>Guard</span>
              </div>
              <div className="auth-brand-tagline">Fair Renting Platform</div>
            </div>
          </div>

          {/* Mode Switcher Tabs */}
          <div className="auth-mode-tabs">
            <button
              type="button"
              className={`auth-mode-tab ${authMode === "signin" ? "active" : ""}`}
              onClick={() => setAuthMode("signin")}
            >
              Sign In
            </button>
            <button
              type="button"
              className={`auth-mode-tab ${authMode === "signup" ? "active" : ""}`}
              onClick={() => setAuthMode("signup")}
            >
              Create Account
            </button>
          </div>

          {authMode === "signin" ? (
            /* ================= SIGN IN FORM ================= */
            <form onSubmit={handleSignInSubmit} noValidate>
              <div className="auth-form-header">
                <h2 className="auth-form-title">Welcome back</h2>
                <p className="auth-form-subtitle">
                  Sign in to access your agreements, evidence & disputes.
                </p>
              </div>

              {/* Role Selector Grid */}
              <div className="auth-role-section">
                <div className="auth-role-label">
                  <span>Select Portal Profile</span>
                  <span style={{ fontSize: 11, color: "#129ed0", fontWeight: 600 }}>
                    {loginForm.role} Account
                  </span>
                </div>

                <div className="auth-role-grid">
                  {roleMetadata.map((r) => {
                    const RoleIcon = r.icon;
                    const isSelected = loginForm.role === r.id;
                    return (
                      <button
                        key={r.id}
                        type="button"
                        className={`auth-role-tile ${isSelected ? "active" : ""}`}
                        onClick={() => handleRoleSelect(r.id)}
                        title={`${r.label}: ${r.subtitle}`}
                      >
                        <div className="role-icon-circle">
                          <RoleIcon />
                        </div>
                        <span className="role-tile-name">{r.label}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* One-Click Quick Login Banner */}
              <div className="auth-quick-bar">
                <div className="quick-bar-left">
                  <span className="quick-bar-icon">
                    <Icons.Bolt />
                  </span>
                  <div>
                    <span>Demo Profile Ready</span>
                    <span className="quick-bar-badge">
                      {" • " + demoUsers[loginForm.role]?.email.split("@")[0]}
                    </span>
                  </div>
                </div>
                <button
                  type="button"
                  className="quick-fill-btn"
                  onClick={() => handleDirectDemoLogin(loginForm.role)}
                >
                  Quick Sign In →
                </button>
              </div>

              {/* Email Input */}
              <div className="auth-field-group">
                <label className="auth-field-label">Email address</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Mail />
                  </span>
                  <input
                    type="email"
                    value={loginForm.email}
                    onChange={(e) =>
                      setLoginForm({ ...loginForm, email: e.target.value })
                    }
                    placeholder="name@example.com"
                    required
                  />
                </div>
              </div>

              {/* Password Input */}
              <div className="auth-field-group">
                <label className="auth-field-label">
                  <span>Password</span>
                  <span style={{ fontSize: 11, color: "#7b96ad", fontWeight: 500 }}>
                    Demo: demo123
                  </span>
                </label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Lock />
                  </span>
                  <input
                    type={showPassword ? "text" : "password"}
                    value={loginForm.password}
                    onChange={(e) =>
                      setLoginForm({ ...loginForm, password: e.target.value })
                    }
                    placeholder="Enter password"
                    required
                  />
                  <button
                    type="button"
                    className="auth-input-action"
                    onClick={() => setShowPassword(!showPassword)}
                    title={showPassword ? "Hide password" : "Show password"}
                  >
                    {showPassword ? <Icons.EyeOff /> : <Icons.Eye />}
                  </button>
                </div>
              </div>

              {/* Remember me & Forgot Password */}
              <div className="auth-meta-row">
                <label className="auth-checkbox-label">
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                  />
                  <span>Remember me</span>
                </label>

                <button
                  type="button"
                  className="auth-forgot-link"
                  onClick={() => setShowForgotModal(true)}
                >
                  Forgot password?
                </button>
              </div>

              {/* Submit CTA */}
              <button
                type="submit"
                className="auth-submit-btn"
                disabled={isSubmitting}
              >
                {isSubmitting ? (
                  <span className="auth-spinner" />
                ) : (
                  <>
                    <span>Sign in as {loginForm.role}</span>
                    <Icons.ArrowRight />
                  </>
                )}
              </button>

              {/* SSO Section */}
              <div className="auth-divider">or continue with</div>

              <div className="auth-sso-grid">
                <button
                  type="button"
                  className="auth-sso-btn"
                  onClick={() => {
                    notify("Google Sign-In connected to demo profile");
                    handleDirectDemoLogin("Tenant");
                  }}
                >
                  <Icons.Google />
                  <span>Google</span>
                </button>

                <button
                  type="button"
                  className="auth-sso-btn"
                  onClick={() => {
                    notify("DigiLocker verified! Loaded Tenant credentials");
                    handleDirectDemoLogin("Tenant");
                  }}
                >
                  <Icons.DigiLocker />
                  <span>DigiLocker</span>
                </button>
              </div>

              {/* Demo Hint */}
              <div className="auth-demo-hint">
                <div className="demo-hint-title">
                  <Icons.Shield /> Demo Credentials
                </div>
                <div className="demo-hint-row">
                  <span>Selected ({loginForm.role}):</span>
                  <span className="demo-hint-email">
                    {demoUsers[loginForm.role]?.email}
                  </span>
                </div>
                <div className="demo-hint-row">
                  <span>Password:</span>
                  <span className="demo-hint-email">demo123</span>
                </div>
              </div>
            </form>
          ) : (
            /* ================= CREATE ACCOUNT FORM ================= */
            <form onSubmit={handleSignUpSubmit} noValidate>
              <div className="auth-form-header">
                <h2 className="auth-form-title">Create Account</h2>
                <p className="auth-form-subtitle">
                  Join LeaseGuard for fair, transparent tenancy resolution.
                </p>
              </div>

              {/* Role selection for registration */}
              <div className="auth-field-group">
                <label className="auth-field-label">I am registering as</label>
                <div className="auth-input-container auth-select-container">
                  <span className="auth-input-icon">
                    <Icons.User />
                  </span>
                  <select
                    value={signupForm.role}
                    onChange={(e) =>
                      setSignupForm({ ...signupForm, role: e.target.value })
                    }
                  >
                    <option value="Tenant">Tenant (Renter)</option>
                    <option value="Landlord">Landlord (Property Owner)</option>
                    <option value="Mediator">Certified Mediator</option>
                  </select>
                </div>
              </div>

              {/* Full Name */}
              <div className="auth-field-group">
                <label className="auth-field-label">Full Name</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.User />
                  </span>
                  <input
                    type="text"
                    value={signupForm.name}
                    onChange={(e) =>
                      setSignupForm({ ...signupForm, name: e.target.value })
                    }
                    placeholder="e.g. Rahul Sharma"
                    required
                  />
                </div>
              </div>

              {/* Email Address */}
              <div className="auth-field-group">
                <label className="auth-field-label">Email address</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Mail />
                  </span>
                  <input
                    type="email"
                    value={signupForm.email}
                    onChange={(e) =>
                      setSignupForm({ ...signupForm, email: e.target.value })
                    }
                    placeholder="rahul@example.com"
                    required
                  />
                </div>
              </div>

              {/* Password */}
              <div className="auth-field-group">
                <label className="auth-field-label">Create Password</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Lock />
                  </span>
                  <input
                    type={showPassword ? "text" : "password"}
                    value={signupForm.password}
                    onChange={(e) =>
                      setSignupForm({ ...signupForm, password: e.target.value })
                    }
                    placeholder="Minimum 6 characters"
                    required
                  />
                  <button
                    type="button"
                    className="auth-input-action"
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    {showPassword ? <Icons.EyeOff /> : <Icons.Eye />}
                  </button>
                </div>
              </div>

              {/* Confirm Password */}
              <div className="auth-field-group">
                <label className="auth-field-label">Confirm Password</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Lock />
                  </span>
                  <input
                    type={showConfirmPassword ? "text" : "password"}
                    value={signupForm.confirmPassword}
                    onChange={(e) =>
                      setSignupForm({
                        ...signupForm,
                        confirmPassword: e.target.value,
                      })
                    }
                    placeholder="Repeat password"
                    required
                  />
                  <button
                    type="button"
                    className="auth-input-action"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  >
                    {showConfirmPassword ? <Icons.EyeOff /> : <Icons.Eye />}
                  </button>
                </div>
              </div>

              {/* Terms of Service check */}
              <div className="auth-terms-note">
                <label className="auth-checkbox-label">
                  <input
                    type="checkbox"
                    checked={signupForm.agreeTerms}
                    onChange={(e) =>
                      setSignupForm({
                        ...signupForm,
                        agreeTerms: e.target.checked,
                      })
                    }
                  />
                  <span>
                    I agree to the <a href="#terms">Terms of Service</a> &{" "}
                    <a href="#privacy">Fair Renting Resolution Policy</a>.
                  </span>
                </label>
              </div>

              {/* Submit CTA */}
              <button
                type="submit"
                className="auth-submit-btn"
                disabled={isSubmitting}
              >
                {isSubmitting ? (
                  <span className="auth-spinner" />
                ) : (
                  <>
                    <span>Create Protected Account</span>
                    <Icons.ArrowRight />
                  </>
                )}
              </button>
            </form>
          )}
        </div>
      </section>

      {/* =========================================
          FORGOT PASSWORD MODAL
          ========================================= */}
      {showForgotModal && (
        <div
          className="auth-modal-backdrop"
          onClick={() => setShowForgotModal(false)}
        >
          <div
            className="auth-modal-content"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="auth-modal-header">
              <div>
                <h3 className="auth-form-title" style={{ fontSize: 20 }}>
                  Reset Password
                </h3>
                <p className="auth-form-subtitle" style={{ fontSize: 13 }}>
                  Enter your registered email to receive access instructions.
                </p>
              </div>
              <button
                type="button"
                className="auth-modal-close"
                onClick={() => setShowForgotModal(false)}
              >
                <Icons.Close />
              </button>
            </div>

            <form onSubmit={handleForgotPasswordSubmit}>
              <div className="auth-field-group">
                <label className="auth-field-label">Email address</label>
                <div className="auth-input-container">
                  <span className="auth-input-icon">
                    <Icons.Mail />
                  </span>
                  <input
                    type="email"
                    value={forgotEmail}
                    onChange={(e) => setForgotEmail(e.target.value)}
                    placeholder="Enter your email"
                    autoFocus
                    required
                  />
                </div>
              </div>

              <div
                style={{
                  background: "#f2f8fc",
                  border: "1px solid #dce8f2",
                  borderRadius: 12,
                  padding: "12px 14px",
                  fontSize: 12,
                  color: "#5c7e9f",
                  marginBottom: 20,
                  lineHeight: 1.5,
                }}
              >
                <b style={{ color: "#143f73" }}>Demo Environment Note:</b>
                <br />
                All demo accounts (Tenant, Landlord, Mediator, Admin) use the
                password <code>demo123</code>.
              </div>

              <button type="submit" className="auth-submit-btn">
                Send Reset Link
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Render Toast inside authentication screen so notifications are visible */}
      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}
