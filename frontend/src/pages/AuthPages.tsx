import React, { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Lock, Mail, Scale, User as UserIcon } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";

export function LoginPage() {
  const { login } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from || "/dashboard";

  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!identifier.trim() || !password) {
      setError("Please enter your email/username and password.");
      return;
    }
    setSubmitting(true);
    try {
      await login(identifier.trim(), password);
      notify("success", "Signed in to TruthTrack.");
      navigate(from, { replace: true });
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Sign-in failed.";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = () => {
    setIdentifier("demo@truthtrack.local");
    setPassword("TruthTrack2026!");
    setError("");
  };

  return (
    <div className="min-h-screen bg-[var(--tt-bg)] flex items-center justify-center p-4">
      <div className="tt-card w-full max-w-md p-6 sm:p-8 space-y-5">
        <div className="flex items-center justify-between">
          <Link to="/" className="inline-flex items-center gap-2">
            <div className="w-8 h-8 rounded bg-[var(--tt-primary)] text-[#FFFCF6] flex items-center justify-center">
              <Scale className="w-4 h-4" />
            </div>
            <span className="font-editorial font-bold text-xl">TruthTrack</span>
          </Link>
          <Link to="/" className="text-xs text-[var(--tt-muted)] hover:text-[var(--tt-text)]">
            Back to Home
          </Link>
        </div>

        <div>
          <h1 className="font-editorial text-2xl font-bold">Sign In to Editorial Desk</h1>
          <p className="text-sm text-[var(--tt-muted)] mt-1">Access your private verification history, dashboard, and saved reports.</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <label htmlFor="login-identifier" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)]">
              Email or Username
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]" />
              <input
                id="login-identifier"
                type="text"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="analyst@newsroom.org"
                className="tt-input w-full pl-9 pr-3 py-2 text-sm"
                required
              />
            </div>
          </div>

          <div className="space-y-1.5">
            <label htmlFor="login-password" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)]">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]" />
              <input
                id="login-password"
                type={showPw ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                className="tt-input w-full pl-9 pr-9 py-2 text-sm"
                required
              />
              <button
                type="button"
                onClick={() => setShowPw((s) => !s)}
                aria-label={showPw ? "Hide password" : "Show password"}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]"
              >
                {showPw ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {error && (
            <div role="alert" className="text-xs text-[var(--tt-danger)] bg-[var(--tt-danger-soft)] px-3 py-2 rounded">
              {error}
            </div>
          )}

          <button type="submit" disabled={submitting} className="tt-btn-primary w-full py-2.5 text-sm">
            {submitting ? "Signing In..." : "Sign In"}
          </button>
        </form>

        <div className="pt-2 border-t border-[var(--tt-border)] space-y-3">
          <button
            type="button"
            onClick={fillDemo}
            className="tt-btn-secondary w-full py-2 text-xs font-semibold"
          >
            Fill Demo Analyst Credentials (demo@truthtrack.local)
          </button>
          <p className="text-xs text-center text-[var(--tt-muted)]">
            New to TruthTrack?{" "}
            <Link to="/register" className="font-semibold text-[var(--tt-primary)] hover:underline">
              Create an Account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const { register } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [fullName, setFullName] = useState("");
  const [organization, setOrganization] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPw, setConfirmPw] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError("Please enter a valid email address.");
      return;
    }
    if (!/^[a-zA-Z0-9_.-]{3,50}$/.test(username.trim())) {
      setError("Username must be 3-50 characters (letters, numbers, _, ., -).");
      return;
    }
    if (password.length < 8 || !/[A-Z]/.test(password) || !/[a-z]/.test(password) || !/[0-9]/.test(password)) {
      setError("Password must be at least 8 characters with uppercase, lowercase, and a number.");
      return;
    }
    if (password !== confirmPw) {
      setError("Passwords do not match.");
      return;
    }

    setSubmitting(true);
    try {
      await register({
        email: email.trim(),
        username: username.trim(),
        password,
        full_name: fullName.trim(),
        organization: organization.trim(),
      });
      notify("success", "Account created! Welcome to TruthTrack.");
      navigate("/dashboard", { replace: true });
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Registration failed.";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--tt-bg)] flex items-center justify-center p-4">
      <div className="tt-card w-full max-w-md p-6 sm:p-8 space-y-5">
        <div className="flex items-center justify-between">
          <Link to="/" className="inline-flex items-center gap-2">
            <div className="w-8 h-8 rounded bg-[var(--tt-primary)] text-[#FFFCF6] flex items-center justify-center">
              <Scale className="w-4 h-4" />
            </div>
            <span className="font-editorial font-bold text-xl">TruthTrack</span>
          </Link>
          <Link to="/" className="text-xs text-[var(--tt-muted)] hover:text-[var(--tt-text)]">
            Back to Home
          </Link>
        </div>

        <div>
          <h1 className="font-editorial text-2xl font-bold">Create Researcher Account</h1>
          <p className="text-sm text-[var(--tt-muted)] mt-1">Save private fact-check dossiers, track trends, and export reports.</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3.5">
          <div className="grid sm:grid-cols-2 gap-3">
            <div>
              <label htmlFor="reg-fullname" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                Full Name
              </label>
              <input
                id="reg-fullname"
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Jane Doe"
                className="tt-input w-full px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="reg-org" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                Organization
              </label>
              <input
                id="reg-org"
                type="text"
                value={organization}
                onChange={(e) => setOrganization(e.target.value)}
                placeholder="Newsroom / Lab"
                className="tt-input w-full px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label htmlFor="reg-email" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Email Address *
            </label>
            <input
              id="reg-email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@organization.org"
              className="tt-input w-full px-3 py-2 text-sm"
              required
            />
          </div>

          <div>
            <label htmlFor="reg-username" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Username *
            </label>
            <div className="relative">
              <UserIcon className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]" />
              <input
                id="reg-username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="editorial_analyst"
                className="tt-input w-full pl-9 pr-3 py-2 text-sm"
                required
              />
            </div>
          </div>

          <div>
            <label htmlFor="reg-password" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Password *
            </label>
            <input
              id="reg-password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Min 8 chars, upper, lower, digit"
              className="tt-input w-full px-3 py-2 text-sm"
              required
            />
          </div>

          <div>
            <label htmlFor="reg-confirm" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Confirm Password *
            </label>
            <input
              id="reg-confirm"
              type="password"
              value={confirmPw}
              onChange={(e) => setConfirmPw(e.target.value)}
              placeholder="Repeat password"
              className="tt-input w-full px-3 py-2 text-sm"
              required
            />
          </div>

          {error && (
            <div role="alert" className="text-xs text-[var(--tt-danger)] bg-[var(--tt-danger-soft)] px-3 py-2 rounded">
              {error}
            </div>
          )}

          <button type="submit" disabled={submitting} className="tt-btn-primary w-full py-2.5 text-sm">
            {submitting ? "Creating Account..." : "Create Account"}
          </button>
        </form>

        <p className="text-xs text-center text-[var(--tt-muted)] pt-2 border-t border-[var(--tt-border)]">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-[var(--tt-primary)] hover:underline">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
