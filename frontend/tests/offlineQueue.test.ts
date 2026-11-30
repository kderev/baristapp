import { beforeEach, describe, expect, it } from "vitest";
import {
  clearUserOfflineData,
  enqueueExtraction,
  listQueuedExtractions,
  removeQueuedExtraction,
  updateQueuedExtractionError,
} from "../src/lib/offlineDb";

describe("offline extraction queue", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("queues extractions, deduplicates identical clientId, tracks errors, and dequeues cleanly", async () => {
    const first = await enqueueExtraction({ dose_g: 18, yield_g: 36 }, "shot-uuid-1", "user-a");
    const dup = await enqueueExtraction({ dose_g: 18, yield_g: 36 }, "shot-uuid-1", "user-a");
    expect(first.clientId).toBe("shot-uuid-1");
    expect(dup.clientId).toBe("shot-uuid-1");

    const all = await listQueuedExtractions("user-a");
    expect(all).toHaveLength(1);

    await updateQueuedExtractionError("shot-uuid-1", "Network timeout");
    const afterErr = await listQueuedExtractions("user-a");
    expect(afterErr[0].lastError).toBe("Network timeout");

    await removeQueuedExtraction("shot-uuid-1");
    expect(await listQueuedExtractions("user-a")).toHaveLength(0);
  });

  it("isolates queued extractions per userId and clears only target user data", async () => {
    await enqueueExtraction({ dose_g: 18 }, "shot-a", "user-a");
    await enqueueExtraction({ dose_g: 20 }, "shot-b", "user-b");

    expect(await listQueuedExtractions("user-a")).toHaveLength(1);
    expect(await listQueuedExtractions("user-b")).toHaveLength(1);
    expect(await listQueuedExtractions(null)).toHaveLength(0);

    await clearUserOfflineData("user-a");
    expect(await listQueuedExtractions("user-a")).toHaveLength(0);
    expect(await listQueuedExtractions("user-b")).toHaveLength(1);
  });
});
