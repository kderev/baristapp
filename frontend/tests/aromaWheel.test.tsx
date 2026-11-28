import { useState } from "react";
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { I18nProvider } from "../src/i18n";
import { AromaWheel } from "../src/components/tasting/AromaWheel";
import type { TastingAroma } from "../src/lib/types";

function Harness() {
  const [aromas, setAromas] = useState<TastingAroma[]>([]);
  return (
    <I18nProvider>
      <AromaWheel value={aromas} onChange={setAromas} />
      <div data-testid="count">{aromas.length}</div>
    </I18nProvider>
  );
}

describe("AromaWheel", () => {
  it("allows selecting and deselecting aroma descriptors", () => {
    render(<Harness />);
    expect(screen.getByTestId("count")).toHaveTextContent("0");

    // Default family is citrus; click Bergamote / Bergamot
    const btn = screen.getByRole("button", { name: /Bergamote|Bergamot/i });
    fireEvent.click(btn);
    expect(screen.getByTestId("count")).toHaveTextContent("1");

    // Toggle off
    fireEvent.click(btn);
    expect(screen.getByTestId("count")).toHaveTextContent("0");
  });
});
