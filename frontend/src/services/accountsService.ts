import type {
  AccountState,
  MessagesResult,
  Rules,
} from "../types/accounts";
import { apiGet, apiPost } from "./apiClient";

export async function getAccounts(): Promise<AccountState> {
  return apiGet<AccountState>("/accounts");
}

export async function getMessages(): Promise<MessagesResult> {
  return apiGet<MessagesResult>("/accounts/messages");
}

export async function getRules(): Promise<Rules> {
  return apiGet<Rules>("/accounts/rules");
}

export async function saveRules(rules: Rules): Promise<{ success: boolean }> {
  return apiPost<{ success: boolean }>("/accounts/rules", rules);
}

export interface ImportOutcome {
  success: boolean;
  message: string;
  name?: string;
  imported?: number;
}

export async function importPath(
  path: string,
  kind: string,
): Promise<ImportOutcome> {
  return apiPost<ImportOutcome>("/workspace/import", {
    path,
    kind,
  });
}
