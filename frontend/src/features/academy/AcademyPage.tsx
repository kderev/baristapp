import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  Award,
  BookOpen,
  Bot,
  CheckCircle2,
  FlaskConical,
  Globe,
  GraduationCap,
  Play,
  RotateCcw,
  Sparkles,
  Trophy,
} from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, Field, Input, Modal, Select, Skeleton, Textarea } from "@/components/ui/Primitives";
import { AcademyDiagram } from "./AcademyDiagrams";

type AcademyTab = "curriculum" | "missions" | "certificates" | "tutor";

const QUIZ_TYPE_LABELS: Record<string, { fr: string; en: string }> = {
  mcq: { fr: "QCM", en: "Multiple choice" },
  true_false: { fr: "Vrai ou Faux", en: "True / False" },
  scenario: { fr: "Mise en situation", en: "Scenario" },
  error_id: { fr: "Identifier l'erreur", en: "Spot the error" },
  matching: { fr: "Association", en: "Concept match" },
  ratio_calc: { fr: "Calcul de ratio", en: "Ratio math" },
  extraction_analysis: { fr: "Analyse d'extraction", en: "Extraction analysis" },
};

export function AcademyPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [searchParams, setSearchParams] = useSearchParams();

  const [tab, setTab] = useState<AcademyTab>("curriculum");
  const [selectedLevel, setSelectedLevel] = useState<number>(0); // 0 = all levels

  // Active Lesson Modal
  const [activeLesson, setActiveLesson] = useState<Record<string, any> | null>(null);
  const [answers, setAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<Record<string, any> | null>(null);

  // Active Level Exam Modal
  const [examLevel, setExamLevel] = useState<number | null>(null);
  const [examAnswers, setExamAnswers] = useState<number[]>([]);
  const [examResult, setExamResult] = useState<Record<string, any> | null>(null);

  // Mission reflection state
  const [reflections, setReflections] = useState<Record<string, string>>({});

  // Pedagogical Tutor state
  const [tutorQuestion, setTutorQuestion] = useState("");
  const [tutorReply, setTutorReply] = useState<Record<string, any> | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["academy-overview"],
    queryFn: api.getAcademyOverview,
  });

  const { data: examData, isLoading: loadingExam } = useQuery({
    queryKey: ["academy-exam", examLevel],
    queryFn: () => api.getAcademyLevelExam(examLevel!),
    enabled: examLevel !== null,
  });

  useEffect(() => {
    if (examData && Array.isArray((examData as Record<string, any>).questions)) {
      setExamAnswers(new Array((examData as Record<string, any>).questions.length).fill(-1));
      setExamResult(null);
    }
  }, [examData]);

  // Open specific lesson when navigated from Today dashboard (?lesson=slug)
  const d = (data ?? {}) as Record<string, any>;
  const lessons: Array<Record<string, any>> = Array.isArray(d.lessons) ? d.lessons : [];
  const levels: Array<Record<string, any>> = Array.isArray(d.levels) ? d.levels : [];
  const missions: Array<Record<string, any>> = Array.isArray(d.missions) ? d.missions : [];
  const dueReviews: Array<Record<string, any>> = Array.isArray(d.due_reviews) ? d.due_reviews : [];
  const certificates: Array<Record<string, any>> = Array.isArray(d.certificates) ? d.certificates : [];
  const achievements: Array<Record<string, any>> = Array.isArray(d.achievements) ? d.achievements : [];
  const learningHistory: Array<Record<string, any>> = Array.isArray(d.learning_history)
    ? d.learning_history
    : [];
  const rank = (d.rank ?? {}) as Record<string, any>;
  const weeklyGoal = (d.weekly_goal ?? {}) as Record<string, any>;

  useEffect(() => {
    const lessonParam = searchParams.get("lesson");
    if (lessonParam && lessons.length > 0 && !activeLesson) {
      const found = lessons.find((l) => l.slug === lessonParam);
      if (found) {
        openLesson(found);
        setSearchParams({}, { replace: true });
      }
    }
  }, [searchParams, lessons, activeLesson, setSearchParams]);

  const invalidateAcademy = () => {
    void queryClient.invalidateQueries({ queryKey: ["academy-overview"] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
  };

  const submitQuizMutation = useMutation({
    mutationFn: ({ slug, ans }: { slug: string; ans: number[] }) =>
      api.submitAcademyQuiz(slug, ans),
    onSuccess: (res: Record<string, any>) => {
      setQuizResult(res);
      invalidateAcademy();
      notify(
        res.passed
          ? isFr
            ? `Leçon validée (+${res.xp_earned} XP) !`
            : `Lesson mastered (+${res.xp_earned} XP)!`
          : isFr
            ? "Quiz enregistré — relisez les explications et réessayez !"
            : "Quiz graded — review the explanations and try again!"
      );
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const submitExamMutation = useMutation({
    mutationFn: ({ lvl, ans }: { lvl: number; ans: number[] }) =>
      api.submitAcademyLevelExam(lvl, ans),
    onSuccess: (res: Record<string, any>) => {
      setExamResult(res);
      invalidateAcademy();
      notify(
        res.passed
          ? isFr
            ? `Examen de niveau validé ! Attestation ${res.certificate_code} débloquée.`
            : `Level exam passed! Internal certificate ${res.certificate_code} unlocked.`
          : isFr
            ? "Continuez vos révisions et retentez l'évaluation."
            : "Review the feedback and retake the assessment anytime."
      );
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const startMissionMutation = useMutation({
    mutationFn: (exerciseId: string) => api.startAcademyExercise(exerciseId),
    onSuccess: () => {
      invalidateAcademy();
      notify(isFr ? "Mission démarrée ! Enregistrez vos extractions." : "Mission started! Log your extractions.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const completeMissionMutation = useMutation({
    mutationFn: ({ sessionId, reflection }: { sessionId: string; reflection: string }) =>
      api.completeAcademyExercise(sessionId, { user_reflection: reflection }),
    onSuccess: (res: Record<string, any>) => {
      invalidateAcademy();
      notify(
        isFr
          ? `Mission validée (+${res.xp_earned} XP) !`
          : `Mission completed (+${res.xp_earned} XP)!`
      );
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const updateGoalMutation = useMutation({
    mutationFn: (target: number | null) => api.updateAcademySettings({ weekly_goal_lessons: target }),
    onSuccess: () => {
      invalidateAcademy();
      notify(isFr ? "Objectif hebdomadaire mis à jour." : "Weekly study goal updated.");
    },
  });

  const tutorMutation = useMutation({
    mutationFn: api.askAcademyCoach,
    onSuccess: (res) => setTutorReply(res),
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const openLesson = (lesson: Record<string, any>) => {
    setActiveLesson(lesson);
    setAnswers(new Array((lesson.quiz || []).length).fill(-1));
    setQuizResult(null);
  };

  const visibleLevels = selectedLevel === 0 ? levels : levels.filter((l) => l.level === selectedLevel);

  return (
    <div className="flex flex-col gap-6">
      {/* Academy Gamification Hero */}
      <section className="surface-hero rounded-3xl p-6 sm:p-7 flex flex-col gap-4">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-[0.16em]" style={{ color: "#DF9E64" }}>
              {isFr ? "Plateforme d'apprentissage barista" : "Interactive barista learning"}
            </span>
            <h1 className="font-editorial text-3xl sm:text-4xl font-medium mt-1">Coffee Academy</h1>
            <p className="text-xs sm:text-sm mt-1 max-w-xl" style={{ color: "var(--text-on-espresso-muted)" }}>
              {isFr
                ? "6 niveaux progressifs (40 cours détaillés), quiz variés, répétition espacée et missions pratiques reliées à votre journal d'extraction."
                : "6 structured levels (40 in-depth lessons), multi-format quizzes, spaced repetition, and hands-on lab missions linked to your brew journal."}
            </p>
          </div>
          <div className="rounded-2xl px-4 py-3 bg-white/8 border border-white/15 shrink-0">
            <div className="text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
              {rank.title || (isFr ? "Apprenti Barista" : "Barista Apprentice")}
            </div>
            <div className="font-telemetry text-2xl font-semibold text-[#DF9E64]">
              {rank.total_xp ?? 0} XP
            </div>
            <div className="text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
              {d.completed_lessons ?? 0} / {d.total_lessons ?? 40} {isFr ? "leçons" : "lessons"} ({d.completion_pct ?? 0}%)
            </div>
          </div>
        </div>

        {/* XP Rank Progress Bar */}
        <div className="flex flex-col gap-1.5">
          <div className="h-2 rounded-full overflow-hidden bg-white/15">
            <div
              className="h-full rounded-full transition-all duration-500"
              style={{ width: `${rank.progress_pct ?? 0}%`, backgroundColor: "#7EA988" }}
            />
          </div>
          <div className="flex flex-wrap justify-between gap-2 text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
            <span>
              {rank.next_rank_title
                ? isFr
                  ? `Prochain rang : ${rank.next_rank_title} (${rank.xp_to_next} XP restants)`
                  : `Next rank: ${rank.next_rank_title} (${rank.xp_to_next} XP to go)`
                : isFr
                  ? "Rang maximal atteint !"
                  : "Top rank achieved!"}
            </span>
            <span>
              {weeklyGoal.target_lessons
                ? isFr
                  ? `Objectif semaine : ${weeklyGoal.completed_this_week}/${weeklyGoal.target_lessons} leçons`
                  : `Weekly goal: ${weeklyGoal.completed_this_week}/${weeklyGoal.target_lessons} lessons`
                : isFr
                  ? "Objectif hebdomadaire facultatif"
                  : "Optional weekly goal"}
            </span>
          </div>
        </div>
      </section>

      {/* Spaced Repetition Review Alert */}
      {dueReviews.length > 0 && (
        <div
          className="surface-card rounded-2xl px-5 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
          style={{ borderLeft: "3px solid var(--accent-warm)" }}
        >
          <div>
            <div className="eyebrow" style={{ color: "var(--accent-warm)" }}>
              {isFr ? "Répétition espacée — Révision conseillée" : "Spaced Repetition — Review Due"}
            </div>
            <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>
              {isFr
                ? `${dueReviews.length} notion(s) prête(s) à être consolidée(s) : ${dueReviews[0].title}`
                : `${dueReviews.length} concept(s) ready for quick reinforcement: ${dueReviews[0].title}`}
            </p>
          </div>
          <Button
            size="sm"
            variant="warm"
            onClick={() => {
              const target = lessons.find((l) => l.slug === dueReviews[0].slug);
              if (target) openLesson(target);
            }}
          >
            <RotateCcw className="w-3.5 h-3.5" />
            {isFr ? "Réviser maintenant" : "Review now"}
          </Button>
        </div>
      )}

      {/* Navigation Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b pb-3" style={{ borderColor: "var(--border-subtle)" }}>
        {(
          [
            ["curriculum", isFr ? "Parcours (6 niveaux)" : "Curriculum (6 levels)", GraduationCap],
            ["missions", isFr ? `Missions pratiques (${missions.length})` : `Hands-on Labs (${missions.length})`, FlaskConical],
            ["certificates", isFr ? "Succès & Certificats" : "Badges & Certificates", Trophy],
            ["tutor", isFr ? "Tuteur pédagogique" : "Learning Coach", Bot],
          ] as const
        ).map(([key, label, Icon]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold cursor-pointer border"
            style={{
              backgroundColor: tab === key ? "var(--accent-primary)" : "var(--bg-surface)",
              color: tab === key ? "var(--accent-primary-fg)" : "var(--text-secondary)",
              borderColor: tab === key ? "var(--accent-primary)" : "var(--border-subtle)",
            }}
          >
            <Icon className="w-3.5 h-3.5" />
            {label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <Skeleton className="h-72 w-full" />
      ) : (
        <>
          {/* ==================== TAB 1: 6-LEVEL CURRICULUM ==================== */}
          {tab === "curriculum" && (
            <div className="flex flex-col gap-6">
              {/* Level Filter Pills */}
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex flex-wrap gap-1.5">
                  <button
                    type="button"
                    onClick={() => setSelectedLevel(0)}
                    className="px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
                    style={{
                      backgroundColor: selectedLevel === 0 ? "var(--accent-warm-soft)" : "var(--bg-surface)",
                      color: selectedLevel === 0 ? "var(--accent-warm)" : "var(--text-secondary)",
                      borderColor: selectedLevel === 0 ? "var(--accent-warm)" : "var(--border-subtle)",
                    }}
                  >
                    {isFr ? "Tous les niveaux" : "All levels"}
                  </button>
                  {levels.map((lvl) => (
                    <button
                      key={lvl.level}
                      type="button"
                      onClick={() => setSelectedLevel(lvl.level)}
                      className="px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
                      style={{
                        backgroundColor: selectedLevel === lvl.level ? "var(--accent-warm-soft)" : "var(--bg-surface)",
                        color: selectedLevel === lvl.level ? "var(--accent-warm)" : "var(--text-secondary)",
                        borderColor: selectedLevel === lvl.level ? "var(--accent-warm)" : "var(--border-subtle)",
                      }}
                    >
                      N{lvl.level} ({lvl.completed_lessons}/{lvl.total_lessons})
                    </button>
                  ))}
                </div>

                <Select
                  aria-label={isFr ? "Objectif hebdomadaire" : "Weekly study goal"}
                  value={weeklyGoal.target_lessons ? String(weeklyGoal.target_lessons) : ""}
                  onChange={(e) =>
                    updateGoalMutation.mutate(e.target.value ? parseInt(e.target.value, 10) : null)
                  }
                  className="w-auto min-h-9 py-1.5 text-xs"
                >
                  <option value="">{isFr ? "Objectif hebdo : aucun" : "Weekly goal: none"}</option>
                  <option value="2">{isFr ? "2 leçons / semaine" : "2 lessons / week"}</option>
                  <option value="3">{isFr ? "3 leçons / semaine" : "3 lessons / week"}</option>
                  <option value="5">{isFr ? "5 leçons / semaine" : "5 lessons / week"}</option>
                </Select>
              </div>

              {/* Chapters by Level */}
              {visibleLevels.map((lvl) => {
                const lvlLessons = lessons.filter((l) => l.level === lvl.level);
                return (
                  <section key={lvl.level} className="flex flex-col gap-3">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                      <div>
                        <h2 className="font-editorial text-2xl font-medium">{lvl.title}</h2>
                        <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                          {lvl.subtitle}
                        </p>
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <Badge tone={lvl.exam_passed ? "olive" : "neutral"} className="font-telemetry">
                          {lvl.completed_lessons}/{lvl.total_lessons}
                        </Badge>
                        <Button
                          size="sm"
                          variant={lvl.exam_passed ? "secondary" : "warm"}
                          onClick={() => setExamLevel(lvl.level)}
                        >
                          <Award className="w-3.5 h-3.5" />
                          {lvl.exam_passed
                            ? isFr
                              ? "Refaire l'examen"
                              : "Retake exam"
                            : isFr
                              ? `Examen Niveau ${lvl.level}`
                              : `Level ${lvl.level} Exam`}
                        </Button>
                      </div>
                    </div>

                    <div className="h-1.5 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{
                          width: `${lvl.progress_pct}%`,
                          backgroundColor: lvl.exam_passed ? "var(--accent-sage)" : "var(--accent-warm)",
                        }}
                      />
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                      {lvlLessons.map((lesson) => (
                        <Card
                          key={lesson.slug}
                          onClick={() => openLesson(lesson)}
                          className="p-4 sm:p-5 flex flex-col gap-2.5"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <Badge tone="neutral">{lesson.duration_min} min</Badge>
                              {lesson.recommended_reason && (
                                <Badge tone="warm">
                                  <Sparkles className="w-3 h-3" />
                                  {isFr ? "Suggéré" : "Suggested"}
                                </Badge>
                              )}
                              {lesson.due_for_review && (
                                <Badge tone="danger">
                                  {isFr ? "À réviser" : "Review"}
                                </Badge>
                              )}
                              {lesson.suggested_origin && !lesson.suggested_origin.discovered && (
                                <Badge tone="olive">
                                  {lesson.suggested_origin.flag} {lesson.suggested_origin.name}
                                </Badge>
                              )}
                            </div>
                            {lesson.completed && (
                              <CheckCircle2 className="w-5 h-5 shrink-0" style={{ color: "var(--accent-sage)" }} />
                            )}
                          </div>
                          <h3 className="font-editorial text-lg font-semibold leading-snug">
                            {lesson.title}
                          </h3>
                          <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                            {lesson.summary}
                          </p>
                          <div className="text-xs font-medium inline-flex items-center justify-between mt-auto pt-2" style={{ color: "var(--accent-warm)" }}>
                            <span className="inline-flex items-center gap-1">
                              <BookOpen className="w-3.5 h-3.5" />
                              {lesson.completed
                                ? isFr
                                  ? "Relire ou refaire le quiz"
                                  : "Review or retake quiz"
                                : isFr
                                  ? "Ouvrir la leçon"
                                  : "Start lesson"}
                            </span>
                            {lesson.xp_earned > 0 && (
                              <span className="font-telemetry text-[11px]" style={{ color: "var(--accent-sage)" }}>
                                +{lesson.xp_earned} XP
                              </span>
                            )}
                          </div>
                        </Card>
                      ))}
                    </div>
                  </section>
                );
              })}
            </div>
          )}

          {/* ==================== TAB 2: CONNECTED HANDS-ON LAB MISSIONS ==================== */}
          {tab === "missions" && (
            <div className="flex flex-col gap-4">
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {isFr
                  ? "Chaque mission se connecte directement à votre journal d'extraction BaristApp existant (zéro double saisie). Espacez librement vos essais au fil de vos cafés habituels."
                  : "Every lab mission connects directly to your real BaristApp extraction journal (zero duplicate logging). Space your pulls naturally across your regular coffee routine."}
              </p>
              <div className="grid grid-cols-1 gap-4">
                {missions.map((m) => {
                  const logged: Array<Record<string, any>> = Array.isArray(m.logged_extractions)
                    ? m.logged_extractions
                    : [];
                  const isCompleted = m.session?.status === "completed";
                  const isActive = m.session?.status === "active";
                  const readyToComplete = isActive && logged.length >= m.target_extractions;

                  return (
                    <Card key={m.id} className="flex flex-col gap-4">
                      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <Badge tone="neutral">
                              {isFr ? `Niveau ${m.level}` : `Level ${m.level}`}
                            </Badge>
                            <Badge tone="warm" className="font-telemetry">
                              +{m.xp_reward} XP
                            </Badge>
                            <Badge tone={isCompleted ? "olive" : isActive ? "warm" : "neutral"} className="font-telemetry">
                              {logged.length} / {m.target_extractions} {isFr ? "extractions" : "shots"}
                            </Badge>
                          </div>
                          <h3 className="font-editorial text-xl font-semibold mt-2">{m.title}</h3>
                          <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                            {m.goal}
                          </p>
                        </div>

                        <div className="flex flex-wrap gap-2 shrink-0">
                          {!m.session && (
                            <Button
                              size="sm"
                              onClick={() => startMissionMutation.mutate(m.id)}
                              disabled={startMissionMutation.isPending}
                            >
                              <Play className="w-3.5 h-3.5" />
                              {isFr ? "Lancer la mission" : "Start mission"}
                            </Button>
                          )}
                          {isActive && (
                            <Button
                              size="sm"
                              variant="warm"
                              onClick={() =>
                                navigate(
                                  `/extract?exercise=${encodeURIComponent(m.id)}&method=${encodeURIComponent(m.default_method)}`
                                )
                              }
                            >
                              <FlaskConical className="w-3.5 h-3.5" />
                              {isFr ? "Enregistrer un essai" : "Log lab shot"}
                            </Button>
                          )}
                        </div>
                      </div>

                      <ol className="text-xs list-decimal pl-5 flex flex-col gap-1" style={{ color: "var(--text-secondary)" }}>
                        {(m.protocol || []).map((step: string, i: number) => (
                          <li key={i}>{step}</li>
                        ))}
                      </ol>

                      {/* Side-by-side logged extractions comparison */}
                      {logged.length > 0 && (
                        <div className="rounded-2xl border overflow-x-auto" style={{ borderColor: "var(--border-subtle)" }}>
                          <table className="w-full text-xs text-left">
                            <thead style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-muted)" }}>
                              <tr>
                                <th className="px-3 py-2">#</th>
                                <th className="px-3 py-2">{isFr ? "Mouture" : "Grind"}</th>
                                <th className="px-3 py-2">{isFr ? "Dose → Tasse" : "Dose → Yield"}</th>
                                <th className="px-3 py-2">{isFr ? "Durée" : "Time"}</th>
                                <th className="px-3 py-2">{isFr ? "Ratio" : "Ratio"}</th>
                                <th className="px-3 py-2">{isFr ? "Note" : "Rating"}</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y font-telemetry" style={{ borderColor: "var(--border-subtle)" }}>
                              {logged.map((ex, idx) => (
                                <tr key={ex.id}>
                                  <td className="px-3 py-2">{idx + 1}</td>
                                  <td className="px-3 py-2">
                                    {ex.grind_setting ? `${ex.grind_setting} ${ex.grinder_unit || ""}` : "—"}
                                  </td>
                                  <td className="px-3 py-2">
                                    {ex.dose_g ?? "—"}g → {ex.yield_g ?? "—"}g
                                  </td>
                                  <td className="px-3 py-2">{ex.duration_s != null ? `${ex.duration_s}s` : "—"}</td>
                                  <td className="px-3 py-2">{ex.brew_ratio != null ? `1:${ex.brew_ratio}` : "—"}</td>
                                  <td className="px-3 py-2">{ex.rating != null ? `${ex.rating}/10` : "—"}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}

                      {/* Validate Mission Form */}
                      {readyToComplete && (
                        <div className="pt-2 border-t flex flex-col gap-3" style={{ borderColor: "var(--border-subtle)" }}>
                          <Field label={isFr ? "Vos impressions gustatives & conclusion" : "Your tasting notes & takeaway"}>
                            <Textarea
                              placeholder={
                                isFr
                                  ? "Quelle tasse était la plus équilibrée et pourquoi ?"
                                  : "Which shot tasted most balanced and why?"
                              }
                              value={reflections[m.id] || ""}
                              onChange={(e) =>
                                setReflections((prev) => ({ ...prev, [m.id]: e.target.value }))
                              }
                            />
                          </Field>
                          <div className="flex justify-end">
                            <Button
                              onClick={() =>
                                completeMissionMutation.mutate({
                                  sessionId: m.session.id,
                                  reflection: reflections[m.id] || "",
                                })
                              }
                              disabled={completeMissionMutation.isPending}
                            >
                              <CheckCircle2 className="w-4 h-4" />
                              {isFr ? "Valider & obtenir l'analyse" : "Complete & analyze"}
                            </Button>
                          </div>
                        </div>
                      )}

                      {/* Completed Mission Analysis */}
                      {isCompleted && m.session?.analysis && (
                        <div
                          className="rounded-2xl p-4 border text-xs flex flex-col gap-2"
                          style={{ backgroundColor: "var(--accent-sage-soft)", borderColor: "var(--accent-sage)" }}
                        >
                          <div className="font-semibold" style={{ color: "var(--accent-sage)" }}>
                            ✓ {m.session.analysis.summary}
                          </div>
                          <ul className="list-disc pl-4 flex flex-col gap-1">
                            {(m.session.analysis.highlights || []).map((h: string, i: number) => (
                              <li key={i}>{h}</li>
                            ))}
                          </ul>
                          {m.session.user_reflection && (
                            <p className="italic pt-1" style={{ color: "var(--text-secondary)" }}>
                              « {m.session.user_reflection} »
                            </p>
                          )}
                        </div>
                      )}
                    </Card>
                  );
                })}
              </div>
            </div>
          )}

          {/* ==================== TAB 3: ACHIEVEMENTS, CERTIFICATES & HISTORY ==================== */}
          {tab === "certificates" && (
            <div className="flex flex-col gap-6">
              {/* Internal Completion Certificates */}
              <section className="flex flex-col gap-3">
                <h2 className="font-editorial text-2xl font-medium">
                  {isFr ? "Attestations internes de réussite" : "Internal Completion Certificates"}
                </h2>
                {certificates.length === 0 ? (
                  <Card className="text-xs" style={{ color: "var(--text-secondary)" }}>
                    {isFr
                      ? "Réussissez l'évaluation finale d'un niveau (score ≥ 75 %) pour débloquer votre première attestation interne BaristApp."
                      : "Pass any level's final assessment (≥ 75%) to unlock your first internal BaristApp certificate."}
                  </Card>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {certificates.map((cert) => (
                      <Card
                        key={cert.certificate_code}
                        className="flex flex-col gap-2.5 border-2"
                        style={{ borderColor: "var(--accent-warm)" }}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <Badge tone="warm" className="font-telemetry">
                            {cert.certificate_code}
                          </Badge>
                          <span className="font-telemetry text-xs" style={{ color: "var(--accent-sage)" }}>
                            {cert.score}/{cert.total}
                          </span>
                        </div>
                        <h3 className="font-editorial text-xl font-semibold">{cert.title}</h3>
                        <p className="text-[11px] leading-relaxed" style={{ color: "var(--text-muted)" }}>
                          {cert.disclaimer}
                        </p>
                      </Card>
                    ))}
                  </div>
                )}
              </section>

              {/* Academy Achievements */}
              <section className="flex flex-col gap-3">
                <h2 className="font-editorial text-2xl font-medium">
                  {isFr ? "Succès Academy" : "Academy Achievements"}
                </h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {achievements.map((a) => (
                    <Card
                      key={a.id}
                      className="p-4 flex items-center justify-between gap-3"
                      style={{ opacity: a.unlocked ? 1 : 0.72 }}
                    >
                      <div>
                        <div className="font-semibold text-sm">{a.title}</div>
                        <div className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                          {a.criteria}
                        </div>
                      </div>
                      <Badge tone={a.unlocked ? "olive" : "neutral"} className="font-telemetry shrink-0">
                        {a.current}/{a.target}
                      </Badge>
                    </Card>
                  ))}
                </div>
              </section>

              {/* Learning History */}
              {learningHistory.length > 0 && (
                <Card className="flex flex-col gap-3">
                  <h2 className="font-editorial text-xl font-medium">
                    {isFr ? "Historique des apprentissages" : "Learning History"}
                  </h2>
                  <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                    {learningHistory.map((h, idx) => (
                      <div key={idx} className="py-2 flex items-center justify-between gap-3 text-xs">
                        <div className="min-w-0">
                          <span className="font-medium truncate block">{h.title}</span>
                          <span className="font-telemetry text-[11px]" style={{ color: "var(--text-muted)" }}>
                            {String(h.at).slice(0, 10)} · N{h.level}
                          </span>
                        </div>
                        <Badge tone="olive" className="font-telemetry shrink-0">
                          {h.score}/{h.total} · +{h.xp} XP
                        </Badge>
                      </div>
                    ))}
                  </div>
                </Card>
              )}
            </div>
          )}

          {/* ==================== TAB 4: PEDAGOGICAL COACH (AI + AI-FREE) ==================== */}
          {tab === "tutor" && (
            <Card className="flex flex-col gap-4">
              <div>
                <h2 className="font-editorial text-2xl font-medium">
                  {isFr ? "Coach pédagogique Coffee Academy" : "Coffee Academy Pedagogical Tutor"}
                </h2>
                <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {isFr
                    ? "Adapte ses explications et exercices à votre matériel réel enregistré (ex. De'Longhi La Specialista Arte, Kingrinder K2…). Fonctionne 100 % sans IA et s'enrichit automatiquement si un fournisseur IA est configuré dans Paramètres."
                    : "Adapts explanations and drills to your real registered equipment (e.g., De'Longhi La Specialista Arte, Kingrinder K2…). Works 100% AI-free and upgrades automatically when an AI provider is enabled in Settings."}
                </p>
              </div>

              <div className="flex flex-wrap gap-2">
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={tutorMutation.isPending}
                  onClick={() => tutorMutation.mutate({ mode: "analyze_quiz_errors" })}
                >
                  {isFr ? "Analyser mes erreurs aux quiz" : "Analyze my quiz mistakes"}
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={tutorMutation.isPending}
                  onClick={() => tutorMutation.mutate({ mode: "review_plan" })}
                >
                  {isFr ? "Notions à réviser" : "Build my review plan"}
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={tutorMutation.isPending}
                  onClick={() =>
                    tutorMutation.mutate({
                      mode: "custom_exercise",
                      lesson_slug: "l2-grinder-grind",
                    })
                  }
                >
                  {isFr ? "Exercice adapté à mon matériel" : "Exercise for my gear"}
                </Button>
              </div>

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (!tutorQuestion.trim()) return;
                  tutorMutation.mutate({
                    mode: "ask_lesson",
                    question: tutorQuestion.trim(),
                  });
                }}
                className="flex flex-col sm:flex-row gap-2"
              >
                <Input
                  placeholder={
                    isFr
                      ? "Posez une question sur un cours, la mouture, l'eau ou votre matériel…"
                      : "Ask a question about any lesson, grind, water, or your gear…"
                  }
                  value={tutorQuestion}
                  onChange={(e) => setTutorQuestion(e.target.value)}
                />
                <Button type="submit" disabled={tutorMutation.isPending || !tutorQuestion.trim()}>
                  <Sparkles className="w-4 h-4" />
                  {isFr ? "Demander" : "Ask"}
                </Button>
              </form>

              {tutorReply && (
                <div
                  className="rounded-2xl p-4 border text-xs leading-relaxed whitespace-pre-wrap flex flex-col gap-2"
                  style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone={tutorReply.used_ai ? "warm" : "olive"}>
                      {tutorReply.used_ai ? tutorReply.provider : isFr ? "Tuteur local sans IA" : "AI-free local tutor"}
                    </Badge>
                    {Array.isArray(tutorReply.equipment_referenced) &&
                      tutorReply.equipment_referenced.map((eq: string) => (
                        <Badge key={eq} tone="neutral">
                          {eq}
                        </Badge>
                      ))}
                  </div>
                  <div>{tutorReply.reply}</div>
                </div>
              )}
            </Card>
          )}
        </>
      )}

      {/* ==================== LESSON READER + MULTI-TYPE QUIZ MODAL ==================== */}
      <Modal
        open={Boolean(activeLesson)}
        onClose={() => setActiveLesson(null)}
        title={activeLesson?.title ?? ""}
      >
        {activeLesson && (
          <div className="flex flex-col gap-5 text-sm leading-relaxed">
            {/* Objective + Metadata */}
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="neutral">
                {isFr ? `Niveau ${activeLesson.level}` : `Level ${activeLesson.level}`}
              </Badge>
              <Badge tone="neutral">{activeLesson.duration_min} min</Badge>
              {activeLesson.suggested_origin && (
                <Link to="/passport" onClick={() => setActiveLesson(null)}>
                  <Badge tone="olive">
                    <Globe className="w-3 h-3" />
                    {activeLesson.suggested_origin.flag} {activeLesson.suggested_origin.name}
                  </Badge>
                </Link>
              )}
            </div>

            {activeLesson.objective && (
              <div
                className="rounded-2xl p-3.5 border text-xs"
                style={{ backgroundColor: "var(--accent-warm-soft)", borderColor: "transparent" }}
              >
                <strong>{isFr ? "Objectif pédagogique" : "Learning objective"}:</strong>{" "}
                {activeLesson.objective}
              </div>
            )}

            {/* Detailed Course Sections */}
            {(activeLesson.sections || []).map((sec: any, idx: number) => (
              <div key={idx}>
                <h3 className="font-editorial text-lg font-semibold mb-1">{sec.heading}</h3>
                <p className="text-xs sm:text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {sec.body}
                </p>
              </div>
            ))}

            {/* Inline SVG Educational Diagram */}
            {activeLesson.diagram_key && (
              <AcademyDiagram diagramKey={activeLesson.diagram_key} isFr={isFr} />
            )}

            {activeLesson.example && (
              <div
                className="rounded-xl p-3.5 border text-xs"
                style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
              >
                <strong>{isFr ? "Exemple concret" : "Concrete example"}:</strong> {activeLesson.example}
              </div>
            )}

            {Array.isArray(activeLesson.common_mistakes) && activeLesson.common_mistakes.length > 0 && (
              <div
                className="rounded-xl p-3.5 border text-xs flex flex-col gap-1"
                style={{ backgroundColor: "var(--danger-soft)", borderColor: "transparent" }}
              >
                <strong style={{ color: "var(--danger)" }}>
                  {isFr ? "Erreurs fréquentes à éviter" : "Common mistakes to avoid"}
                </strong>
                <ul className="list-disc pl-4 flex flex-col gap-1">
                  {activeLesson.common_mistakes.map((m: string, i: number) => (
                    <li key={i}>{m}</li>
                  ))}
                </ul>
              </div>
            )}

            {activeLesson.exercise && (
              <div
                className="rounded-xl p-3.5 border text-xs flex flex-col gap-2"
                style={{ backgroundColor: "var(--accent-sage-soft)", borderColor: "transparent" }}
              >
                <div>
                  <strong>{isFr ? "Exercice pratique" : "Hands-on exercise"}:</strong>{" "}
                  {activeLesson.exercise}
                </div>
                {activeLesson.related_mission_id && (
                  <div>
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => {
                        setActiveLesson(null);
                        setTab("missions");
                      }}
                    >
                      <FlaskConical className="w-3.5 h-3.5" />
                      {isFr ? "Ouvrir la mission connectée" : "Open connected lab mission"}
                    </Button>
                  </div>
                )}
              </div>
            )}

            {Array.isArray(activeLesson.takeaways) && activeLesson.takeaways.length > 0 && (
              <div className="rounded-xl p-3.5 border text-xs" style={{ borderColor: "var(--border-subtle)" }}>
                <strong className="block mb-1">
                  {isFr ? "À retenir (essentiel)" : "Key takeaways"}
                </strong>
                <ul className="list-disc pl-4 flex flex-col gap-1" style={{ color: "var(--text-secondary)" }}>
                  {activeLesson.takeaways.map((tk: string, i: number) => (
                    <li key={i}>{tk}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Quick Lesson Tutor Buttons */}
            <div className="flex flex-wrap gap-2">
              <Button
                size="sm"
                variant="secondary"
                onClick={() => {
                  tutorMutation.mutate({
                    mode: "alternative_explanation",
                    lesson_slug: activeLesson.slug,
                  });
                  setActiveLesson(null);
                  setTab("tutor");
                }}
              >
                <Bot className="w-3.5 h-3.5" />
                {isFr ? "Explication alternative" : "Alternative explanation"}
              </Button>
              <Button
                size="sm"
                variant="secondary"
                onClick={() => {
                  tutorMutation.mutate({
                    mode: "custom_exercise",
                    lesson_slug: activeLesson.slug,
                  });
                  setActiveLesson(null);
                  setTab("tutor");
                }}
              >
                <Sparkles className="w-3.5 h-3.5" />
                {isFr ? "Adapter à mon matériel" : "Adapt to my gear"}
              </Button>
            </div>

            {/* Interactive Quiz */}
            {Array.isArray(activeLesson.quiz) && activeLesson.quiz.length > 0 && (
              <div className="pt-4 border-t flex flex-col gap-4" style={{ borderColor: "var(--border-subtle)" }}>
                <h3 className="font-editorial text-xl font-semibold">Quiz</h3>
                {activeLesson.quiz.map((q: any, qIdx: number) => {
                  const typeLbl = QUIZ_TYPE_LABELS[q.type || "mcq"]?.[isFr ? "fr" : "en"] || "Quiz";
                  const qFeedback = quizResult?.feedback?.[qIdx];
                  return (
                    <div key={qIdx} className="flex flex-col gap-2">
                      <div className="flex items-center gap-2">
                        <Badge tone="neutral">{typeLbl}</Badge>
                      </div>
                      <div className="font-medium text-sm">{q.question}</div>
                      <div className="flex flex-col gap-1.5">
                        {q.options.map((opt: string, optIdx: number) => (
                          <button
                            key={optIdx}
                            type="button"
                            onClick={() =>
                              setAnswers((prev) => prev.map((v, i) => (i === qIdx ? optIdx : v)))
                            }
                            className="text-left px-3.5 py-2.5 rounded-xl text-xs border cursor-pointer"
                            style={{
                              backgroundColor:
                                answers[qIdx] === optIdx ? "var(--accent-warm-soft)" : "var(--bg-subtle)",
                              borderColor:
                                answers[qIdx] === optIdx ? "var(--accent-warm)" : "var(--border-subtle)",
                            }}
                          >
                            {opt}
                          </button>
                        ))}
                      </div>
                      {qFeedback && (
                        <div
                          className="rounded-xl p-3 text-xs border"
                          style={{
                            backgroundColor: qFeedback.correct ? "var(--accent-sage-soft)" : "var(--danger-soft)",
                            borderColor: qFeedback.correct ? "var(--accent-sage)" : "var(--danger)",
                          }}
                        >
                          <strong>{qFeedback.correct ? (isFr ? "Exact !" : "Correct!") : isFr ? "À revoir" : "Review"}:</strong>{" "}
                          {qFeedback.explanation}
                        </div>
                      )}
                    </div>
                  );
                })}

                <div className="flex items-center justify-between gap-2">
                  {quizResult && (
                    <Badge tone={quizResult.passed ? "olive" : "danger"} className="font-telemetry">
                      Score: {quizResult.score}/{quizResult.total}
                    </Badge>
                  )}
                  <Button
                    disabled={answers.some((a) => a < 0) || submitQuizMutation.isPending}
                    onClick={() => submitQuizMutation.mutate({ slug: activeLesson.slug, ans: answers })}
                  >
                    {quizResult
                      ? isFr
                        ? "Refaire le quiz"
                        : "Retake quiz"
                      : isFr
                        ? "Valider mes réponses"
                        : "Submit answers"}
                  </Button>
                </div>
              </div>
            )}

            {Array.isArray(activeLesson.sources) && activeLesson.sources.length > 0 && (
              <div className="pt-2 border-t text-[11px]" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
                <strong>Sources:</strong> {activeLesson.sources.join(" · ")}
              </div>
            )}
          </div>
        )}
      </Modal>

      {/* ==================== LEVEL FINAL EXAM MODAL ==================== */}
      <Modal
        open={examLevel !== null}
        onClose={() => setExamLevel(null)}
        title={(examData as Record<string, any> | undefined)?.title || (isFr ? "Évaluation finale" : "Final Assessment")}
      >
        {loadingExam || !examData ? (
          <Skeleton className="h-56" />
        ) : (
          <div className="flex flex-col gap-4 text-sm">
            <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
              {isFr
                ? `Seuil de réussite : ${(examData as any).pass_threshold_pct} % (+${(examData as any).xp_reward} XP et attestation interne BaristApp). Vous pouvez repasser l'examen autant de fois que souhaité.`
                : `Pass score: ${(examData as any).pass_threshold_pct}% (+${(examData as any).xp_reward} XP & internal BaristApp certificate). Retake anytime.`}
            </p>

            {((examData as any).questions || []).map((q: any, qIdx: number) => {
              const fb = examResult?.feedback?.[qIdx];
              return (
                <div key={qIdx} className="flex flex-col gap-2">
                  <div className="font-medium text-sm">
                    {qIdx + 1}. {q.question}
                  </div>
                  <div className="flex flex-col gap-1.5">
                    {q.options.map((opt: string, optIdx: number) => (
                      <button
                        key={optIdx}
                        type="button"
                        onClick={() =>
                          setExamAnswers((prev) => prev.map((v, i) => (i === qIdx ? optIdx : v)))
                        }
                        className="text-left px-3.5 py-2.5 rounded-xl text-xs border cursor-pointer"
                        style={{
                          backgroundColor:
                            examAnswers[qIdx] === optIdx ? "var(--accent-warm-soft)" : "var(--bg-subtle)",
                          borderColor:
                            examAnswers[qIdx] === optIdx ? "var(--accent-warm)" : "var(--border-subtle)",
                        }}
                      >
                        {opt}
                      </button>
                    ))}
                  </div>
                  {fb && (
                    <div
                      className="rounded-xl p-3 text-xs border"
                      style={{
                        backgroundColor: fb.correct ? "var(--accent-sage-soft)" : "var(--danger-soft)",
                        borderColor: fb.correct ? "var(--accent-sage)" : "var(--danger)",
                      }}
                    >
                      {fb.explanation}
                    </div>
                  )}
                </div>
              );
            })}

            {examResult && (
              <div
                className="rounded-2xl p-4 border text-xs flex flex-col gap-1"
                style={{
                  backgroundColor: examResult.passed ? "var(--accent-sage-soft)" : "var(--danger-soft)",
                  borderColor: examResult.passed ? "var(--accent-sage)" : "var(--danger)",
                }}
              >
                <strong>
                  Score: {examResult.score}/{examResult.total} ({examResult.score_pct}%)
                </strong>
                {examResult.certificate_code && (
                  <span className="font-telemetry">
                    {examResult.certificate_title} — {examResult.certificate_code}
                  </span>
                )}
                <span className="text-[11px] opacity-80">{examResult.certificate_disclaimer}</span>
              </div>
            )}

            <div className="flex justify-end">
              <Button
                disabled={examAnswers.some((a) => a < 0) || submitExamMutation.isPending}
                onClick={() => submitExamMutation.mutate({ lvl: examLevel!, ans: examAnswers })}
              >
                {isFr ? "Soumettre l'évaluation" : "Submit assessment"}
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
