"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  BookOpen,
  Bot,
  CheckCircle2,
  Cpu,
  MessageSquareHeart,
  Send,
  Settings2,
  ShieldCheck,
  Sparkles,
  Trash2,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";
import { api } from "@/lib/api";
import type {
  AISettings,
  AssistantChatMessage,
  PatternRunSummary,
} from "@/lib/types";

const QUICK_PROMPTS = [
  "Why does my deep-back kurti or blouse shoulder keep slipping off?",
  "How do I set in a sleeve smoothly without armhole puckers?",
  "How much shrinkage should I expect for 44\" cotton raw cloth?",
  "Why do my trouser legs twist after stitching?",
  "How do I stop blouse darts from forming pointy tips?",
  "My sewing machine is making thread nests underneath — how do I fix it?",
];

export default function AIMasterTailorPage() {
  const { user } = useAuth();
  const [settings, setSettings] = useState<AISettings>({
    provider: "offline",
    base_url: null,
    model_name: null,
    has_api_key: false,
  });
  const [showSettings, setShowSettings] = useState(false);
  const [providerDraft, setProviderDraft] = useState<"offline" | "ollama" | "openai_compatible">("offline");
  const [baseUrlDraft, setBaseUrlDraft] = useState("http://127.0.0.1:11434");
  const [modelDraft, setModelDraft] = useState("llama3.1");
  const [apiKeyDraft, setApiKeyDraft] = useState("");
  const [savingSettings, setSavingSettings] = useState(false);
  const [settingsNotice, setSettingsNotice] = useState<string | null>(null);

  const [runs, setRuns] = useState<PatternRunSummary[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [messages, setMessages] = useState<AssistantChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [lastFallbackNotice, setLastFallbackNotice] = useState<string | null>(null);
  const [lastRelatedLesson, setLastRelatedLesson] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;
    const params = new URLSearchParams(window.location.search);
    const runParam = params.get("run");
    if (runParam) setSelectedRunId(runParam);

    Promise.all([
      api.getAISettings(),
      api.listStudioRuns(20),
      api.getAssistantHistory(),
    ])
      .then(([cfg, runList, hist]) => {
        setSettings(cfg);
        setProviderDraft(cfg.provider);
        if (cfg.base_url) setBaseUrlDraft(cfg.base_url);
        if (cfg.model_name) setModelDraft(cfg.model_name);
        setRuns(runList);
        if (!runParam && runList.length > 0) {
          setSelectedRunId(runList[0].id);
        }
        setMessages(hist);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load AI Tailor"));
  }, [user]);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingSettings(true);
    setSettingsNotice(null);
    try {
      const updated = await api.updateAISettings({
        provider: providerDraft,
        base_url: providerDraft === "offline" ? null : baseUrlDraft,
        model_name: providerDraft === "offline" ? null : modelDraft,
        api_key: providerDraft === "openai_compatible" && apiKeyDraft ? apiKeyDraft : undefined,
      });
      setSettings(updated);
      setApiKeyDraft("");
      setSettingsNotice(
        updated.provider === "offline"
          ? "Switched to 100% Free Offline Deterministic Master Tailor."
          : `Saved ${updated.provider} provider (${updated.model_name || "default"}). Automatic offline fallback stays enabled.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save AI settings");
    } finally {
      setSavingSettings(false);
    }
  };

  const handleAsk = async (promptText?: string) => {
    const q = (promptText ?? question).trim();
    if (!q || asking) return;
    setError(null);
    setLastFallbackNotice(null);
    setAsking(true);
    setQuestion("");

    // Optimistic user message
    const tempId = `temp-${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      {
        id: tempId,
        pattern_run_id: selectedRunId || null,
        role: "user",
        content: q,
        provider_used: settings.provider,
        model_used: settings.model_name,
        verified_facts_json: [],
        created_at: new Date().toISOString(),
      },
    ]);

    try {
      const resp = await api.askMasterTailor({
        question: q,
        pattern_run_id: selectedRunId || null,
      });
      setLastFallbackNotice(resp.fallback_notice);
      setLastRelatedLesson(resp.related_lesson);
      setMessages((prev) => [
        ...prev,
        {
          id: resp.message_id,
          pattern_run_id: selectedRunId || null,
          role: "assistant",
          content: resp.answer,
          provider_used: resp.provider_used,
          model_used: resp.model_used,
          verified_facts_json: resp.verified_facts,
          created_at: resp.created_at,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not get an answer");
    } finally {
      setAsking(false);
    }
  };

  const handleClear = async () => {
    await api.clearAssistantHistory();
    setMessages([]);
    setLastFallbackNotice(null);
    setLastRelatedLesson(null);
  };

  return (
    <AppShell>
      <div className="space-y-5">
        {/* Header */}
        <div className="atelier-card p-5">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-sage-50 px-3 py-1 text-xs font-bold text-sage-700">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  {settings.provider === "offline"
                    ? "100% Free Offline Master Tailor"
                    : settings.provider === "ollama"
                      ? `Local Ollama (${settings.model_name || "llama3.1"})`
                      : `Custom LLM (${settings.model_name || "configured"})`}
                </span>
                <span className="text-[11px] font-semibold text-[#665D54]">
                  No paid API required · Grounded in verified NAVIC math
                </span>
              </div>
              <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
                AI Virtual Master Tailor
              </h1>
              <p className="max-w-2xl text-sm text-[#574E45]">
                Ask any cutting, fitting, fabric shrinkage, seam allowance, or stitching question.
                Attach any of your drafted NAVIC patterns below so guidance references your exact
                measurements and cloth layout.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                id="btn-toggle-ai-settings"
                onClick={() => setShowSettings((v) => !v)}
                className="atelier-btn-secondary text-xs"
              >
                <Settings2 className="h-4 w-4" />
                {showSettings ? "Hide AI Provider Settings" : "AI Provider (Offline / Ollama)"}
              </button>
              {messages.length > 0 && (
                <button
                  type="button"
                  onClick={() => void handleClear()}
                  className="atelier-btn-secondary text-xs text-red-700 hover:bg-red-50"
                >
                  <Trash2 className="h-4 w-4" />
                  Clear Chat
                </button>
              )}
            </div>
          </div>

          {/* Optional Provider Configuration Drawer */}
          {showSettings && (
            <form
              onSubmit={handleSaveSettings}
              className="mt-5 space-y-4 rounded-2xl border border-linen-300 bg-linen-50/70 p-4"
            >
              <div className="flex items-center gap-2 text-xs font-bold text-indigoTailor-900">
                <Cpu className="h-4 w-4 text-sindoor-600" />
                Optional AI Engine Configuration (Offline Mode Always Free)
              </div>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Provider Mode
                  </label>
                  <select
                    value={providerDraft}
                    onChange={(e) =>
                      setProviderDraft(e.target.value as "offline" | "ollama" | "openai_compatible")
                    }
                    className="atelier-input"
                  >
                    <option value="offline">Offline Deterministic (Free · Default)</option>
                    <option value="ollama">Local Ollama (Free Self-Hosted LLM)</option>
                    <option value="openai_compatible">OpenAI-Compatible Endpoint (Optional BYOK)</option>
                  </select>
                </div>
                {providerDraft !== "offline" && (
                  <>
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                        Endpoint Base URL
                      </label>
                      <input
                        type="url"
                        value={baseUrlDraft}
                        onChange={(e) => setBaseUrlDraft(e.target.value)}
                        placeholder={
                          providerDraft === "ollama"
                            ? "http://127.0.0.1:11434"
                            : "https://api.openai.com/v1"
                        }
                        className="atelier-input"
                      />
                    </div>
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                        Model Name
                      </label>
                      <input
                        type="text"
                        value={modelDraft}
                        onChange={(e) => setModelDraft(e.target.value)}
                        placeholder={providerDraft === "ollama" ? "llama3.1 / qwen2.5" : "gpt-4o-mini"}
                        className="atelier-input"
                      />
                    </div>
                  </>
                )}
              </div>
              {providerDraft === "openai_compatible" && (
                <div>
                  <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    API Key {settings.has_api_key ? "(Key saved — leave blank to keep existing)" : "(Optional)"}
                  </label>
                  <input
                    type="password"
                    value={apiKeyDraft}
                    onChange={(e) => setApiKeyDraft(e.target.value)}
                    placeholder="sk-..."
                    className="atelier-input max-w-md"
                  />
                </div>
              )}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-[11px] text-[#665D54]">
                  If a configured local/external model is offline or unreachable, NAVIC automatically
                  falls back to its free offline deterministic Master Tailor.
                </p>
                <button type="submit" disabled={savingSettings} className="atelier-btn-primary text-xs">
                  {savingSettings ? "Saving…" : "Save Provider Settings"}
                </button>
              </div>
              {settingsNotice && (
                <p className="rounded-lg bg-sage-50 px-3 py-2 text-xs font-semibold text-sage-800">
                  {settingsNotice}
                </p>
              )}
            </form>
          )}
        </div>

        {/* Active Pattern Grounding Selector */}
        <div className="atelier-card flex flex-wrap items-center justify-between gap-3 p-4">
          <div className="flex items-center gap-2 text-xs font-bold text-indigoTailor-900">
            <Sparkles className="h-4 w-4 text-sindoor-600" />
            Ground Answers in Your Drafted Design:
          </div>
          <select
            value={selectedRunId}
            onChange={(e) => setSelectedRunId(e.target.value)}
            className="atelier-input max-w-md text-xs"
          >
            <option value="">— General Tailoring Question (No specific pattern attached) —</option>
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.garment_name} ({r.unit_display}) · {new Date(r.created_at).toLocaleDateString()}
              </option>
            ))}
          </select>
        </div>

        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs font-semibold text-red-800">
            {error}
          </div>
        )}
        {lastFallbackNotice && (
          <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs font-medium text-amber-900">
            {lastFallbackNotice}
          </div>
        )}

        {/* Quick Diagnostic Chips */}
        <div className="flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((qp) => (
            <button
              key={qp}
              type="button"
              onClick={() => void handleAsk(qp)}
              className="rounded-full border border-linen-300 bg-white px-3.5 py-1.5 text-xs font-semibold text-indigoTailor-800 transition-colors hover:border-sindoor-600 hover:bg-sindoor-50/40"
            >
              {qp}
            </button>
          ))}
        </div>

        {/* Conversation Feed */}
        <div className="atelier-card flex min-h-[380px] flex-col justify-between p-4 sm:p-5">
          <div className="space-y-4">
            {messages.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-sindoor-50 text-sindoor-600">
                  <MessageSquareHeart className="h-6 w-6" />
                </div>
                <p className="mt-3 font-serif text-lg font-bold text-indigoTailor-900">
                  Namaste! Ask Your Master Tailor Anything
                </p>
                <p className="mt-1 max-w-md text-xs text-[#665D54]">
                  Click any quick question above or type your own cutting, fitting, raw cloth, or
                  machine troubleshooting question below.
                </p>
              </div>
            ) : (
              messages.map((m) => (
                <div
                  key={m.id}
                  className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-3xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                      m.role === "user"
                        ? "bg-indigoTailor-800 text-white"
                        : "border border-linen-300 bg-linen-50/70 text-[#2E2924]"
                    }`}
                  >
                    {m.role === "assistant" && (
                      <div className="mb-1.5 flex items-center gap-2 text-[11px] font-bold text-sindoor-700">
                        <Bot className="h-3.5 w-3.5" />
                        <span>Master Tailor ({m.provider_used})</span>
                      </div>
                    )}
                    <div className="space-y-1.5">
                      {m.content.split("\n").map((line, lineIdx) => {
                        const trimmed = line.trim();
                        if (!trimmed) return <div key={lineIdx} className="h-1" />;
                        if (trimmed === "---") return <hr key={lineIdx} className="my-2 border-linen-300" />;
                        if (trimmed.startsWith("### ")) {
                          return (
                            <h4 key={lineIdx} className="font-serif text-base font-bold text-indigoTailor-900">
                              {trimmed.slice(4)}
                            </h4>
                          );
                        }
                        const parts = line.split(/(\*\*[^*]+\*\*)/g);
                        return (
                          <p key={lineIdx} className="leading-relaxed">
                            {parts.map((part, pIdx) =>
                              part.startsWith("**") && part.endsWith("**") ? (
                                <strong key={pIdx} className="font-bold">
                                  {part.slice(2, -2)}
                                </strong>
                              ) : (
                                <React.Fragment key={pIdx}>{part}</React.Fragment>
                              ),
                            )}
                          </p>
                        );
                      })}
                    </div>
                    {m.role === "assistant" && m.verified_facts_json && m.verified_facts_json.length > 0 && (
                      <div className="mt-3 rounded-xl border border-sage-600/30 bg-white p-3 text-xs text-sage-800">
                        <p className="flex items-center gap-1.5 font-bold">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Verified NAVIC Pattern Facts
                        </p>
                        <ul className="mt-1 list-disc space-y-0.5 pl-4">
                          {m.verified_facts_json.map((f, idx) => (
                            <li key={idx}>{f}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          {lastRelatedLesson && (
            <div className="mt-4 flex items-center justify-between rounded-xl border border-linen-300 bg-white px-4 py-2.5 text-xs">
              <span className="font-semibold text-indigoTailor-900">
                Want visual diagrams &amp; practice drills on this topic?
              </span>
              <Link
                href={`/learn?lesson=${lastRelatedLesson}`}
                className="inline-flex items-center gap-1.5 font-bold text-sindoor-600 hover:underline"
              >
                <BookOpen className="h-3.5 w-3.5" />
                Open Lesson {lastRelatedLesson} in Academy →
              </Link>
            </div>
          )}

          {/* Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void handleAsk();
            }}
            className="mt-4 flex gap-2 border-t border-linen-200 pt-4"
          >
            <input
              id="assistant-question-input"
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask about fit, sleeves, darts, shrinkage, side slits, or your drafted pattern…"
              className="atelier-input flex-1"
            />
            <button
              type="submit"
              id="btn-assistant-send"
              disabled={asking || !question.trim()}
              className="atelier-btn-primary px-5 disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              {asking ? "Thinking…" : "Ask"}
            </button>
          </form>
        </div>
      </div>
    </AppShell>
  );
}
