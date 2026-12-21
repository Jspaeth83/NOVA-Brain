export type LoadingState = { count: number; message: string };

type Listener = () => void;
const listeners = new Set<Listener>();
const operations = new Map<number, string>();
let sequence = 0;
let snapshot: LoadingState = { count: 0, message: "" };

function publish() {
  const messages = [...operations.values()];
  snapshot = { count: operations.size, message: messages[messages.length - 1] ?? "" };
  listeners.forEach((listener) => listener());
}

export function beginLoading(message = "Chargement des données"): () => void {
  const id = ++sequence;
  operations.set(id, message);
  publish();
  let finished = false;
  return () => {
    if (finished) return;
    finished = true;
    operations.delete(id);
    publish();
  };
}

export async function trackLoading<T>(promise: Promise<T>, message?: string): Promise<T> {
  const finish = beginLoading(message);
  try { return await promise; } finally { finish(); }
}

export function subscribeLoading(listener: Listener) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export function getLoadingSnapshot(): LoadingState { return snapshot; }
