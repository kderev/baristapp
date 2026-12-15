import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { I18nProvider } from "@/i18n";
import { api } from "@/lib/api";
import { QuickLogDrawer } from "@/features/today/QuickLogDrawer";
import type { DashboardToday } from "@/lib/types";

vi.mock("@/lib/api", () => ({ api: { createExtraction: vi.fn() } }));
vi.mock("@/app/OfflineSyncProvider", () => ({ useOfflineSync: () => ({ online: true }) }));
vi.mock("@/components/ui/ToastProvider", () => ({ useToast: () => ({ notify: vi.fn() }) }));

afterEach(() => {
  vi.clearAllMocks();
  localStorage.removeItem("baristapp_locale");
});

function openDrawer(locale = "fr") {
  localStorage.setItem("baristapp_locale", locale);
  const dashboard = {
    last_extraction: { dose_g: 18, yield_g: 36, tasting: { overall_rating: 9 } },
  } as DashboardToday;
  render(
    <QueryClientProvider client={new QueryClient()}>
      <I18nProvider>
        <QuickLogDrawer open onClose={vi.fn()} dashboard={dashboard} />
      </I18nProvider>
    </QueryClientProvider>
  );
}

const button = (name: string) => screen.getByRole("button", { name });
const tap = (name: string) => fireEvent.click(button(name));

async function save(tasting: Record<string, unknown> | null, label = "Enregistrer en 1 clic") {
  tap(label);
  await waitFor(() => expect(api.createExtraction).toHaveBeenCalledWith(
    expect.objectContaining({ dose_g: 18, yield_g: 36, tasting })
  ));
}

describe("QuickLogDrawer", () => {
  it("keeps recipe values without inventing a rating or sensory assessment", async () => {
    openDrawer();
    expect(button("Équilibré")).toHaveAttribute("aria-pressed", "false");
    await save(null);
  });

  it("distinguishes selecting zero directly from leaving the rating unset", async () => {
    openDrawer();
    fireEvent.click(screen.getByRole("slider"));
    expect(screen.getByText("0.0 / 10")).toBeVisible();
    await save({ overall_rating: 0, aromas: [] });
  });

  it("offers every half point and clamps both ends", async () => {
    openDrawer();
    const slider = screen.getByRole("slider", { name: "Appréciation générale" });
    expect(slider).toHaveAttribute("min", "0");
    expect(slider).toHaveAttribute("max", "10");
    expect(slider).toHaveAttribute("step", "0.5");
    for (let n = 1; n <= 10; n++) {
      tap(String(n));
      expect(slider).toHaveValue(String(n));
    }
    expect(button("+0.5")).toBeDisabled();
    for (let step = 19; step >= 0; step--) {
      tap("-0.5");
      expect(screen.getByText(`${(step / 2).toFixed(1)} / 10`)).toBeVisible();
    }
    expect(button("-0.5")).toBeDisabled();
    await save({ overall_rating: 0, aromas: [] });
  });

  it.each([3.5, 4, 6.5, 10])("saves %s without a deselected defect", async (rating) => {
    openDrawer();
    tap("Trop acide");
    tap("Trop acide");
    fireEvent.change(screen.getByRole("slider"), { target: { value: String(rating) } });
    await save({ overall_rating: rating, aromas: [] });
  });

  it("does not infer sweetness or perfect balance from a balanced taste", async () => {
    openDrawer();
    tap("Équilibré");
    tap("5");
    tap("+0.5");
    await save({ overall_rating: 5.5, acidity_quality: "balanced", bitterness_quality: "balanced", aromas: [] });
  });

  it.each([
    ["Watery / weak", "watery"],
    ["Dry / astringent", "astringent_dry"],
  ])("logs only the selected %s cue in English", async (label, mouthfeel) => {
    openDrawer("en");
    tap("Too bitter");
    tap(label);
    expect(button("Too bitter")).toHaveAttribute("aria-pressed", "false");
    await save({ overall_rating: null, mouthfeel, aromas: [] }, "Save express shot");
  });
});
