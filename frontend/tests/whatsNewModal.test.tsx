import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { I18nProvider } from "../src/i18n";
import { WhatsNewModal } from "../src/components/whatsnew/WhatsNewModal";
import { CURRENT_RELEASE_VERSION, RELEASES } from "../src/data/releases";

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
    const latest = RELEASES[0];
    const date = new Date(latest.date + "T12:00:00");
    expect(screen.getByText(date.toLocaleDateString("fr-FR", { dateStyle: "long" }))).toBeInTheDocument();
    expect(screen.getByText(latest.headline.fr)).toBeInTheDocument();
    expect(screen.getByText(latest.highlights[0].title.fr)).toBeInTheDocument();

    // Expand previous releases accordion
    fireEvent.click(screen.getByRole("button", { name: /Versions précédentes/i }));
    expect(screen.getByText("v1.2.1")).toBeInTheDocument();
    expect(screen.getByText("v1.2.0")).toBeInTheDocument();
    expect(screen.getByText("v1.1.1")).toBeInTheDocument();
    expect(screen.getByText("v1.1.0")).toBeInTheDocument();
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

    expect(screen.getByText(new Date(RELEASES[0].date + "T12:00:00").toLocaleDateString("en-US", { dateStyle: "long" }))).toBeInTheDocument();
    expect(screen.getByText(RELEASES[0].highlights[0].title.en)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Continue/i })).toBeInTheDocument();
  });
});
