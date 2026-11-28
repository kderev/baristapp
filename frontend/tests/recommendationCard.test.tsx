import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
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
});
