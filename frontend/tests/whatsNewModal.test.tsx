import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { I18nProvider } from "../src/i18n";
import { WhatsNewModal } from "../src/components/whatsnew/WhatsNewModal";
import { CURRENT_RELEASE_VERSION } from "../src/data/releases";

afterEach(() => {
  window.localStorage.removeItem("baristapp_locale");
});

describe("WhatsNewModal", () => {
  it("renders nothing when closed", () => {
    render(
      <I18nProvider>
        <WhatsNewModal open={false} onClose={() => undefined} />
      </I18nProvider>
    );
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("displays French version, formatted date, curated highlights, previous releases, and dismisses cleanly", () => {
    window.localStorage.setItem("baristapp_locale", "fr");
    const onClose = vi.fn();
    render(
      <I18nProvider>
        <WhatsNewModal open={true} onClose={onClose} />
      </I18nProvider>
    );

    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText(`v${CURRENT_RELEASE_VERSION}`)).toBeInTheDocument();
    expect(screen.getByText("29 novembre 2026")).toBeInTheDocument();
    expect(screen.getByText(/Un rituel du matin encore plus fluide/)).toBeInTheDocument();
    expect(screen.getByText(/Tirage express/)).toBeInTheDocument();

    // Expand previous releases accordion
    fireEvent.click(screen.getByRole("button", { name: /Versions précédentes/i }));
    expect(screen.getByText("v1.0.0")).toBeInTheDocument();

    // Dismiss via CTA button
    fireEvent.click(screen.getByRole("button", { name: /C'est parti/i }));
    expect(onClose).toHaveBeenCalledTimes(1);

    // Dismiss via Escape key
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it("renders localized English release notes when locale is en", () => {
    window.localStorage.setItem("baristapp_locale", "en");
    render(
      <I18nProvider>
        <WhatsNewModal open={true} onClose={() => undefined} />
      </I18nProvider>
    );

    expect(screen.getByText("November 29, 2026")).toBeInTheDocument();
    expect(screen.getByText(/An even smoother morning ritual/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Continue/i })).toBeInTheDocument();
  });
});
