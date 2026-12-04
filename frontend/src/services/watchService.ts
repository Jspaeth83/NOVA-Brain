import type { WatchResult } from "../types/watch";
import { apiGet } from "./apiClient";

export async function getWatch(): Promise<WatchResult> {
  return apiGet<WatchResult>("/watch");
}
