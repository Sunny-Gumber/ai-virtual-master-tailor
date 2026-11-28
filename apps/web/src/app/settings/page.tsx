"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, ShieldCheck } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type { AuditLogEntry, SkillLevel, UnitCode } from "@/lib/types";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [skillLevel, setSkillLevel] = useState<SkillLevel>("complete_beginner");
  const [preferredUnit, setPreferredUnit] = useState<UnitCode>("in");
  const [preferredLanguage, setPreferredLanguage] = useState<"en" | "hi" | "hinglish">("en");
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLogEntry[]>([]);

  useEffect(() => {
    if (!user) return;
    setFullName(user.full_name);
    setBusinessName(user.business_name || "");
    setSkillLevel(user.skill_level);
    setPreferredUnit(user.preferred_unit);
    setPreferredLanguage(user.preferred_language);
    api.listMyAuditLogs(30).then(setAuditLogs).catch(() => {});
  }, [user]);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSavedMsg(null);
    setError(null);
    try {
      await api.updateMe({
        full_name: fullName,
        business_name: businessName || null,
        skill_level: skillLevel,
        preferred_unit: preferredUnit,
        preferred_language: preferredLanguage,
      });
      await refreshUser();
      setAuditLogs(await api.listMyAuditLogs(30));
      setSavedMsg("Profile preferences updated.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not update profile.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
            Profile, Preferences &amp; Audit Log
          </h1>
          <p className="mt-1 text-sm text-[#665D54]">
            Customize your default tape unit, skill level, and review your account security audit
            trail.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-5">
            <form onSubmit={handleSave} className="atelier-card space-y-4 p-5">
              <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                Tailor Account Settings
              </h2>

              <div>
                <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Full Name
                </label>
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="atelier-input"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Boutique / Studio Name
                </label>
                <input
                  type="text"
                  value={businessName}
                  onChange={(e) => setBusinessName(e.target.value)}
                  className="atelier-input"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Default Unit
                  </label>
                  <select
                    value={preferredUnit}
                    onChange={(e) => setPreferredUnit(e.target.value as UnitCode)}
                    className="atelier-input"
                  >
                    <option value="in">Inches (in)</option>
                    <option value="cm">Centimetres (cm)</option>
                  </select>
                </div>

                <div>
                  <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Language
                  </label>
                  <select
                    value={preferredLanguage}
                    onChange={(e) => setPreferredLanguage(e.target.value as "en" | "hi" | "hinglish")}
                    className="atelier-input"
                  >
                    <option value="en">English</option>
                    <option value="hinglish">Hinglish</option>
                    <option value="hi">Hindi</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Experience Level (NAVIC)
                </label>
                <select
                  value={skillLevel}
                  onChange={(e) => setSkillLevel(e.target.value as SkillLevel)}
                  className="atelier-input"
                >
                  <option value="complete_beginner">Complete Beginner</option>
                  <option value="basic_cutting">Basic Cutting</option>
                  <option value="basic_stitching">Basic Stitching</option>
                  <option value="experienced_tailor">Experienced Tailor</option>
                </select>
              </div>

              {savedMsg && (
                <p className="flex items-center gap-1.5 rounded-xl bg-sage-50 px-3 py-2 text-xs font-semibold text-sage-700">
                  <CheckCircle2 className="h-4 w-4" />
                  {savedMsg}
                </p>
              )}
              {error && (
                <p className="rounded-xl bg-red-50 px-3 py-2 text-xs text-red-800">{error}</p>
              )}

              <button type="submit" disabled={saving} className="atelier-btn-primary w-full">
                {saving ? "Saving…" : "Save Preferences"}
              </button>
            </form>
          </div>

          <div className="lg:col-span-7">
            <div className="atelier-card p-5">
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                  Account Security &amp; Audit Log
                </h2>
                <span className="inline-flex items-center gap-1 rounded-full bg-sage-50 px-2.5 py-1 text-[11px] font-semibold text-sage-700">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Role: {user?.role}
                </span>
              </div>
              <p className="mt-1 text-xs text-[#665D54]">
                Every sign-in, customer update, measurement edit, and export is automatically logged.
              </p>

              <div className="mt-4 max-h-[420px] overflow-y-auto divide-y divide-linen-200">
                {auditLogs.map((log) => (
                  <div key={log.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5 text-xs">
                    <div>
                      <span className="rounded-md bg-linen-100 px-2 py-0.5 font-mono font-semibold text-indigoTailor-900">
                        {log.action}
                      </span>
                      <span className="ml-2 text-[#665D54]">{log.resource_type}</span>
                    </div>
                    <time className="tabular-nums text-[#8A7F73]">
                      {new Date(log.created_at).toLocaleString()}
                    </time>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
