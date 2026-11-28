import React from "react";
import Link from "next/link";

export default function TermsPage() {
  return (
    <main className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
      <div className="atelier-card space-y-5 p-6 sm:p-8">
        <h1 className="font-serif text-3xl font-bold text-indigoTailor-900">Terms &amp; Conditions</h1>
        <p className="text-sm leading-relaxed text-[#574E45]">
          AI Virtual Master Tailor provides digital measurement management and tailoring workflow
          tools. Account holders are responsible for obtaining customer consent before storing
          personal measurements and for reviewing any consistency warnings before cutting fabric.
        </p>
        <p className="text-sm leading-relaxed text-[#574E45]">
          Inconsistency warnings are advisory only; the system never silently overrides entered
          customer measurements.
        </p>
        <div className="pt-2">
          <Link href="/" className="atelier-btn-secondary">
            Back to Studio
          </Link>
        </div>
      </div>
    </main>
  );
}
