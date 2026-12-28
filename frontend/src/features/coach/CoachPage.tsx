import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Bot, MessageSquare, Plus, Send, Settings, Sparkles, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, Input } from "@/components/ui/Primitives";

const SUGGESTED_QUESTIONS_FR = [
  "Pourquoi mon espresso est-il trop acide ?",
  "Quel réglage devrais-je tester demain ?",
  "Quelle différence entre un café lavé et un café nature ?",
  "Comment obtenir davantage de notes fruitées et d'agrumes ?",
];

const SUGGESTED_QUESTIONS_EN = [
  "Why does my espresso taste too sour?",
  "What adjustment should I try tomorrow?",
  "What is the difference between washed and natural process?",
  "How can I highlight citrus and fruity notes?",
];

export function CoachPage() {
  const { locale, t } = useI18n();
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [message, setMessage] = useState("");
  const [includeContext, setIncludeContext] = useState(true);

  const { data: aiConfig } = useQuery({
    queryKey: ["ai-config"],
    queryFn: api.getAIConfig,
  });

  const { data: conversations = [] } = useQuery({
    queryKey: ["coach-conversations"],
    queryFn: api.listConversations,
  });

  const { data: activeConversation } = useQuery({
    queryKey: ["coach-conversation", activeConvId],
    queryFn: () => api.getConversation(activeConvId!),
    enabled: Boolean(activeConvId),
  });

  const askMutation = useMutation({
    mutationFn: (text: string) =>
      api.askCoach({
        conversation_id: activeConvId,
        message: text,
        include_context: includeContext,
      }),
    onSuccess: (conv) => {
      setActiveConvId(conv.id);
      setMessage("");
      void queryClient.invalidateQueries({ queryKey: ["coach-conversations"] });
      void queryClient.invalidateQueries({ queryKey: ["coach-conversation", conv.id] });
      void queryClient.invalidateQueries({ queryKey: ["ai-config"] });
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteConversation(id),
    onSuccess: (_res, id) => {
      if (activeConvId === id) setActiveConvId(null);
      void queryClient.invalidateQueries({ queryKey: ["coach-conversations"] });
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || askMutation.isPending) return;
    askMutation.mutate(message.trim());
  };

  const suggestions = locale === "en" ? SUGGESTED_QUESTIONS_EN : SUGGESTED_QUESTIONS_FR;
  const aiActive = Boolean(aiConfig?.enabled && aiConfig.provider !== "none");

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">{t("coach.title")}</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {t("coach.subtitle")}
          </p>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <Badge tone={aiActive ? "olive" : "neutral"}>
            {aiActive ? `${aiConfig?.provider} · ${aiConfig?.model_name || "default"}` : t("coach.modeDeterministic")}
          </Badge>
          <Link
            to="/settings"
            className="inline-flex items-center justify-center gap-2 min-h-10 px-4 text-sm font-semibold whitespace-nowrap rounded-full border hover:opacity-90"
            style={{
              backgroundColor: "var(--bg-surface)",
              color: "var(--text-primary)",
              borderColor: "var(--border-strong)",
            }}
          >
            <Settings className="w-3.5 h-3.5" />
            {t("coach.configureAI")}
          </Link>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-[240px_1fr] gap-4 items-start">
        {/* Conversation list */}
        <Card className="p-3.5 flex flex-col gap-2">
          <Button
            size="sm"
            variant="secondary"
            onClick={() => setActiveConvId(null)}
            className="w-full justify-start"
          >
            <Plus className="w-4 h-4" />
            {t("coach.newConversation")}
          </Button>

          {conversations.length === 0 ? (
            <p className="text-sm px-2 py-3" style={{ color: "var(--text-muted)" }}>
              {t("coach.noConversations")}
            </p>
          ) : (
            <div className="flex flex-col gap-1 max-h-64 overflow-y-auto">
              {conversations.map((conv) => (
                <div
                  key={conv.id}
                  className="flex items-center justify-between gap-1 rounded-xl px-2.5 py-2 text-xs cursor-pointer"
                  style={{
                    backgroundColor:
                      activeConvId === conv.id ? "var(--accent-primary-soft)" : "transparent",
                    color: activeConvId === conv.id ? "var(--accent-primary)" : "var(--text-secondary)",
                  }}
                  onClick={() => setActiveConvId(conv.id)}
                >
                  <span className="truncate flex items-center gap-1.5">
                    <MessageSquare className="w-3.5 h-3.5 shrink-0" />
                    <span className="truncate">{conv.title}</span>
                  </span>
                  <button
                    type="button"
                    aria-label={t("app.delete")}
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteMutation.mutate(conv.id);
                    }}
                    className="p-1 rounded-md opacity-60 hover:opacity-100 cursor-pointer"
                  >
                    <Trash2 className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Active chat panel */}
        <Card className="p-5 flex flex-col gap-4 min-h-[420px]">
          {!activeConversation || activeConversation.messages.length === 0 ? (
            <div className="my-auto flex flex-col items-center text-center gap-4 py-6">
              <div
                className="w-12 h-12 rounded-2xl grid place-items-center"
                style={{ backgroundColor: "var(--accent-primary-soft)", color: "var(--accent-primary)" }}
              >
                <Sparkles className="w-6 h-6" />
              </div>
              <div className="max-w-md">
                <h2 className="font-editorial text-xl font-semibold">{t("coach.emptyTitle")}</h2>
                <p className="text-sm mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {aiActive ? t("coach.emptyHintAI") : t("coach.emptyHintNoAI")}
                </p>
              </div>
              <div className="flex flex-wrap justify-center gap-2 max-w-lg">
                {suggestions.map((q) => (
                  <button
                    key={q}
                    type="button"
                    disabled={askMutation.isPending}
                    onClick={() => askMutation.mutate(q)}
                    className="text-xs px-3 py-2 rounded-xl border text-left cursor-pointer hover:border-[var(--accent-primary)]"
                    style={{
                      backgroundColor: "var(--bg-subtle)",
                      borderColor: "var(--border-subtle)",
                      color: "var(--text-primary)",
                    }}
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex flex-col gap-3 flex-1">
              {activeConversation.messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex flex-col gap-1 max-w-[92%] ${
                    msg.role === "user" ? "self-end items-end" : "self-start items-start"
                  }`}
                >
                  <div
                    className="rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap leading-relaxed border"
                    style={
                      msg.role === "user"
                        ? {
                            backgroundColor: "var(--accent-primary)",
                            color: "var(--accent-primary-fg)",
                            borderColor: "transparent",
                          }
                        : {
                            backgroundColor: "var(--bg-canvas)",
                            color: "var(--text-primary)",
                            borderColor: "var(--border-subtle)",
                          }
                    }
                  >
                    {msg.content.split(/(\*\*[^*]+\*\*)/g).map((part, idx) =>
                      part.startsWith("**") && part.endsWith("**") ? (
                        <strong key={idx} className="font-semibold">
                          {part.slice(2, -2)}
                        </strong>
                      ) : (
                        <span key={idx}>{part}</span>
                      )
                    )}
                  </div>
                  {msg.role === "assistant" && (
                    <div className="flex items-center gap-2 text-xs px-1" style={{ color: "var(--text-muted)" }}>
                      <Bot className="w-3 h-3" />
                      <span>{msg.provider_used || "coach"}</span>
                      {msg.model_used && <span>· {msg.model_used}</span>}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Input composer */}
          <form onSubmit={handleSubmit} className="pt-3 border-t flex flex-col gap-2.5" style={{ borderColor: "var(--border-subtle)" }}>
            <label className="inline-flex items-center gap-2 text-xs cursor-pointer" style={{ color: "var(--text-secondary)" }}>
              <input
                type="checkbox"
                checked={includeContext}
                onChange={(e) => setIncludeContext(e.target.checked)}
                className="accent-[var(--accent-primary)]"
              />
              {t("coach.shareContextLabel")}
            </label>
            <div className="flex gap-2">
              <Input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder={t("coach.inputPlaceholder")}
                disabled={askMutation.isPending}
              />
              <Button type="submit" disabled={askMutation.isPending || !message.trim()}>
                <Send className="w-4 h-4" />
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </div>
  );
}
