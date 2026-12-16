import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { AuthProvider, useAuth } from "@/app/AuthProvider";
import { ThemeProvider } from "@/app/ThemeProvider";
import { OfflineSyncProvider, useOfflineSync } from "@/app/OfflineSyncProvider";
import { I18nProvider } from "@/i18n";
import { api } from "@/lib/api";
import { enqueueExtraction, listQueuedExtractions } from "@/lib/offlineDb";
import type { AuthSession, Extraction } from "@/lib/types";

const me: AuthSession = {
  user: { id: "owner", role: "admin", email: "private@example.com", created_at: "", is_active: true },
  csrf_token: "sensitive",
  onboarding_completed: true,
  display_name: "Private",
  theme: "system",
  locale: "en",
};

function Probe() {
  const { session, offlineUserId, logout, loading } = useAuth();
  const { pending, online, syncNow } = useOfflineSync();
  if (loading) return null;
  return (
    <>
      <span>{session ? "Signed in" : offlineUserId && !online ? "Local only" : "Signed out"}</span>
      <button onClick={() => void logout()}>Logout</button>
      <button onClick={() => void syncNow()}>Sync {pending.length}</button>
    </>
  );
}

function mount() {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <ThemeProvider>
        <I18nProvider>
          <AuthProvider><OfflineSyncProvider><Probe /></OfflineSyncProvider></AuthProvider>
        </I18nProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

afterEach(() => {
  vi.restoreAllMocks();
  localStorage.clear();
});

it("keeps local logging separate from authentication and replays only the verified owner's queue", async () => {
  const status = vi.spyOn(api, "getAuthStatus").mockResolvedValue({
    authenticated: true, initialized: true, allow_registration: false,
  });
  vi.spyOn(api, "getMe").mockResolvedValue(me);
  vi.spyOn(api, "logout").mockResolvedValue(undefined);
  const post = vi.spyOn(api, "createExtraction").mockResolvedValue({} as Extraction);
  const initial = mount();
  await screen.findByText("Signed in");
  expect(JSON.stringify(localStorage)).not.toMatch(/sensitive|private|admin/i);
  initial.unmount();

  const queued = await enqueueExtraction({ dose_g: 17 }, "immutable", "owner");
  await enqueueExtraction({ dose_g: 15 }, "different", "another-user");
  status.mockRejectedValueOnce(new TypeError("fetch failed"));
  mount();
  await screen.findByText("Local only");
  fireEvent.click(await screen.findByText("Sync 1"));
  expect(post).not.toHaveBeenCalled();
  fireEvent(window, new Event("online"));
  await screen.findByText("Signed in");
  await waitFor(() => expect(post).toHaveBeenCalledWith({
    client_id: "immutable", dose_g: 17, extracted_at: queued.createdAt,
  }));
  expect(post).toHaveBeenCalledTimes(1);
  expect(await listQueuedExtractions("another-user")).toHaveLength(1);
  fireEvent.click(screen.getByText("Logout"));
  await screen.findByText("Signed out");
  expect(localStorage.getItem("baristapp_offline_user")).toBeNull();
});
