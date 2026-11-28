import React from "react";
import Link from "next/link";
import { ShieldCheck } from "lucide-react";

export default function PrivacyPolicyPage() {
  return (
    <main className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
      <div className="atelier-card space-y-5 p-6 sm:p-8">
        <div className="flex items-center gap-2 text-sage-700">
          <ShieldCheck className="h-5 w-5" />
          <span className="text-xs font-bold uppercase tracking-wide">Privacy &amp; Data Isolation</span>
        </div>
        <h1 className="font-serif text-3xl font-bold text-indigoTailor-900">Privacy Policy</h1>
        <p className="text-sm leading-relaxed text-[#574E45]">
          Customer body measurements are personal and sensitive. AI Virtual Master Tailor enforces
          strict account-level isolation: every customer profile, measurement record, custom field,
          and history snapshot belongs exclusively to the authenticated tailor account that created
          it.
        </p>
        <ul className="list-disc space-y-2 pl-5 text-sm text-[#574E45]">
          <li>Customer measurements are never exposed publicly or indexed by search engines.</li>
          <li>Passwords are protected using Argon2id cryptographic hashing.</li>
          <li>All authentication, customer modifications, measurement updates, and exports are recorded in an append-only audit log.</li>
          <li>Raw body measurements entered by the tailor are never silently modified.</li>
        </ul>
        <div className="pt-2">
          <Link href="/" className="atelier-btn-secondary">
            Back to Studio
          </Link>
        </div>
      </div>
    </main>
  );
}
