import { describe, expect, it, vi } from "vitest";
import { render } from "@testing-library/react";
import { I18nProvider } from "@/i18n";
import { AuthPage } from "@/features/auth/AuthPage";

vi.mock("@/app/AuthProvider", () => ({
  useAuth: () => ({
    status: { initialized: true, allow_registration: false, authenticated: false },
    session: null,
    loading: false,
    applySession: vi.fn(),
    refreshAuth: vi.fn(),
    logout: vi.fn(),
  }),
}));

describe("AuthPage iOS Password Manager autofill contract", () => {
  it("exposes standard username and current-password fields inside a POST form", () => {
    const { container } = render(
      <I18nProvider>
        <AuthPage />
      </I18nProvider>
    );

    const form = container.querySelector("form");
    const emailInput = container.querySelector("#auth-email") as HTMLInputElement | null;
    const passwordInput = container.querySelector("#auth-password") as HTMLInputElement | null;

    expect(form).not.toBeNull();
    expect(form?.getAttribute("method")).toBe("post");
    expect(form?.getAttribute("autocomplete")).toBe("on");

    expect(emailInput).not.toBeNull();
    expect(emailInput?.getAttribute("name")).toBe("username");
    expect(emailInput?.getAttribute("type")).toBe("email");
    expect(emailInput?.getAttribute("autocomplete")).toBe("username");

    expect(passwordInput).not.toBeNull();
    expect(passwordInput?.getAttribute("name")).toBe("password");
    expect(passwordInput?.getAttribute("type")).toBe("password");
    expect(passwordInput?.getAttribute("autocomplete")).toBe("current-password");
  });
});
