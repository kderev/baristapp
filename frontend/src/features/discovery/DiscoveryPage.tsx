import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Heart } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Button, Card, Skeleton, Tabs } from "@/components/ui/Primitives";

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
          <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">
            {isFr ? "Découverte de cafés" : "Coffee Discovery"}
          </h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {d.disclaimer}
          </p>
        </div>

      </header>

      <Tabs
        value={mode}
        onChange={setMode}
        tabs={[
          ["match", isFr ? "Selon mon profil" : "Match my palate"],
          ["explore", isFr ? "Sortir de mes habitudes" : "Explore new territory"],
        ]}
      />

      {isLoading ? (
        <Skeleton className="h-48" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {recs.map((item) => (
            <Card key={item.id} className="flex flex-col gap-3">
              <div>
                <h2 className="font-editorial text-xl font-semibold">{item.title}</h2>
                <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                  {[
                    isFr ? "Profil générique" : "Generic profile",
                    item.varietal,
                    item.process,
                    t(`coffees.roastLevels.${item.roast_level}`),
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
              </div>

              {(item.typical_notes || []).length > 0 && (
                <p style={{ color: "var(--accent-warm)" }}>{item.typical_notes.join(", ")}</p>
              )}

              <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {item.why}
              </p>

              <div className="flex pt-1 mt-auto">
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
