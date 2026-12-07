import { request } from "./apiClient";

import type { WorkspaceStatus } from "../types/workspace";

import type {
  SectorCatalog,
  SectorSelection,
} from "../types/sectors";

export function getWorkspace() {
  return request<WorkspaceStatus>("/workspace");
}

export function getSectors() {
  return request<SectorCatalog>("/watch/sectors");
}

export function saveSectors(sectors: string[]) {
  return request<SectorSelection>("/watch/sectors", {
    method: "POST",
    body: JSON.stringify({ sectors }),
  });
}

export function getDocuments() {
  return request<{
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
  return request<{
    success: boolean;
    removed: number;
    message: string;
  }>("/workspace/clear", {
    method: "POST",
  });
}
