import type {
  AccountState,
  MessagesResult,
} from "../types/accounts";
import { apiGet } from "./apiClient";

export async function getAccounts(): Promise<AccountState> {
  return apiGet<AccountState>("/accounts");
}

export async function getMessages(): Promise<MessagesResult> {
  return apiGet<MessagesResult>("/accounts/messages");
}
