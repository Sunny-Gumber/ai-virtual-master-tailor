"use client";

import React, { useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  GraduationCap,
  LogOut,
  MessageSquareHeart,
  Ruler,
  Scissors,
  Settings,
  ShieldCheck,
  SlidersHorizontal,
  Users,
} from "lucide-react";
import { useAuth } from "./AuthContext";

const NAV_ITEMS = [
  { href: "/studio", label: "Cut & Stitch", icon: Scissors },
  { href: "/learn", label: "Learn", icon: GraduationCap },
  { href: "/assistant", label: "AI Tailor", icon: MessageSquareHeart },
  { href: "/customers", label: "Customers", icon: Users },
  { href: "/custom-fields", label: "Custom Fields", icon: SlidersHorizontal, desktopOnly: true },
  { href: "/settings", label: "Profile", icon: Settings },
];

export function AppShell({
  children,
  requireAuth = true,
}: {
  children: React.ReactNode;
  requireAuth?: boolean;
}) {
  const { user, loading, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (requireAuth && !loading && !user) {
      router.replace("/");
    }
  }, [requireAuth, loading, user, router]);

  if (requireAuth && (loading || !user)) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-linen-100 px-4">
        <div className="atelier-card flex items-center gap-3 px-6 py-4 text-sm font-medium text-indigoTailor-800">
          <Scissors className="h-5 w-5 animate-pulse text-sindoor-600" />
          <span>Opening your tailoring studio…</span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col pb-20 md:pb-0">
      {/* Top Atelier Header */}
      <header className="sticky top-0 z-30 border-b border-linen-300 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <Link href={user ? "/customers" : "/"} className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-sindoor-600 text-white shadow-sm">
              <Ruler className="h-5 w-5" />
            </div>
            <div>
              <p className="font-serif text-base font-bold leading-tight text-indigoTailor-900 sm:text-lg">
                Master Tailor Studio
              </p>
              <p className="text-[11px] font-medium text-[#665D54]">
                Customer &amp; Measurement Management
              </p>
            </div>
          </Link>

          {user && (
            <>
              <nav className="hidden items-center gap-1 md:flex" aria-label="Primary Navigation">
                {NAV_ITEMS.map((item) => {
                  const Icon = item.icon;
                  const active = pathname.startsWith(item.href);
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`inline-flex min-h-[40px] items-center gap-2 rounded-xl px-3.5 py-2 text-sm font-semibold transition-colors ${
                        active
                          ? "bg-sindoor-50 text-sindoor-700"
                          : "text-indigoTailor-800 hover:bg-linen-100"
                      }`}
                    >
                      <Icon className="h-4 w-4" />
                      {item.label}
                    </Link>
                  );
                })}
              </nav>

              <div className="flex items-center gap-3">
                <div className="hidden text-right sm:block">
                  <p className="text-sm font-semibold leading-tight text-indigoTailor-900">
                    {user.full_name}
                  </p>
                  <p className="text-xs capitalize text-[#665D54]">
                    {user.role.replace("_", " ")} · Default {user.preferred_unit}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    logout();
                    router.push("/");
                  }}
                  id="btn-logout"
                  className="inline-flex min-h-[40px] items-center gap-1.5 rounded-xl border border-linen-300 px-3 py-2 text-xs font-semibold text-indigoTailor-800 transition-colors hover:bg-linen-100"
                >
                  <LogOut className="h-4 w-4" />
                  <span className="hidden sm:inline">Sign Out</span>
                </button>
              </div>
            </>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-5 sm:px-6 sm:py-7">
        {children}
      </main>

      {/* Subtle Footer */}
      <footer className="hidden border-t border-linen-300 bg-white/70 py-4 text-xs text-[#665D54] md:block">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-6">
          <span className="inline-flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4 text-sage-600" />
            Private account isolation — customer measurements are never shared publicly.
          </span>
          <div className="flex items-center gap-4">
            <Link href="/privacy" className="hover:text-sindoor-600 hover:underline">
              Privacy Policy
            </Link>
            <Link href="/terms" className="hover:text-sindoor-600 hover:underline">
              Terms &amp; Conditions
            </Link>
          </div>
        </div>
      </footer>

      {/* Mobile Bottom Navigation */}
      {user && (
        <nav
          aria-label="Mobile Navigation"
          className="fixed bottom-0 left-0 right-0 z-30 border-t border-linen-300 bg-white/95 backdrop-blur md:hidden"
        >
          <div className="grid grid-cols-5">
            {NAV_ITEMS.filter((item) => !item.desktopOnly).map((item) => {
              const Icon = item.icon;
              const active = pathname.startsWith(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex min-h-[58px] flex-col items-center justify-center gap-1 text-[10px] font-semibold ${
                    active ? "text-sindoor-600" : "text-[#665D54]"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        </nav>
      )}
    </div>
  );
}
