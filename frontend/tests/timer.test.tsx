import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { I18nProvider } from "../src/i18n";
import { ExtractionTimer } from "../src/components/timer/ExtractionTimer";

describe("ExtractionTimer", () => {
  it("tracks elapsed duration via timestamps and applies seconds to form on stop", () => {
    let now = 10_000;
    const nowSpy = vi.spyOn(Date, "now").mockImplementation(() => now);
    const onApply = vi.fn();
    const onConvention = vi.fn();

    render(
      <I18nProvider>
        <ExtractionTimer
          convention="pump_start"
          onConventionChange={onConvention}
          onApplyDuration={onApply}
        />
      </I18nProvider>
    );

    expect(screen.getByTestId("timer-display")).toHaveTextContent("00.0");

    // Start stopwatch
    fireEvent.click(screen.getByRole("button", { name: /Démarrer|Start/i }));

    // Simulate 28.3 seconds passing while app was backgrounded
    now += 28_300;
    fireEvent(document, new Event("visibilitychange"));

    // Stop stopwatch and check callback receives 28.3 seconds
    fireEvent.click(screen.getByRole("button", { name: /Arrêter|Stop/i }));
    expect(onApply).toHaveBeenCalledWith(28.3);
    expect(screen.getByTestId("timer-display")).toHaveTextContent("28.3");

    nowSpy.mockRestore();
  });

  it("shows the user's own landmark, then the time past it", () => {
    let now = 10_000;
    const nowSpy = vi.spyOn(Date, "now").mockImplementation(() => now);
    render(
      <I18nProvider>
        <ExtractionTimer
          convention="pump_start"
          onConventionChange={vi.fn()}
          target={{ seconds: 28, kind: "reference" }}
        />
      </I18nProvider>
    );
    expect(screen.getByTestId("timer-target")).toHaveTextContent("28 s");
    fireEvent.click(screen.getByRole("button", { name: /Démarrer|Start/i }));
    now += 30_500;
    fireEvent(document, new Event("visibilitychange"));
    expect(screen.getByTestId("timer-target")).toHaveTextContent(/^\+2[.,]5 s$/);
    nowSpy.mockRestore();
  });

  it("shows no landmark without a comparable shot", () => {
    render(
      <I18nProvider>
        <ExtractionTimer convention="pump_start" onConventionChange={vi.fn()} />
      </I18nProvider>
    );
    expect(screen.queryByTestId("timer-target")).toBeNull();
  });
});
