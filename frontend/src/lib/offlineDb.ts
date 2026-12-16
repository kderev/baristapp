/**
 * Lightweight IndexedDB offline queue & non-sensitive local cache for BaristApp PWA.
 *
 * Security rule: NEVER stores passwords, session cookies, CSRF tokens, or AI API keys.
 */

export interface QueuedExtraction {
  clientId: string;
  userId?: string | null;
  createdAt: string;
  payload: Record<string, unknown>;
  lastError?: string | null;
}

const DB_NAME = "baristapp-offline-v1";
const DB_VERSION = 1;
const STORE_QUEUE = "pending_extractions";
const STORE_CACHE = "read_cache";
const FALLBACK_KEY = "baristapp_offline_queue_v1";

let cachedDbPromise: Promise<IDBDatabase> | null = null;

function hasIndexedDB(): boolean {
  return typeof indexedDB !== "undefined";
}

function openDb(): Promise<IDBDatabase> {
  if (cachedDbPromise) return cachedDbPromise;
  cachedDbPromise = new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_QUEUE)) {
        db.createObjectStore(STORE_QUEUE, { keyPath: "clientId" });
      }
      if (!db.objectStoreNames.contains(STORE_CACHE)) {
        db.createObjectStore(STORE_CACHE, { keyPath: "key" });
      }
    };
    req.onsuccess = () => {
      const db = req.result;
      db.onclose = () => {
        cachedDbPromise = null;
      };
      resolve(db);
    };
    req.onerror = () => {
      cachedDbPromise = null;
      reject(req.error);
    };
  });
  return cachedDbPromise;
}

function readFallbackQueue(): QueuedExtraction[] {
  try {
    const raw = localStorage.getItem(FALLBACK_KEY);
    return raw ? (JSON.parse(raw) as QueuedExtraction[]) : [];
  } catch {
    return [];
  }
}

function writeFallbackQueue(items: QueuedExtraction[]): void {
  // Propagate storage failures so the form can keep the unsaved draft visible.
  localStorage.setItem(FALLBACK_KEY, JSON.stringify(items));
}

async function listAllQueuedRaw(): Promise<QueuedExtraction[]> {
  if (!hasIndexedDB()) return readFallbackQueue();
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, "readonly");
    const req = tx.objectStore(STORE_QUEUE).getAll();
    req.onsuccess = () => resolve((req.result as QueuedExtraction[]) || []);
    req.onerror = () => reject(req.error);
  });
}

export async function listQueuedExtractions(userId?: string | null): Promise<QueuedExtraction[]> {
  const all = await listAllQueuedRaw();
  if (userId === undefined) return all;
  if (userId === null) return [];
  return all.filter((item) => item.userId === userId);
}

export async function enqueueExtraction(
  payload: Record<string, unknown>,
  clientId?: string,
  userId?: string | null
): Promise<QueuedExtraction> {
  const id =
    clientId ||
    (typeof crypto !== "undefined" && "randomUUID" in crypto
      ? crypto.randomUUID()
      : `offline-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`);

  const existing = await listAllQueuedRaw();
  const duplicate = existing.find((item) => item.clientId === id);
  if (duplicate) return duplicate;

  const entry: QueuedExtraction = {
    clientId: id,
    userId: userId ?? null,
    createdAt: new Date().toISOString(),
    payload,
    lastError: null,
  };

  if (!hasIndexedDB()) {
    writeFallbackQueue([...existing, entry]);
    return entry;
  }

  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, "readwrite");
    tx.objectStore(STORE_QUEUE).put(entry);
    tx.oncomplete = () => resolve(entry);
    tx.onerror = () => reject(tx.error);
  });
}

export async function removeQueuedExtraction(clientId: string): Promise<void> {
  if (!hasIndexedDB()) {
    writeFallbackQueue(readFallbackQueue().filter((x) => x.clientId !== clientId));
    return;
  }
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, "readwrite");
    tx.objectStore(STORE_QUEUE).delete(clientId);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function updateQueuedExtractionError(clientId: string, errorMsg: string): Promise<void> {
  const items = await listAllQueuedRaw();
  const target = items.find((i) => i.clientId === clientId);
  if (!target) return;
  const updated: QueuedExtraction = { ...target, lastError: errorMsg };

  if (!hasIndexedDB()) {
    writeFallbackQueue(items.map((i) => (i.clientId === clientId ? updated : i)));
    return;
  }
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, "readwrite");
    tx.objectStore(STORE_QUEUE).put(updated);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function clearUserOfflineData(userId?: string | null): Promise<void> {
  if (!hasIndexedDB()) {
    if (!userId) {
      writeFallbackQueue([]);
    } else {
      writeFallbackQueue(readFallbackQueue().filter((x) => x.userId !== userId && x.userId != null));
    }
    return;
  }
  const all = await listAllQueuedRaw();
  const toDelete = all.filter((x) => !userId || x.userId === userId || x.userId == null);
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction([STORE_QUEUE, STORE_CACHE], "readwrite");
    const qStore = tx.objectStore(STORE_QUEUE);
    for (const item of toDelete) {
      qStore.delete(item.clientId);
    }
    tx.objectStore(STORE_CACHE).clear();
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function saveReadCache(key: "coffees" | "recipes", data: unknown): Promise<void> {
  if (!hasIndexedDB()) return;
  try {
    const db = await openDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE_CACHE, "readwrite");
      tx.objectStore(STORE_CACHE).put({ key, updatedAt: new Date().toISOString(), data });
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    // non-fatal cache error
  }
}

export async function loadReadCache<T>(key: "coffees" | "recipes"): Promise<T | null> {
  if (!hasIndexedDB()) return null;
  try {
    const db = await openDb();
    return await new Promise<T | null>((resolve, reject) => {
      const tx = db.transaction(STORE_CACHE, "readonly");
      const req = tx.objectStore(STORE_CACHE).get(key);
      req.onsuccess = () => resolve((req.result?.data as T) ?? null);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return null;
  }
}
