import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Compass, Heart, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, Skeleton } from "@/components/ui/Primitives";

export function DiscoveryPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [mode, setMode] = useState<"match" | "explore">("match");

  const { data, isLoading } = useQuery({
    queryKey: ["discovery", mode],
    queryFn: () => api.getDiscovery(mode),
  });

  const wishlistMutation = useMutation({
    mutationFn: (id: string) => api.saveDiscoveryWishlist(id),
    onSuccess: (res) => {
      void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      notify(`${res.name} → ${t("coffees.statuses.wishlist")}`);
    },
  });

  const d = (data ?? {}) as Record<string, any>;
  const recs: Array<Record<string, any>> = Array.isArray(d.recommendations) ? d.recommendations : [];

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">
            {isFr ? "Découverte de cafés" : "Coffee Discovery"}
          </h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {d.disclaimer}
          </p>
        </div>

        <div
          className="inline-flex rounded-xl p-1 border text-xs font-medium"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <button
            type="button"
            onClick={() => setMode("match")}
            className="px-3 py-1.5 rounded-lg cursor-pointer"
            style={
              mode === "match"
                ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                : { color: "var(--text-secondary)" }
            }
          >
            {isFr ? "Selon mon profil" : "Match my palate"}
          </button>
          <button
            type="button"
            onClick={() => setMode("explore")}
            className="px-3 py-1.5 rounded-lg cursor-pointer"
            style={
              mode === "explore"
                ? { backgroundColor: "var(--accent-warm)", color: "#FFFFFF" }
                : { color: "var(--text-secondary)" }
            }
          >
            {isFr ? "Sortir de mes habitudes" : "Explore new territory"}
          </button>
        </div>
      </header>

      {isLoading ? (
        <Skeleton className="h-48" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {recs.map((item) => (
            <Card key={item.id} className="flex flex-col gap-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-1.5 mb-1">
                    <Badge tone="neutral">
                      <Compass className="w-3 h-3" />
                      {isFr ? "Profil générique" : "Generic origin profile"}
                    </Badge>
                    <Badge tone="olive">{t(`coffees.roastLevels.${item.roast_level}`)}</Badge>
                  </div>
                  <h2 className="font-editorial text-xl font-semibold">{item.title}</h2>
                  <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
                    {item.varietal} · {item.process}
                  </p>
                </div>
                <Sparkles className="w-4 h-4 shrink-0" style={{ color: "var(--accent-warm)" }} />
              </div>

              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {item.why}
              </p>

              <div className="flex flex-wrap gap-1.5">
                {(item.typical_notes || []).map((n: string) => (
                  <Badge key={n} tone="warm">{n}</Badge>
                ))}
              </div>

              <div className="flex justify-end pt-2 mt-auto border-t" style={{ borderColor: "var(--border-subtle)" }}>
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={wishlistMutation.isPending}
                  onClick={() => wishlistMutation.mutate(item.id)}
                >
                  <Heart className="w-3.5 h-3.5" />
                  {isFr ? "Ajouter à ma liste d'envies" : "Save to wishlist"}
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
