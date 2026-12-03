import type { ActionPlan } from "../types/actions";
import { apiGet } from "./apiClient";

export async function getActionPlan(): Promise<ActionPlan> {
  return apiGet<ActionPlan>("/actions");
}
