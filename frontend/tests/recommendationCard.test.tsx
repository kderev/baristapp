import { afterEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { I18nProvider } from "../src/i18n";
import { RecommendationCard } from "../src/components/recommendations/RecommendationCard";
import type { BaristaRecommendation } from "../src/lib/types";

const sampleRec: BaristaRecommendation = {
  engine: "deterministic_rules_v1",
  confidence: "medium",
  variable_to_change: "grind_finer",
  observed: "Ethiopia Worka — 18 g → 36 g (1:2) 21 s",
  why: "Acidité agressive détectée.",
  action: "Tester une mouture légèrement plus fine sur le Kingrinder K2 (1 à 2 clics).",
  keep_constant: ["Dose", "Poids en tasse"],
  expected_result: "Acidité plus ronde et davantage de douceur.",
  how_to_evaluate: "Goûter si l'acidité s'adoucit sans amertume sèche.",
  missing_info: [],
};

describe("RecommendationCard", () => {
  it("renders structured action, observation, and keep-constant pills", () => {
    render(
      <I18nProvider>
        <RecommendationCard recommendation={sampleRec} />
      </I18nProvider>
    );

    expect(screen.getByText(/Kingrinder K2/)).toBeInTheDocument();
    expect(screen.getByText("Dose")).toBeInTheDocument();
    expect(screen.getByText("Poids en tasse")).toBeInTheDocument();
  });

  afterEach(() => localStorage.removeItem("baristapp_locale"));

  it.each([
    ["fr", "Voir le détail", "Masquer le détail"],
    ["en", "Show details", "Hide details"],
  ])("keeps the target and history visible while toggling details in %s", (locale, show, hide) => {
    localStorage.setItem("baristapp_locale", locale);
    const rec = { ...sampleRec, next_target: "36 → 40–42 g", context_note: "6 → 6.5/10" };
    render(<I18nProvider><RecommendationCard recommendation={rec} compact /></I18nProvider>);
    expect(screen.getByText(rec.next_target)).toBeVisible();
    expect(screen.getByText(rec.context_note)).toBeVisible();
    const toggle = screen.getByRole("button", { name: show, expanded: false });
    expect(screen.queryByText(rec.expected_result)).not.toBeInTheDocument();
    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: hide, expanded: true })).toBe(toggle);
    expect(document.getElementById(toggle.getAttribute("aria-controls")!)).toContainElement(
      screen.getByText(rec.expected_result)
    );
    expect(screen.getByText(rec.how_to_evaluate)).toBeVisible();
    fireEvent.click(toggle);
    expect(screen.queryByText(rec.how_to_evaluate)).not.toBeInTheDocument();
  });
});
