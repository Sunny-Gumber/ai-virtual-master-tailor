"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  BookOpen,
  CheckCircle2,
  Circle,
  Clock,
  GraduationCap,
  Scissors,
  Sparkles,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";
import { api } from "@/lib/api";
import type {
  AcademyLessonDetail,
  AcademyLessonSummary,
  LessonQuizGradeResponse,
} from "@/lib/types";

export default function LearningAcademyPage() {
  const { user } = useAuth();
  const [lessons, setLessons] = useState<AcademyLessonSummary[]>([]);
  const [completedCount, setCompletedCount] = useState(0);
  const [completionPct, setCompletionPct] = useState(0);
  const [selectedNumber, setSelectedNumber] = useState<number>(1);
  const [activeLesson, setActiveLesson] = useState<AcademyLessonDetail | null>(null);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingLesson, setLoadingLesson] = useState(false);

  // Interactive drill checkboxes, study notes & quiz state
  const [checkedDrills, setCheckedDrills] = useState<number[]>([]);
  const [notes, setNotes] = useState("");
  const [savingProgress, setSavingProgress] = useState(false);
  const [quizAnswers, setQuizAnswers] = useState<Record<string, number>>({});
  const [quizResult, setQuizResult] = useState<LessonQuizGradeResponse | null>(null);
  const [submittingQuiz, setSubmittingQuiz] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const loadCurriculum = async () => {
    try {
      const data = await api.listAcademyLessons();
      setLessons(data.lessons);
      setCompletedCount(data.completed_lessons);
      setCompletionPct(data.completion_pct);
    } finally {
      setLoadingList(false);
    }
  };

  const loadLessonDetail = async (num: number) => {
    setLoadingLesson(true);
    setQuizResult(null);
    setQuizAnswers({});
    setStatusMessage(null);
    try {
      const detail = await api.getAcademyLesson(num);
      setActiveLesson(detail);
      setCheckedDrills(detail.progress.completed_drills || []);
      setNotes(detail.progress.notes || "");
    } finally {
      setLoadingLesson(false);
    }
  };

  useEffect(() => {
    if (!user) return;
    const params = new URLSearchParams(window.location.search);
    const paramLesson = Number(params.get("lesson"));
    const initialNum = paramLesson >= 1 && paramLesson <= 14 ? paramLesson : 1;
    setSelectedNumber(initialNum);
    void loadCurriculum();
    void loadLessonDetail(initialNum);
  }, [user]);

  const groupedByModule = useMemo(() => {
    const groups: Record<string, AcademyLessonSummary[]> = {};
    for (const l of lessons) {
      if (!groups[l.module]) groups[l.module] = [];
      groups[l.module].push(l);
    }
    return Object.entries(groups);
  }, [lessons]);

  const toggleDrill = async (idx: number) => {
    if (!activeLesson) return;
    const next = checkedDrills.includes(idx)
      ? checkedDrills.filter((i) => i !== idx)
      : [...checkedDrills, idx].sort((a, b) => a - b);
    setCheckedDrills(next);
    const allDone = next.length === activeLesson.step_by_step_practice.length;
    const nextStatus =
      activeLesson.progress.status === "completed" || (allDone && activeLesson.progress.quiz_passed)
        ? "completed"
        : "in_progress";
    await saveProgress(nextStatus, next, notes);
  };

  const saveProgress = async (
    statusVal: "not_started" | "in_progress" | "completed",
    drillsVal: number[],
    notesVal: string,
  ) => {
    if (!activeLesson) return;
    setSavingProgress(true);
    try {
      const res = await api.updateLessonProgress(activeLesson.lesson_number, {
        status: statusVal,
        completed_drills: drillsVal,
        notes: notesVal,
      });
      setActiveLesson((prev) => (prev ? { ...prev, progress: res.progress } : prev));
      setStatusMessage(statusVal === "completed" ? "Lesson marked completed!" : "Progress saved.");
      await loadCurriculum();
    } finally {
      setSavingProgress(false);
    }
  };

  const handleQuizSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeLesson) return;
    setSubmittingQuiz(true);
    try {
      const graded = await api.submitLessonQuiz(activeLesson.lesson_number, quizAnswers);
      setQuizResult(graded);
      setActiveLesson((prev) => (prev ? { ...prev, progress: graded.progress } : prev));
      await loadCurriculum();
    } finally {
      setSubmittingQuiz(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Academy Header & Mastery Progress */}
        <div className="atelier-card p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-sindoor-50 px-3 py-1 text-xs font-bold text-sindoor-700">
                <GraduationCap className="h-3.5 w-3.5" />
                CC BY-SA 4.0 Open Tailoring Academy
              </span>
              <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
                14-Lesson Beginner Tailoring Course
              </h1>
              <p className="max-w-2xl text-sm text-[#574E45]">
                Start from absolute zero — master raw cloth grainlines, unthreaded paper control
                drills, seams, darts, sleeves, complete Indian &amp; Western garments, and master fit
                alterations.
              </p>
            </div>
            <div className="w-full rounded-2xl border border-linen-300 bg-linen-50/70 p-4 sm:w-64">
              <div className="flex items-center justify-between text-xs font-bold text-indigoTailor-900">
                <span className="inline-flex items-center gap-1.5">
                  <Award className="h-4 w-4 text-brass-600" />
                  Course Mastery
                </span>
                <span className="tabular-nums text-sindoor-700">
                  {completedCount} / {lessons.length || 14} ({completionPct}%)
                </span>
              </div>
              <div className="mt-2.5 h-2.5 w-full overflow-hidden rounded-full bg-linen-200">
                <div
                  className="h-full rounded-full bg-sindoor-600 transition-all duration-300"
                  style={{ width: `${completionPct}%` }}
                />
              </div>
              <p className="mt-2 text-[11px] text-[#665D54]">
                Pass each lesson&apos;s quick self-check quiz or mark completed to track mastery.
              </p>
            </div>
          </div>
        </div>

        {/* Two-Column Curriculum Sidebar + Interactive Lesson Workspace */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Left: 14-Lesson Roadmap */}
          <aside className="space-y-4 lg:col-span-4">
            {loadingList ? (
              <div className="atelier-card p-5 text-sm text-[#665D54]">Loading 14 lessons…</div>
            ) : (
              groupedByModule.map(([moduleName, modLessons]) => (
                <div key={moduleName} className="atelier-card overflow-hidden">
                  <div className="border-b border-linen-200 bg-linen-50 px-4 py-2.5">
                    <h2 className="text-xs font-bold uppercase tracking-wide text-indigoTailor-800">
                      {moduleName}
                    </h2>
                  </div>
                  <div className="divide-y divide-linen-200/70">
                    {modLessons.map((l) => {
                      const active = l.lesson_number === selectedNumber;
                      const done = l.progress.status === "completed";
                      return (
                        <button
                          key={l.lesson_number}
                          type="button"
                          id={`lesson-nav-${l.lesson_number}`}
                          onClick={() => {
                            setSelectedNumber(l.lesson_number);
                            void loadLessonDetail(l.lesson_number);
                          }}
                          className={`flex w-full items-start gap-3 px-4 py-3 text-left transition-colors ${
                            active ? "bg-sindoor-50/70" : "hover:bg-linen-50"
                          }`}
                        >
                          {done ? (
                            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-sage-600" />
                          ) : (
                            <Circle
                              className={`mt-0.5 h-4 w-4 shrink-0 ${
                                active ? "text-sindoor-600" : "text-[#B8AEA2]"
                              }`}
                            />
                          )}
                          <div className="min-w-0 flex-1">
                            <p className="text-xs font-bold text-indigoTailor-900">
                              Lesson {l.lesson_number}: {l.title}
                            </p>
                            <p className="mt-0.5 truncate text-[11px] font-medium text-brass-700">
                              {l.hindi_subtitle}
                            </p>
                            <div className="mt-1 flex items-center gap-2 text-[10px] text-[#665D54]">
                              <span>~{l.estimated_minutes} min</span>
                              <span>·</span>
                              <span>{l.difficulty}</span>
                              {l.progress.quiz_score_pct !== null && (
                                <span className="rounded bg-sage-50 px-1.5 py-0.5 font-bold text-sage-700">
                                  Quiz {l.progress.quiz_score_pct}%
                                </span>
                              )}
                            </div>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))
            )}
          </aside>

          {/* Right: Active Lesson Study Canvas */}
          <section className="space-y-5 lg:col-span-8">
            {loadingLesson || !activeLesson ? (
              <div className="atelier-card p-6 text-sm text-[#665D54]">Opening lesson guide…</div>
            ) : (
              <>
                <div className="atelier-card space-y-5 p-5 sm:p-6">
                  <div className="flex flex-wrap items-start justify-between gap-3 border-b border-linen-200 pb-4">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2 text-xs font-bold">
                        <span className="rounded-full bg-indigoTailor-800 px-2.5 py-0.5 text-white">
                          Lesson {activeLesson.lesson_number} of 14
                        </span>
                        <span className="rounded-full bg-linen-200 px-2.5 py-0.5 text-indigoTailor-800">
                          {activeLesson.difficulty}
                        </span>
                        <span className="inline-flex items-center gap-1 text-[#665D54]">
                          <Clock className="h-3.5 w-3.5" />~{activeLesson.estimated_minutes} min
                        </span>
                      </div>
                      <h2 className="font-serif text-xl font-bold text-indigoTailor-900 sm:text-2xl">
                        {activeLesson.title}
                      </h2>
                      <p className="text-xs font-semibold text-brass-700">
                        {activeLesson.hindi_subtitle}
                      </p>
                    </div>
                    <button
                      type="button"
                      disabled={savingProgress}
                      onClick={() =>
                        void saveProgress(
                          activeLesson.progress.status === "completed" ? "in_progress" : "completed",
                          checkedDrills,
                          notes,
                        )
                      }
                      className={
                        activeLesson.progress.status === "completed"
                          ? "atelier-btn-secondary border-sage-600/40 bg-sage-50 text-sage-700"
                          : "atelier-btn-primary"
                      }
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      {activeLesson.progress.status === "completed"
                        ? "Completed ✓"
                        : "Mark Lesson Completed"}
                    </button>
                  </div>

                  {statusMessage && (
                    <div className="rounded-xl border border-sage-600/30 bg-sage-50 px-3.5 py-2 text-xs font-semibold text-sage-700">
                      {statusMessage}
                    </div>
                  )}

                  <p className="text-sm leading-relaxed text-[#463F37]">{activeLesson.summary}</p>

                  {/* Technical Illustration SVG */}
                  <div
                    className="mx-auto max-w-xl"
                    dangerouslySetInnerHTML={{ __html: activeLesson.diagram_svg }}
                  />

                  {/* Objectives & Materials */}
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    <div className="rounded-xl border border-linen-200 bg-linen-50/50 p-4">
                      <h3 className="text-xs font-bold uppercase text-indigoTailor-900">
                        What You Will Master
                      </h3>
                      <ul className="mt-2 space-y-1.5 text-xs text-[#463F37]">
                        {activeLesson.objectives.map((o, i) => (
                          <li key={i} className="flex items-start gap-2">
                            <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-sindoor-600" />
                            <span>{o}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="rounded-xl border border-linen-200 bg-linen-50/50 p-4">
                      <h3 className="text-xs font-bold uppercase text-indigoTailor-900">
                        Tools &amp; Materials Needed
                      </h3>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {activeLesson.materials_needed.map((m) => (
                          <span
                            key={m}
                            className="rounded-lg border border-linen-300 bg-white px-2.5 py-1 text-xs font-medium text-indigoTailor-900"
                          >
                            {m}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Key Master Tailor Vocabulary & Concepts */}
                  <div>
                    <h3 className="flex items-center gap-2 font-serif text-base font-bold text-indigoTailor-900">
                      <BookOpen className="h-4 w-4 text-sindoor-600" />
                      Key Concepts &amp; Tailoring Terms
                    </h3>
                    <div className="mt-2.5 grid grid-cols-1 gap-3 sm:grid-cols-2">
                      {activeLesson.key_concepts.map((kc) => (
                        <div key={kc.term} className="rounded-xl border border-linen-200 bg-white p-3.5">
                          <p className="text-xs font-bold text-indigoTailor-900">{kc.term}</p>
                          <p className="mt-1 text-xs leading-relaxed text-[#574E45]">
                            {kc.explanation}
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Interactive Hands-On Practice Drills */}
                  <div className="rounded-2xl border border-linen-300 bg-linen-50/40 p-4">
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="font-serif text-base font-bold text-indigoTailor-900">
                        Hands-On Practice Checklist
                      </h3>
                      <span className="text-xs font-bold text-sindoor-700">
                        {checkedDrills.length} / {activeLesson.step_by_step_practice.length} done
                      </span>
                    </div>
                    <div className="mt-3 space-y-2">
                      {activeLesson.step_by_step_practice.map((drill, idx) => (
                        <label
                          key={idx}
                          className="flex cursor-pointer items-start gap-2.5 rounded-xl border border-linen-200 bg-white p-3 text-xs text-[#3E3730] hover:border-sindoor-600/40"
                        >
                          <input
                            type="checkbox"
                            checked={checkedDrills.includes(idx)}
                            onChange={() => void toggleDrill(idx)}
                            className="mt-0.5 h-4 w-4 accent-sindoor-600"
                          />
                          <span className={checkedDrills.includes(idx) ? "line-through opacity-70" : ""}>
                            <strong>Step {idx + 1}:</strong> {drill}
                          </span>
                        </label>
                      ))}
                    </div>
                  </div>

                  {/* Master Tip + Common Mistake */}
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <div className="rounded-xl border border-sage-600/30 bg-sage-50 p-3.5 text-xs text-sage-800">
                      <p className="flex items-center gap-1.5 font-bold">
                        <Sparkles className="h-4 w-4" /> Master Tailor Secret
                      </p>
                      <p className="mt-1 leading-relaxed">{activeLesson.pro_tailor_tip}</p>
                    </div>
                    <div className="rounded-xl border border-amber-300 bg-amber-50 p-3.5 text-xs text-amber-900">
                      <p className="flex items-center gap-1.5 font-bold">
                        <AlertTriangle className="h-4 w-4" /> Beginner Mistake to Avoid
                      </p>
                      <p className="mt-1 leading-relaxed">{activeLesson.common_mistake}</p>
                    </div>
                  </div>

                  {/* Direct Link to Practice Garment in Cut & Stitch Studio */}
                  {activeLesson.practice_garment_code && (
                    <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-sindoor-600/30 bg-sindoor-50/50 p-4">
                      <div>
                        <p className="text-xs font-bold text-sindoor-700">Ready to Apply This Lesson?</p>
                        <p className="text-xs text-[#463F37]">
                          Open the matching garment directly in Cut &amp; Stitch Studio to draft exact
                          cutting shapes for your own raw cloth.
                        </p>
                      </div>
                      <Link
                        href={`/studio?garment=${activeLesson.practice_garment_code}`}
                        className="atelier-btn-primary text-xs"
                      >
                        <Scissors className="h-4 w-4" />
                        Practice in Cut &amp; Stitch Studio
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                    </div>
                  )}
                </div>

                {/* Self-Check Quiz Card */}
                {activeLesson.quiz.length > 0 && (
                  <form onSubmit={handleQuizSubmit} className="atelier-card space-y-4 p-5 sm:p-6">
                    <div>
                      <h3 className="font-serif text-lg font-bold text-indigoTailor-900">
                        Quick Self-Check Quiz
                      </h3>
                      <p className="text-xs text-[#665D54]">
                        Verify your understanding — passing automatically marks this lesson complete!
                      </p>
                    </div>
                    <div className="space-y-4">
                      {activeLesson.quiz.map((q, qIdx) => {
                        const gradedItem = quizResult?.results.find((r) => r.question_id === q.id);
                        return (
                          <div key={q.id} className="rounded-xl border border-linen-200 bg-linen-50/40 p-4">
                            <p className="text-xs font-bold text-indigoTailor-900">
                              Q{qIdx + 1}. {q.question}
                            </p>
                            <div className="mt-2.5 space-y-2">
                              {q.options.map((opt, optIdx) => (
                                <label
                                  key={optIdx}
                                  className={`flex cursor-pointer items-center gap-2.5 rounded-lg border px-3 py-2 text-xs ${
                                    quizAnswers[q.id] === optIdx
                                      ? "border-indigoTailor-800 bg-indigoTailor-50 font-semibold"
                                      : "border-linen-200 bg-white hover:bg-linen-50"
                                  }`}
                                >
                                  <input
                                    type="radio"
                                    name={q.id}
                                    checked={quizAnswers[q.id] === optIdx}
                                    onChange={() =>
                                      setQuizAnswers((prev) => ({ ...prev, [q.id]: optIdx }))
                                    }
                                    className="accent-sindoor-600"
                                  />
                                  <span>{opt}</span>
                                </label>
                              ))}
                            </div>
                            {gradedItem && (
                              <p
                                className={`mt-2.5 rounded-lg px-3 py-2 text-xs font-medium ${
                                  gradedItem.is_correct
                                    ? "bg-sage-50 text-sage-800"
                                    : "bg-red-50 text-red-800"
                                }`}
                              >
                                {gradedItem.is_correct ? "Correct! " : "Not quite — "}
                                {gradedItem.explanation}
                              </p>
                            )}
                          </div>
                        );
                      })}
                    </div>
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      {quizResult ? (
                        <p className="text-xs font-bold text-indigoTailor-900">
                          Score: {quizResult.correct_count}/{quizResult.total_questions} (
                          {quizResult.score_pct}%) —{" "}
                          {quizResult.passed ? "Passed ✓" : "Review explanations & try again"}
                        </p>
                      ) : (
                        <span className="text-xs text-[#665D54]">Select an answer for each question</span>
                      )}
                      <button
                        type="submit"
                        id="btn-submit-quiz"
                        disabled={submittingQuiz}
                        className="atelier-btn-primary"
                      >
                        {submittingQuiz ? "Checking…" : "Check My Answers"}
                      </button>
                    </div>
                  </form>
                )}

                {/* Next Lesson Navigation */}
                <div className="flex justify-between">
                  <button
                    type="button"
                    disabled={selectedNumber <= 1}
                    onClick={() => {
                      const prev = Math.max(1, selectedNumber - 1);
                      setSelectedNumber(prev);
                      void loadLessonDetail(prev);
                    }}
                    className="atelier-btn-secondary disabled:opacity-40"
                  >
                    ← Previous Lesson
                  </button>
                  <button
                    type="button"
                    disabled={selectedNumber >= 14}
                    onClick={() => {
                      const next = Math.min(14, selectedNumber + 1);
                      setSelectedNumber(next);
                      void loadLessonDetail(next);
                    }}
                    className="atelier-btn-primary disabled:opacity-40"
                  >
                    Next Lesson →
                  </button>
                </div>
              </>
            )}
          </section>
        </div>
      </div>
    </AppShell>
  );
}
