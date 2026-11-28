import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookOpen, CheckCircle2, GraduationCap, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, Modal, Skeleton } from "@/components/ui/Primitives";

export function AcademyPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [trackFilter, setTrackFilter] = useState<string>("");
  const [activeLesson, setActiveLesson] = useState<Record<string, any> | null>(null);
  const [answers, setAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<Record<string, any> | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["academy-lessons"],
    queryFn: api.getAcademyLessons,
  });

  const submitQuizMutation = useMutation({
    mutationFn: ({ slug, ans }: { slug: string; ans: number[] }) =>
      api.submitAcademyQuiz(slug, ans),
    onSuccess: (res) => {
      setQuizResult(res);
      void queryClient.invalidateQueries({ queryKey: ["academy-lessons"] });
      notify(res.passed ? (isFr ? "Leçon validée !" : "Lesson completed!") : (isFr ? "Réessayez le quiz" : "Try the quiz again"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const d = (data ?? {}) as Record<string, any>;
  const lessons: Array<Record<string, any>> = Array.isArray(d.lessons) ? d.lessons : [];
  const filtered = trackFilter ? lessons.filter((l) => l.track === trackFilter) : lessons;

  const openLesson = (lesson: Record<string, any>) => {
    setActiveLesson(lesson);
    setAnswers(new Array((lesson.quiz || []).length).fill(-1));
    setQuizResult(null);
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">Barista Academy</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Cours structurés, scientifiquement nuancés et reliés à vos dégustations réelles."
              : "Structured, scientifically nuanced lessons linked to your real tastings."}
          </p>
        </div>
        <Badge tone="olive" className="font-telemetry">
          <GraduationCap className="w-3.5 h-3.5" />
          {d.completed_lessons ?? 0} / {d.total_lessons ?? 0}
        </Badge>
      </header>

      {/* Track filter */}
      <div className="flex flex-wrap gap-2">
        {[
          ["", t("app.all")],
          ["beginner", t("onboarding.levels.beginner")],
          ["intermediate", isFr ? "Intermédiaire" : "Intermediate"],
          ["advanced", isFr ? "Avancé" : "Advanced"],
        ].map(([val, label]) => (
          <button
            key={val || "all"}
            type="button"
            onClick={() => setTrackFilter(val)}
            className="px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
            style={{
              backgroundColor: trackFilter === val ? "var(--accent-primary)" : "var(--bg-surface)",
              color: trackFilter === val ? "var(--accent-primary-fg)" : "var(--text-secondary)",
              borderColor: trackFilter === val ? "var(--accent-primary)" : "var(--border-subtle)",
            }}
          >
            {label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <Skeleton className="h-48" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filtered.map((lesson) => (
            <Card
              key={lesson.slug}
              onClick={() => openLesson(lesson)}
              className="flex flex-col gap-3"
            >
              <div className="flex items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-1.5">
                  <Badge>{lesson.track}</Badge>
                  <Badge tone="neutral">{lesson.duration_min} min</Badge>
                  {lesson.recommended_reason && (
                    <Badge tone="warm">
                      <Sparkles className="w-3 h-3" />
                      {isFr ? "Suggéré selon vos tasses" : "Suggested for your shots"}
                    </Badge>
                  )}
                </div>
                {lesson.completed && (
                  <CheckCircle2 className="w-5 h-5 shrink-0" style={{ color: "var(--accent-primary)" }} />
                )}
              </div>
              <h2 className="font-editorial text-xl font-semibold">{lesson.title}</h2>
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {lesson.summary}
              </p>
              <div className="text-xs font-medium inline-flex items-center gap-1 mt-auto pt-2" style={{ color: "var(--accent-primary)" }}>
                <BookOpen className="w-3.5 h-3.5" />
                {isFr ? "Lire le cours & faire le quiz" : "Read lesson & take quiz"}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Full lesson reader + interactive quiz modal */}
      <Modal open={Boolean(activeLesson)} onClose={() => setActiveLesson(null)} title={activeLesson?.title ?? ""}>
        {activeLesson && (
          <div className="flex flex-col gap-5 text-sm leading-relaxed">
            {(activeLesson.sections || []).map((sec: any, idx: number) => (
              <div key={idx}>
                <h3 className="font-editorial text-lg font-semibold mb-1">{sec.heading}</h3>
                <p style={{ color: "var(--text-secondary)" }}>{sec.body}</p>
              </div>
            ))}

            {activeLesson.example && (
              <div className="rounded-xl p-3.5 border text-xs" style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}>
                <strong>{isFr ? "Exemple concret" : "Concrete example"}:</strong> {activeLesson.example}
              </div>
            )}

            {activeLesson.exercise && (
              <div className="rounded-xl p-3.5 border text-xs" style={{ backgroundColor: "var(--accent-primary-soft)", borderColor: "transparent" }}>
                <strong>{isFr ? "Exercice pratique" : "Hands-on exercise"}:</strong> {activeLesson.exercise}
              </div>
            )}

            {/* Interactive Quiz */}
            {Array.isArray(activeLesson.quiz) && activeLesson.quiz.length > 0 && (
              <div className="pt-3 border-t flex flex-col gap-3" style={{ borderColor: "var(--border-subtle)" }}>
                <h3 className="font-editorial text-lg font-semibold">Quiz</h3>
                {activeLesson.quiz.map((q: any, qIdx: number) => (
                  <div key={qIdx} className="flex flex-col gap-2">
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
                              answers[qIdx] === optIdx ? "var(--accent-primary-soft)" : "var(--bg-subtle)",
                            borderColor:
                              answers[qIdx] === optIdx ? "var(--accent-primary)" : "var(--border-subtle)",
                          }}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}

                {quizResult && (
                  <div
                    className="rounded-xl p-3.5 text-xs border"
                    style={{
                      backgroundColor: quizResult.passed ? "var(--accent-primary-soft)" : "var(--danger-soft)",
                      borderColor: quizResult.passed ? "var(--accent-primary)" : "var(--danger)",
                    }}
                  >
                    <strong>
                      Score: {quizResult.score}/{quizResult.total}
                    </strong>
                    {quizResult.feedback?.[0]?.explanation && (
                      <p className="mt-1">{quizResult.feedback[0].explanation}</p>
                    )}
                  </div>
                )}

                <Button
                  disabled={answers.some((a) => a < 0) || submitQuizMutation.isPending}
                  onClick={() => submitQuizMutation.mutate({ slug: activeLesson.slug, ans: answers })}
                >
                  {isFr ? "Valider mes réponses" : "Submit answers"}
                </Button>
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
    </div>
  );
}
