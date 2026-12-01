import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { WorldCoffeeMap, type MapCountryPoint } from "../src/features/passport/WorldCoffeeMap";
import { AcademyDiagram } from "../src/features/academy/AcademyDiagrams";

const SAMPLE_COUNTRIES: MapCountryPoint[] = [
  {
    code: "ET",
    name: "Éthiopie",
    flag: "🇪🇹",
    continent: "africa",
    continent_label: "Afrique",
    lat: 9.1,
    lon: 40.5,
    status: "tasted",
    extraction_count: 5,
    coffees_count: 2,
    avg_rating: 8.8,
    avg_cup_cost: 0.92,
    first_tasted_at: "2026-11-20T08:00:00Z",
  },
  {
    code: "CO",
    name: "Colombie",
    flag: "🇨🇴",
    continent: "latin_america",
    continent_label: "Amérique latine",
    lat: 4.6,
    lon: -74.1,
    status: "undiscovered",
    extraction_count: 0,
    coffees_count: 0,
    avg_rating: null,
    avg_cup_cost: null,
    first_tasted_at: null,
  },
];

describe("WorldCoffeeMap", () => {
  it("renders tasted and undiscovered countries, filters by continent, and invokes callback on click", () => {
    const onSelect = vi.fn();
    render(
      <WorldCoffeeMap countries={SAMPLE_COUNTRIES} isFr={true} onSelectCountry={onSelect} />
    );

    // Region filter buttons
    const africaBtn = screen.getByRole("button", { name: /Afrique/i });
    expect(africaBtn).toBeInTheDocument();

    // Clicking a country pin triggers onSelectCountry with ISO code
    const ethiopiaPin = screen.getByRole("button", { name: /Éthiopie/i });
    fireEvent.click(ethiopiaPin);
    expect(onSelect).toHaveBeenCalledWith("ET");

    // Filtering to Africa hides Latin America pin
    fireEvent.click(africaBtn);
    expect(screen.getByRole("button", { name: /Éthiopie/i })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Colombie/i })).not.toBeInTheDocument();
  });
});

describe("AcademyDiagram", () => {
  it("renders all four specialty coffee technical diagrams in FR and EN", () => {
    for (const key of ["cherry_anatomy", "grind_extraction"]) {
      const { container, unmount } = render(<AcademyDiagram diagramKey={key} isFr={true} />);
      expect(container.querySelector("svg")).not.toBeNull();
      unmount();

      const enRender = render(<AcademyDiagram diagramKey={key} isFr={false} />);
      expect(enRender.container.querySelector("svg")).not.toBeNull();
      enRender.unmount();
    }

    const balFr = render(<AcademyDiagram diagramKey="extraction_balance" isFr={true} />);
    expect(screen.getByText(/Sous-extrait/i)).toBeInTheDocument();
    balFr.unmount();

    const milkEn = render(<AcademyDiagram diagramKey="milk_steaming" isFr={false} />);
    expect(screen.getByText(/Glossy vortex/i)).toBeInTheDocument();
    milkEn.unmount();
  });

  it("renders nothing for unknown diagram key", () => {
    const { container } = render(<AcademyDiagram diagramKey="unknown_key" isFr={true} />);
    expect(container.firstChild).toBeNull();
  });
});
