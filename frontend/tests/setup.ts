import "@testing-library/jest-dom/vitest";
import { vi } from "vitest";

// Node 25 exposes a partial Web Storage API that can shadow jsdom's implementation.
if (typeof globalThis.localStorage?.getItem !== "function") {
  const { jsdom } = globalThis as typeof globalThis & { jsdom: { window: Window } };
  vi.stubGlobal("localStorage", jsdom.window.localStorage);
}
