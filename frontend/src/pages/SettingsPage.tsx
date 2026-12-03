import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Download, Key, Save, Server, Trash2, User as UserIcon } from "lucide-react";
import { apiRequest } from "../api/client";
import { ConfirmDialog } from "../components/ConfirmDialog";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";
import type { ProviderStatus, User } from "../types";

export function SettingsPage() {
  const { user, refreshUser, logout, setThemeLocal } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState(user?.profile.full_name || "");
  const [organization, setOrganization] = useState(user?.profile.organization || "");
  const [bio, setBio] = useState(user?.profile.bio || "");
  const [avatarUrl, setAvatarUrl] = useState(user?.profile.avatar_url || "");

  const [theme, setTheme] = useState<"light" | "dark">(user?.settings.theme || "light");
  const [emailNotif, setEmailNotif] = useState(user?.settings.email_notifications ?? true);
  const [weeklyDigest, setWeeklyDigest] = useState(user?.settings.weekly_digest ?? false);
  const [saveHistory, setSaveHistory] = useState(user?.settings.save_history_default ?? true);
  const [shareMetrics, setShareMetrics] = useState(user?.settings.share_anonymized_metrics ?? false);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmDeleteOpen, setConfirmDeleteOpen] = useState(false);

  useEffect(() => {
    if (!user) return;
    setFullName(user.profile.full_name);
    setOrganization(user.profile.organization);
    setBio(user.profile.bio);
    setAvatarUrl(user.profile.avatar_url);
    setTheme(user.settings.theme);
    setEmailNotif(user.settings.email_notifications);
    setWeeklyDigest(user.settings.weekly_digest);
    setSaveHistory(user.settings.save_history_default);
    setShareMetrics(user.settings.share_anonymized_metrics);
  }, [user]);

  const { data: providers } = useQuery({
    queryKey: ["system-providers"],
    queryFn: () => apiRequest<ProviderStatus>("/system/providers"),
  });

  const profileMut = useMutation({
    mutationFn: () =>
      apiRequest<User>("/auth/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: fullName,
          organization,
          bio,
          avatar_url: avatarUrl,
        }),
      }),
    onSuccess: async () => {
      await refreshUser();
      notify("success", "Profile updated.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const settingsMut = useMutation({
    mutationFn: () =>
      apiRequest<User>("/auth/settings", {
        method: "PUT",
        body: JSON.stringify({
          theme,
          email_notifications: emailNotif,
          weekly_digest: weeklyDigest,
          save_history_default: saveHistory,
          share_anonymized_metrics: shareMetrics,
        }),
      }),
    onSuccess: async (updated) => {
      setThemeLocal(updated.settings.theme);
      await refreshUser();
      notify("success", "Preferences saved to database.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const pwMut = useMutation({
    mutationFn: () =>
      apiRequest("/auth/password", {
        method: "PUT",
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
      }),
    onSuccess: () => {
      setCurrentPassword("");
      setNewPassword("");
      notify("success", "Password changed successfully.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const deleteAccountMut = useMutation({
    mutationFn: () => apiRequest("/auth/account", { method: "DELETE" }),
    onSuccess: async () => {
      await logout();
      notify("info", "Account permanently deleted.");
      navigate("/");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const handleExportData = async () => {
    try {
      const data = await apiRequest<Record<string, unknown>>("/auth/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `truthtrack-export-${user?.username || "user"}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      notify("success", "Account archive downloaded.");
    } catch (err) {
      notify("error", err instanceof Error ? err.message : "Export failed.");
    }
  };

  const handleAvatarFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 400 * 1024) {
      notify("error", "Profile image must be under 400 KB.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") setAvatarUrl(reader.result);
    };
    reader.readAsDataURL(file);
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Account &amp; Integrations</p>
        <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-0.5">Settings &amp; Profile</h1>
      </div>

      {/* Profile Section */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          profileMut.mutate();
        }}
        className="tt-card p-5 space-y-4"
      >
        <div className="flex items-center gap-2 border-b border-[var(--tt-border)] pb-2.5">
          <UserIcon className="w-4 h-4 text-[var(--tt-primary)]" />
          <h2 className="font-editorial text-lg font-bold">Researcher Profile</h2>
        </div>

        <div className="flex flex-wrap items-center gap-4">
          <div className="w-16 h-16 rounded-full border border-[var(--tt-border)] bg-[var(--tt-surface-muted)] overflow-hidden flex items-center justify-center font-editorial text-xl font-bold text-[var(--tt-primary)]">
            {avatarUrl ? (
              <img src={avatarUrl} alt="Profile avatar" className="w-full h-full object-cover" />
            ) : (
              (fullName || user?.username || "T").slice(0, 2).toUpperCase()
            )}
          </div>
          <div className="space-y-1.5">
            <label className="tt-btn-secondary px-3 py-1.5 text-xs cursor-pointer inline-block">
              Upload Profile Photo
              <input type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={handleAvatarFile} />
            </label>
            <p className="text-[11px] text-[var(--tt-muted)]">PNG/JPG/WebP up to 400 KB, or paste an https:// image URL below.</p>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Full Name</label>
            <input type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} className="tt-input w-full px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Organization / Newsroom</label>
            <input type="text" value={organization} onChange={(e) => setOrganization(e.target.value)} className="tt-input w-full px-3 py-2 text-sm" />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Avatar URL (optional)</label>
          <input type="text" value={avatarUrl} onChange={(e) => setAvatarUrl(e.target.value)} className="tt-input w-full px-3 py-2 text-sm" />
        </div>

        <div>
          <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Editorial Bio</label>
          <textarea rows={2} value={bio} onChange={(e) => setBio(e.target.value)} className="tt-input w-full px-3 py-2 text-sm" />
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={profileMut.isPending} className="tt-btn-primary px-4 py-2 text-xs inline-flex items-center gap-1.5">
            <Save className="w-3.5 h-3.5" /> {profileMut.isPending ? "Saving..." : "Save Profile"}
          </button>
        </div>
      </form>

      {/* Preferences & Privacy */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          settingsMut.mutate();
        }}
        className="tt-card p-5 space-y-4"
      >
        <h2 className="font-editorial text-lg font-bold border-b border-[var(--tt-border)] pb-2.5">
          Appearance, Notifications &amp; Privacy
        </h2>

        <div className="grid sm:grid-cols-2 gap-4 text-sm">
          <div>
            <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Preferred Theme</label>
            <select value={theme} onChange={(e) => setTheme(e.target.value as "light" | "dark")} className="tt-input w-full px-3 py-2 text-sm">
              <option value="light">Warm Ivory (Light)</option>
              <option value="dark">Rich Charcoal (Dark)</option>
            </select>
          </div>
        </div>

        <div className="space-y-2.5 text-sm">
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={emailNotif} onChange={(e) => setEmailNotif(e.target.checked)} className="accent-[var(--tt-primary)]" />
            <span>Enable verification completion notifications</span>
          </label>
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={weeklyDigest} onChange={(e) => setWeeklyDigest(e.target.checked)} className="accent-[var(--tt-primary)]" />
            <span>Receive weekly editorial digest preference</span>
          </label>
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={saveHistory} onChange={(e) => setSaveHistory(e.target.checked)} className="accent-[var(--tt-primary)]" />
            <span>Automatically save new analyses to private history</span>
          </label>
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={shareMetrics} onChange={(e) => setShareMetrics(e.target.checked)} className="accent-[var(--tt-primary)]" />
            <span>Allow anonymized aggregate verification counts in public platform telemetry</span>
          </label>
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={settingsMut.isPending} className="tt-btn-primary px-4 py-2 text-xs inline-flex items-center gap-1.5">
            <Save className="w-3.5 h-3.5" /> Save Preferences
          </button>
        </div>
      </form>

      {/* Password Change */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          pwMut.mutate();
        }}
        className="tt-card p-5 space-y-4"
      >
        <div className="flex items-center gap-2 border-b border-[var(--tt-border)] pb-2.5">
          <Key className="w-4 h-4 text-[var(--tt-primary)]" />
          <h2 className="font-editorial text-lg font-bold">Change Password</h2>
        </div>
        <div className="grid sm:grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">Current Password</label>
            <input
              type="password"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="tt-input w-full px-3 py-2 text-sm"
              required
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[var(--tt-muted)] mb-1">New Password</label>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="Min 8 chars, upper, lower, digit"
              className="tt-input w-full px-3 py-2 text-sm"
              required
            />
          </div>
        </div>
        <div className="flex justify-end">
          <button type="submit" disabled={pwMut.isPending} className="tt-btn-secondary px-4 py-2 text-xs font-semibold">
            {pwMut.isPending ? "Updating..." : "Update Password"}
          </button>
        </div>
      </form>

      {/* Provider Integration Status */}
      {providers && (
        <div className="tt-card p-5 space-y-3">
          <div className="flex items-center justify-between border-b border-[var(--tt-border)] pb-2.5">
            <div className="flex items-center gap-2">
              <Server className="w-4 h-4 text-[var(--tt-secondary)]" />
              <h2 className="font-editorial text-lg font-bold">External API &amp; Verification Providers</h2>
            </div>
            <span className="text-xs font-mono-code px-2 py-0.5 rounded bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)]">
              {providers.demo_mode ? "DEMO / LOCAL MODE" : "LIVE PROVIDERS"}
            </span>
          </div>
          <div className="grid sm:grid-cols-2 gap-3 text-xs">
            {Object.entries(providers.providers).map(([key, info]) => (
              <div key={key} className="p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)] space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold uppercase tracking-wider">{key.replace(/_/g, " ")}</span>
                  <span
                    className={`px-1.5 py-0.5 rounded font-mono-code text-[10px] ${
                      info.configured
                        ? "bg-[var(--tt-primary-soft)] text-[var(--tt-primary)]"
                        : "bg-[var(--tt-surface-muted)] text-[var(--tt-muted)]"
                    }`}
                  >
                    {info.mode}
                  </span>
                </div>
                <p className="text-[var(--tt-muted)]">{info.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Data Export & Danger Zone */}
      <div className="tt-card p-5 flex flex-wrap items-center justify-between gap-4 border-l-4 border-l-[var(--tt-danger)]">
        <div className="space-y-1">
          <h2 className="font-editorial text-lg font-bold">Data Export &amp; Account Deletion</h2>
          <p className="text-xs text-[var(--tt-muted)]">Download all your private verification history or permanently delete your account.</p>
        </div>
        <div className="flex gap-2.5">
          <button type="button" onClick={() => void handleExportData()} className="tt-btn-secondary px-3.5 py-2 text-xs inline-flex items-center gap-1.5">
            <Download className="w-3.5 h-3.5" /> Export JSON Data
          </button>
          <button
            type="button"
            onClick={() => setConfirmDeleteOpen(true)}
            className="px-3.5 py-2 rounded text-xs font-semibold bg-[var(--tt-danger)] text-white inline-flex items-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" /> Delete Account
          </button>
        </div>
      </div>

      <ConfirmDialog
        open={confirmDeleteOpen}
        title="Permanently Delete Account"
        description="This will erase your profile, preferences, private analyses, and history forever. This action cannot be undone."
        confirmLabel="Delete My Account"
        busy={deleteAccountMut.isPending}
        onCancel={() => setConfirmDeleteOpen(false)}
        onConfirm={() => deleteAccountMut.mutate()}
      />
    </div>
  );
}
