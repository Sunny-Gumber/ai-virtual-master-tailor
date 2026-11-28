"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Archive,
  Pencil,
  Phone,
  Plus,
  Ruler,
  Search,
  Trash2,
  UserPlus,
  X,
} from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type { Customer } from "@/lib/types";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";

const GENDER_LABELS: Record<Customer["gender_preference"], string> = {
  indian_womens: "Indian Women's",
  western_womens: "Western Women's",
  mens: "Men's",
  children: "Children's",
  unisex: "Unisex / Mixed",
};

const FIT_LABELS: Record<Customer["fitting_preference"], string> = {
  snug: "Snug Fit",
  fitted: "Fitted",
  regular: "Regular Fit",
  comfort: "Comfort Fit",
  loose: "Loose / Relaxed",
};

export default function CustomersPage() {
  const { user } = useAuth();
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [error, setError] = useState<string | null>(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Customer | null>(null);
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [genderPreference, setGenderPreference] = useState<Customer["gender_preference"]>("indian_womens");
  const [ageGroup, setAgeGroup] = useState<Customer["age_group"]>("adult");
  const [fittingPreference, setFittingPreference] = useState<Customer["fitting_preference"]>("regular");
  const [fittingNotes, setFittingNotes] = useState("");
  const [saving, setSaving] = useState(false);

  const canDelete = user?.role !== "boutique_staff";

  const loadCustomers = useCallback(async (query?: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listCustomers(query);
      setCustomers(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load customers.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      void loadCustomers();
    }
  }, [user, loadCustomers]);

  function openNewModal() {
    setEditing(null);
    setFullName("");
    setPhone("");
    setEmail("");
    setGenderPreference("indian_womens");
    setAgeGroup("adult");
    setFittingPreference("regular");
    setFittingNotes("");
    setModalOpen(true);
  }

  function openEditModal(c: Customer) {
    setEditing(c);
    setFullName(c.full_name);
    setPhone(c.phone || "");
    setEmail(c.email || "");
    setGenderPreference(c.gender_preference);
    setAgeGroup(c.age_group);
    setFittingPreference(c.fitting_preference);
    setFittingNotes(c.fitting_notes || "");
    setModalOpen(true);
  }

  async function handleSaveCustomer(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      const payload = {
        full_name: fullName,
        phone: phone || null,
        email: email || null,
        gender_preference: genderPreference,
        age_group: ageGroup,
        fitting_preference: fittingPreference,
        fitting_notes: fittingNotes || null,
      };
      if (editing) {
        await api.updateCustomer(editing.id, payload);
      } else {
        await api.createCustomer(payload);
      }
      setModalOpen(false);
      await loadCustomers(search);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save customer.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(c: Customer) {
    if (!window.confirm(`Delete ${c.full_name} and all their measurement records?`)) return;
    try {
      await api.deleteCustomer(c.id);
      await loadCustomers(search);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete customer.");
    }
  }

  async function handleArchive(c: Customer) {
    try {
      await api.updateCustomer(c.id, { is_archived: true });
      await loadCustomers(search);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not archive customer.");
    }
  }

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Page Header */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
              Customer Diary
            </h1>
            <p className="mt-1 text-sm text-[#665D54]">
              Manage customer profiles, fitting preferences, and jump straight into their
              measurements.
            </p>
          </div>
          <button
            type="button"
            id="btn-add-customer"
            onClick={openNewModal}
            className="atelier-btn-primary w-full sm:w-auto"
          >
            <UserPlus className="h-4 w-4" />
            Add New Customer
          </button>
        </div>

        {/* Search Toolbar */}
        <div className="atelier-card flex flex-col gap-3 p-3.5 sm:flex-row sm:items-center">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#8A7F73]" />
            <input
              id="input-search-customers"
              type="search"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                void loadCustomers(e.target.value);
              }}
              placeholder="Search by customer name, phone, or email…"
              className="atelier-input pl-10"
            />
          </div>
          <div className="text-xs font-semibold text-[#665D54] sm:px-2">
            {customers.length} {customers.length === 1 ? "customer" : "customers"}
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            {error}
          </div>
        )}

        {/* Customer List */}
        {loading ? (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((n) => (
              <div key={n} className="atelier-card h-44 animate-pulse bg-white/70 p-5" />
            ))}
          </div>
        ) : customers.length === 0 ? (
          <div className="atelier-card flex flex-col items-center justify-center px-6 py-14 text-center">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-sindoor-50 text-sindoor-600">
              <UserPlus className="h-7 w-7" />
            </div>
            <h2 className="mt-4 font-serif text-xl font-bold text-indigoTailor-900">
              No customers saved yet
            </h2>
            <p className="mt-1.5 max-w-md text-sm text-[#665D54]">
              Add your first customer profile to start recording body measurements, garment
              lengths, wearing ease, and design ease.
            </p>
            <button type="button" onClick={openNewModal} className="atelier-btn-primary mt-5">
              <Plus className="h-4 w-4" />
              Create First Customer
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {customers.map((c) => (
              <article key={c.id} className="atelier-card flex flex-col justify-between p-5">
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                        {c.full_name}
                      </h2>
                      <p className="text-xs font-medium text-[#665D54]">
                        {GENDER_LABELS[c.gender_preference]} · {c.age_group} ·{" "}
                        <span className="font-semibold text-indigoTailor-800">
                          {FIT_LABELS[c.fitting_preference]}
                        </span>
                      </p>
                    </div>
                    <span className="shrink-0 rounded-full bg-brass-50 px-2.5 py-1 text-[11px] font-bold text-brass-700">
                      {c.measurement_count} {c.measurement_count === 1 ? "record" : "records"}
                    </span>
                  </div>

                  {c.phone && (
                    <p className="inline-flex items-center gap-1.5 text-xs text-[#574E45]">
                      <Phone className="h-3.5 w-3.5 text-[#8A7F73]" />
                      {c.phone}
                    </p>
                  )}

                  {c.fitting_notes && (
                    <p className="line-clamp-2 rounded-xl bg-linen-100 px-3 py-2 text-xs text-[#574E45]">
                      {c.fitting_notes}
                    </p>
                  )}
                </div>

                <div className="mt-5 flex items-center gap-2 border-t border-linen-200 pt-3.5">
                  <Link
                    href={`/customers/${c.id}/measurements`}
                    className="atelier-btn-primary flex-1 text-xs"
                  >
                    <Ruler className="h-4 w-4" />
                    Measurements
                  </Link>
                  <button
                    type="button"
                    onClick={() => openEditModal(c)}
                    title="Edit customer profile"
                    aria-label={`Edit ${c.full_name}`}
                    className="atelier-btn-secondary px-3"
                  >
                    <Pencil className="h-4 w-4" />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleArchive(c)}
                    title="Archive customer"
                    aria-label={`Archive ${c.full_name}`}
                    className="atelier-btn-secondary px-3"
                  >
                    <Archive className="h-4 w-4" />
                  </button>
                  {canDelete && (
                    <button
                      type="button"
                      onClick={() => handleDelete(c)}
                      title="Delete customer"
                      aria-label={`Delete ${c.full_name}`}
                      className="inline-flex min-h-[44px] items-center justify-center rounded-xl border border-red-200 bg-white px-3 text-red-700 transition-colors hover:bg-red-50"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
      </div>

      {/* Add / Edit Customer Modal */}
      {modalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-end justify-center bg-indigoTailor-900/40 p-0 backdrop-blur-[1px] sm:items-center sm:p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="customer-modal-title"
        >
          <div className="max-h-[92vh] w-full max-w-lg overflow-y-auto rounded-t-3xl border border-linen-300 bg-white p-6 shadow-xl sm:rounded-2xl">
            <div className="mb-4 flex items-center justify-between">
              <h2 id="customer-modal-title" className="font-serif text-xl font-bold text-indigoTailor-900">
                {editing ? "Edit Customer Profile" : "Add New Customer"}
              </h2>
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="flex h-9 w-9 items-center justify-center rounded-xl text-[#665D54] hover:bg-linen-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleSaveCustomer} className="space-y-4">
              <div>
                <label htmlFor="cust-name" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  Customer Full Name *
                </label>
                <input
                  id="cust-name"
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g., Priya Malhotra"
                  className="atelier-input"
                />
              </div>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label htmlFor="cust-phone" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Phone / WhatsApp
                  </label>
                  <input
                    id="cust-phone"
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="+91-9876543210"
                    className="atelier-input"
                  />
                </div>
                <div>
                  <label htmlFor="cust-email" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Email <span className="font-normal text-[#665D54]">(optional)</span>
                  </label>
                  <input
                    id="cust-email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="customer@example.com"
                    className="atelier-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                <div>
                  <label htmlFor="cust-gender" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Garment Category
                  </label>
                  <select
                    id="cust-gender"
                    value={genderPreference}
                    onChange={(e) => setGenderPreference(e.target.value as Customer["gender_preference"])}
                    className="atelier-input"
                  >
                    <option value="indian_womens">Indian Women&apos;s</option>
                    <option value="western_womens">Western Women&apos;s</option>
                    <option value="mens">Men&apos;s</option>
                    <option value="children">Children&apos;s</option>
                    <option value="unisex">Unisex / Mixed</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="cust-age" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Age Group
                  </label>
                  <select
                    id="cust-age"
                    value={ageGroup}
                    onChange={(e) => setAgeGroup(e.target.value as Customer["age_group"])}
                    className="atelier-input"
                  >
                    <option value="infant">Infant</option>
                    <option value="child">Child</option>
                    <option value="teen">Teen</option>
                    <option value="adult">Adult</option>
                    <option value="senior">Senior</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="cust-fit" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Preferred Fit
                  </label>
                  <select
                    id="cust-fit"
                    value={fittingPreference}
                    onChange={(e) => setFittingPreference(e.target.value as Customer["fitting_preference"])}
                    className="atelier-input"
                  >
                    <option value="snug">Snug</option>
                    <option value="fitted">Fitted</option>
                    <option value="regular">Regular</option>
                    <option value="comfort">Comfort</option>
                    <option value="loose">Loose</option>
                  </select>
                </div>
              </div>

              <div>
                <label htmlFor="cust-notes" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                  General Fitting Notes
                </label>
                <textarea
                  id="cust-notes"
                  rows={3}
                  value={fittingNotes}
                  onChange={(e) => setFittingNotes(e.target.value)}
                  placeholder="e.g., Sloping right shoulder; prefers deeper armhole for summer cotton kurtis…"
                  className="atelier-input min-h-[88px]"
                />
              </div>

              <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="atelier-btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  id="btn-save-customer"
                  disabled={saving}
                  className="atelier-btn-primary"
                >
                  {saving ? "Saving…" : editing ? "Save Changes" : "Create Customer"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </AppShell>
  );
}
