import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Compass,
  FileSearch,
  History,
  Home,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Scale,
  Settings,
  ShieldCheck,
  Sun,
  X,
} from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";
import type { ProviderStatus } from "../types";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: Home, protected: false },
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard, protected: true },
  { to: "/analyze", label: "Analyze Article", icon: FileSearch, protected: false },
  { to: "/claim-checker", label: "Claim Checker", icon: ShieldCheck, protected: false },
  { to: "/explorer", label: "News Explorer", icon: Compass, protected: false },
  { to: "/history", label: "Analysis History", icon: History, protected: true },
  { to: "/settings", label: "Settings & Profile", icon: Settings, protected: true },
];

export function AppLayout() {
  const { user, theme, toggleTheme, logout } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const { data: providers } = useQuery({
    queryKey: ["system-providers"],
    queryFn: () => apiRequest<ProviderStatus>("/system/providers"),
    staleTime: 60_000,
  });

  const handleLogout = async () => {
    await logout();
    notify("info", "Signed out of TruthTrack.");
    navigate("/");
  };

  const visibleNav = NAV_ITEMS.filter((item) => !item.protected || Boolean(user));

  const renderLinks = (onNavigate?: () => void) => (
    <nav className="flex-1 px-2.5 py-3 space-y-1" aria-label="Workspace navigation">
      {visibleNav.map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            onClick={onNavigate}
            title={collapsed ? item.label : undefined}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded text-sm font-medium transition-colors ${
                isActive
                  ? "bg-[var(--tt-primary)] text-[#FFFCF6]"
                  : "text-[var(--tt-text)] hover:bg-[var(--tt-surface-muted)]"
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            {!collapsed && <span className="truncate">{item.label}</span>}
          </NavLink>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen flex bg-[var(--tt-bg)] text-[var(--tt-text)]">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden md:flex flex-col border-r border-[var(--tt-border)] bg-[var(--tt-surface)] transition-all duration-200 shrink-0 no-print ${
          collapsed ? "w-16" : "w-60"
        }`}
      >
        <div className="h-14 px-3.5 border-b border-[var(--tt-border)] flex items-center justify-between gap-2">
          <Link to="/" className="flex items-center gap-2 overflow-hidden">
            <div className="w-8 h-8 rounded bg-[var(--tt-primary)] text-[#FFFCF6] flex items-center justify-center shrink-0">
              <Scale className="w-4 h-4" />
            </div>
            {!collapsed && (
              <div className="leading-tight">
                <span className="font-editorial font-bold text-base tracking-tight block">TruthTrack</span>
                <span className="text-[10px] uppercase tracking-widest text-[var(--tt-secondary)] font-semibold block">
                  Editorial Desk
                </span>
              </div>
            )}
          </Link>
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="p-1.5 rounded text-[var(--tt-muted)] hover:bg-[var(--tt-surface-muted)] hover:text-[var(--tt-text)]"
          >
            {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
          </button>
        </div>

        {renderLinks()}

        <div className="p-3 border-t border-[var(--tt-border)] space-y-2">
          {user ? (
            <>
              {!collapsed && (
                <div className="px-2 py-1.5 rounded bg-[var(--tt-surface-muted)] text-xs">
                  <p className="font-semibold truncate">{user.profile.full_name || user.username}</p>
                  <p className="text-[var(--tt-muted)] truncate">{user.email}</p>
                </div>
              )}
              <button
                type="button"
                onClick={handleLogout}
                title="Sign out"
                className="w-full flex items-center gap-2.5 px-3 py-2 rounded text-sm text-[var(--tt-danger)] hover:bg-[var(--tt-danger-soft)]"
              >
                <LogOut className="w-4 h-4 shrink-0" />
                {!collapsed && <span>Sign Out</span>}
              </button>
            </>
          ) : (
            <Link
              to="/login"
              className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded text-sm tt-btn-primary"
            >
              <LogIn className="w-4 h-4 shrink-0" />
              {!collapsed && <span>Sign In</span>}
            </Link>
          )}
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div className="fixed inset-0 bg-black/40" onClick={() => setMobileOpen(false)} />
          <div className="relative w-64 max-w-[80vw] bg-[var(--tt-surface)] border-r border-[var(--tt-border)] flex flex-col h-full z-10">
            <div className="h-14 px-4 border-b border-[var(--tt-border)] flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Scale className="w-5 h-5 text-[var(--tt-primary)]" />
                <span className="font-editorial font-bold text-lg">TruthTrack</span>
              </div>
              <button type="button" onClick={() => setMobileOpen(false)} aria-label="Close navigation">
                <X className="w-5 h-5" />
              </button>
            </div>
            {renderLinks(() => setMobileOpen(false))}
            <div className="p-3 border-t border-[var(--tt-border)]">
              {user ? (
                <button
                  type="button"
                  onClick={() => {
                    setMobileOpen(false);
                    void handleLogout();
                  }}
                  className="w-full flex items-center gap-2 px-3 py-2 rounded text-sm text-[var(--tt-danger)]"
                >
                  <LogOut className="w-4 h-4" />
                  Sign Out
                </button>
              ) : (
                <Link
                  to="/login"
                  onClick={() => setMobileOpen(false)}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded text-sm tt-btn-primary"
                >
                  <LogIn className="w-4 h-4" />
                  Sign In
                </Link>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-[var(--tt-border)] bg-[var(--tt-surface)] px-4 sm:px-6 flex items-center justify-between gap-3 no-print">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
              className="md:hidden p-1.5 rounded text-[var(--tt-text)] hover:bg-[var(--tt-surface-muted)]"
            >
              <Menu className="w-5 h-5" />
            </button>
            <span className="text-xs sm:text-sm text-[var(--tt-muted)] truncate">
              Question Every Claim. Discover the Truth.
            </span>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            {providers?.demo_mode && (
              <Link
                to="/settings"
                title="Running in Local/Demo Mode with curated primary-source corpus. Configure API keys in backend .env for live external providers."
                className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded border border-[var(--tt-secondary)]/40 bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] text-xs font-semibold"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--tt-secondary)]" />
                Demo / Local Corpus Mode
              </Link>
            )}

            <button
              type="button"
              onClick={toggleTheme}
              aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
              className="p-2 rounded border border-[var(--tt-border)] hover:bg-[var(--tt-surface-muted)] text-[var(--tt-text)]"
            >
              {theme === "light" ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>

            {!user && (
              <Link to="/register" className="hidden sm:inline-flex tt-btn-primary px-3 py-1.5 text-xs">
                Create Account
              </Link>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
