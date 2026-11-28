"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { CheckCircle2, Lock, Ruler, ShieldCheck, Users } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type { UnitCode } from "@/lib/types";
import { useAuth } from "@/components/AuthContext";

export default function HomePage() {
  const { user, loading, setSession } = useAuth();
  const router = useRouter();

  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [role, setRole] = useState<"tailor" | "boutique_staff" | "learner">("tailor");
  const [skillLevel, setSkillLevel] = useState("complete_beginner");
  const [preferredUnit, setPreferredUnit] = useState<UnitCode>("in");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading && user) {
      router.replace("/customers");
    }
  }, [loading, user, router]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const resp =
        mode === "login"
          ? await api.login(email, password)
          : await api.register({
              email,
              password,
              full_name: fullName,
              role,
              skill_level: skillLevel,
              preferred_unit: preferredUnit,
              preferred_language: "en",
              business_name: businessName || undefined,
            });
      setSession(resp);
      router.push("/customers");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to connect to the server.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-linen-100">
      <div className="mx-auto grid min-h-screen max-w-6xl grid-cols-1 items-center gap-8 px-4 py-8 sm:px-6 lg:grid-cols-12 lg:py-12">
        {/* Left: Clear, Warm Atelier Introduction */}
        <section className="space-y-6 lg:col-span-7">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-linen-300 bg-white px-4 py-1.5 text-xs font-semibold text-indigoTailor-800 shadow-sm">
            <Ruler className="h-4 w-4 text-sindoor-600" />
            <span>AI Virtual Master Tailor · Measurement Studio</span>
          </div>

          <div className="space-y-3">
            <h1 className="font-serif text-3xl font-bold leading-tight tracking-tight text-indigoTailor-900 sm:text-4xl lg:text-[42px]">
              Accurate customer measurements, organized like a master tailor&apos;s diary.
            </h1>
            <p className="max-w-xl text-base leading-relaxed text-[#574E45]">
              Designed for home-based tailors, boutiques, and complete beginners. Record raw body
              measurements cleanly separated from garment lengths, wearing ease, and design ease —
              with Front, Back, and Side tape-placement guides.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {[
              {
                icon: Ruler,
                title: "Inches & Centimetres",
                desc: "Switch units live without rounding drift. Raw values are never silently altered.",
              },
              {
                icon: CheckCircle2,
                title: "4-Part Tailoring Separation",
                desc: "Keep Body, Garment Lengths, Wearing Ease, and Design Ease clearly separated.",
              },
              {
                icon: Users,
                title: "Full Measurement History",
                desc: "Save multiple records per customer and track every fitting change over time.",
              },
              {
                icon: ShieldCheck,
                title: "Private Customer Isolation",
                desc: "Your customers and their measurements stay strictly private to your account.",
              },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.title} className="atelier-card flex items-start gap-3 p-4">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-sindoor-50 text-sindoor-600">
                    <Icon className="h-4 w-4" />
                  </div>
                  <div>
                    <h2 className="text-sm font-bold text-indigoTailor-900">{item.title}</h2>
                    <p className="mt-0.5 text-xs leading-relaxed text-[#665D54]">{item.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Right: Clean Sign-In / Register Card */}
        <section className="lg:col-span-5">
          <div className="atelier-card p-6 sm:p-7">
            <div className="mb-5 grid grid-cols-2 rounded-xl border border-linen-300 bg-linen-100 p-1">
              <button
                type="button"
                id="tab-login"
                onClick={() => {
                  setMode("login");
                  setError(null);
                }}
                className={`min-h-[40px] rounded-lg text-sm font-semibold transition-colors ${
                  mode === "login"
                    ? "bg-white text-indigoTailor-900 shadow-sm"
                    : "text-[#665D54] hover:text-indigoTailor-900"
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                id="tab-register"
                onClick={() => {
                  setMode("register");
                  setError(null);
                }}
                className={`min-h-[40px] rounded-lg text-sm font-semibold transition-colors ${
                  mode === "register"
                    ? "bg-white text-indigoTailor-900 shadow-sm"
                    : "text-[#665D54] hover:text-indigoTailor-900"
                }`}
              >
                Create Account
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === "register" && (
                <>
                  <div>
                    <label htmlFor="input-full-name" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Your Full Name
                    </label>
                    <input
                      id="input-full-name"
                      type="text"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="e.g., Sunita Sharma"
                      className="atelier-input"
                    />
                  </div>

                  <div>
                    <label htmlFor="input-business-name" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Boutique / Home Studio Name <span className="font-normal text-[#665D54]">(optional)</span>
                    </label>
                    <input
                      id="input-business-name"
                      type="text"
                      value={businessName}
                      onChange={(e) => setBusinessName(e.target.value)}
                      placeholder="e.g., Sunita Ladies Tailoring"
                      className="atelier-input"
                    />
                  </div>
                </>
              )}

              <div>
                <label htmlFor="input-email" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Email Address
                </label>
                <input
                  id="input-email"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="tailor@example.com"
                  className="atelier-input"
                />
              </div>

              <div>
                <label htmlFor="input-password" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Password
                </label>
                <input
                  id="input-password"
                  type="password"
                  required
                  minLength={8}
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="At least 8 characters with letters & numbers"
                  className="atelier-input"
                />
              </div>

              {mode === "register" && (
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div>
                    <label htmlFor="select-role" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Account Type
                    </label>
                    <select
                      id="select-role"
                      value={role}
                      onChange={(e) => setRole(e.target.value as "tailor" | "boutique_staff" | "learner")}
                      className="atelier-input"
                    >
                      <option value="tailor">Home / Master Tailor</option>
                      <option value="learner">Beginner / Student</option>
                      <option value="boutique_staff">Boutique Staff</option>
                    </select>
                  </div>

                  <div>
                    <label htmlFor="select-unit" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Preferred Tape Unit
                    </label>
                    <select
                      id="select-unit"
                      value={preferredUnit}
                      onChange={(e) => setPreferredUnit(e.target.value as UnitCode)}
                      className="atelier-input"
                    >
                      <option value="in">Inches (in)</option>
                      <option value="cm">Centimetres (cm)</option>
                    </select>
                  </div>

                  <div className="sm:col-span-2">
                    <label htmlFor="select-skill" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Tailoring Experience
                    </label>
                    <select
                      id="select-skill"
                      value={skillLevel}
                      onChange={(e) => setSkillLevel(e.target.value)}
                      className="atelier-input"
                    >
                      <option value="complete_beginner">I am a complete beginner</option>
                      <option value="basic_cutting">I know basic cutting</option>
                      <option value="basic_stitching">I know basic stitching</option>
                      <option value="experienced_tailor">I am an experienced tailor</option>
                    </select>
                  </div>
                </div>
              )}

              {error && (
                <div
                  role="alert"
                  className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs font-medium text-red-800"
                >
                  {error}
                </div>
              )}

              <button
                type="submit"
                id="btn-auth-submit"
                disabled={submitting}
                className="atelier-btn-primary w-full"
              >
                <Lock className="h-4 w-4" />
                {submitting
                  ? "Please wait…"
                  : mode === "login"
                    ? "Sign In to Studio"
                    : "Create Free Tailor Account"}
              </button>
            </form>

            <p className="mt-4 text-center text-[11px] text-[#665D54]">
              By continuing you agree to our{" "}
              <Link href="/privacy" className="font-semibold text-indigoTailor-800 underline">
                Privacy Policy
              </Link>{" "}
              and{" "}
              <Link href="/terms" className="font-semibold text-indigoTailor-800 underline">
                Terms
              </Link>
              .
            </p>
          </div>
        </section>
      </div>
    </div>
  );
}
