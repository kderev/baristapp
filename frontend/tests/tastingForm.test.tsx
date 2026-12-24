import { useState } from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { EMPTY_TASTING, TastingForm } from "@/components/tasting/TastingForm";
import { I18nProvider } from "@/i18n";

it("keeps a standalone rating independent of optional taste cues", () => {
  const changed = vi.fn();
  function Form() {
    const [value, setValue] = useState(EMPTY_TASTING);
    return <TastingForm value={value} onChange={(next) => {
      changed(next);
      setValue(next);
    }} />;
  }
  localStorage.setItem("baristapp_locale", "fr");
  render(<I18nProvider><Form /></I18nProvider>);
  localStorage.removeItem("baristapp_locale");
  const details = screen.getByText("Goût, arômes et commentaire");
  expect(details.closest("details")).not.toHaveAttribute("open");
  fireEvent.click(screen.getByRole("button", { name: "8" }));
  const rated = { ...EMPTY_TASTING, overall_rating: 8 };
  expect(changed).toHaveBeenLastCalledWith(rated);
  fireEvent.click(details);
  fireEvent.click(screen.getByText("Trop acide"));
  expect(changed).toHaveBeenLastCalledWith({ ...rated, acidity_quality: "unpleasant_sharp" });
  fireEvent.click(screen.getByText("Trop acide"));
  expect(changed).toHaveBeenLastCalledWith(rated);
});
