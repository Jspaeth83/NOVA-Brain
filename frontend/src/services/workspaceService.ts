import { apiGet, apiPost } from "./apiClient";

import type { WorkspaceStatus } from "../types/workspace";

import type {
  SectorCatalog,
  SectorSelection,
  WatchMode,
  ModeResult,
} from "../types/sectors";

export function getWorkspace() {
  return apiGet<WorkspaceStatus>("/workspace");
}

export function getSectors() {
  return apiGet<SectorCatalog>("/watch/sectors");
}

export function saveSectors(sectors: string[]) {
  return apiPost<SectorSelection>("/watch/sectors", {
    sectors,
  });
}

export function getWatchMode() {
  return apiGet<WatchMode>("/watch/mode");
}

export function saveWatchMode(showAll: boolean) {
  return apiPost<ModeResult>("/watch/mode", {
    show_all: showAll,
  });
}

export function getDocuments() {
  return apiGet<{
    root: string;
    count: number;
    documents: Array<{
      name: string;
      relative: string;
      size: number;
    }>;
  }>("/workspace/documents");
}

export function clearDocuments() {
  return apiPost<{
    success: boolean;
    removed: number;
    message: string;
  }>("/workspace/clear", {});
}
