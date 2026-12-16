import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { I18nProvider } from "@/i18n";
import { ConfirmModal, Field, Input, Select } from "@/components/ui/Primitives";

it("associates labels with nested controls and restores focus after cancellation", () => {
  localStorage.setItem("baristapp_locale", "fr");
  const confirm = vi.fn();
  const close = vi.fn();
  const view = (open: boolean) => (
    <I18nProvider>
      <Field label="Name"><div><Input /></div></Field>
      <Field label="Type"><Select id="choice" /></Field>
      <ConfirmModal request={open ? { message: "Lot", confirm } : null} onClose={close} />
    </I18nProvider>
  );
  const { rerender } = render(view(false));
  const input = screen.getByLabelText("Name");
  expect(screen.getByLabelText("Type")).toHaveAttribute("id", "choice");
  input.focus();
  rerender(view(true));
  expect(screen.getByRole("button", { name: "Fermer" })).toHaveFocus();
  fireEvent.keyDown(document, { key: "Tab", shiftKey: true });
  expect(screen.getByRole("button", { name: "Supprimer" })).toHaveFocus();
  fireEvent.keyDown(document, { key: "Escape" });
  expect(close).toHaveBeenCalledOnce();
  expect(confirm).not.toHaveBeenCalled();
  rerender(view(false));
  expect(input).toHaveFocus();
  localStorage.removeItem("baristapp_locale");
});
