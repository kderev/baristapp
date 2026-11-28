import { beforeEach, describe, expect, it } from "vitest";
import {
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
    const first = await enqueueExtraction({ dose_g: 18, yield_g: 36 }, "shot-uuid-1");
    const dup = await enqueueExtraction({ dose_g: 18, yield_g: 36 }, "shot-uuid-1");
    expect(first.clientId).toBe("shot-uuid-1");
    expect(dup.clientId).toBe("shot-uuid-1");

    const all = await listQueuedExtractions();
    expect(all).toHaveLength(1);

    await updateQueuedExtractionError("shot-uuid-1", "Network timeout");
    const afterErr = await listQueuedExtractions();
    expect(afterErr[0].lastError).toBe("Network timeout");

    await removeQueuedExtraction("shot-uuid-1");
    expect(await listQueuedExtractions()).toHaveLength(0);
  });
});
