import type { Briefing } from "../types/briefing";
import { apiGet } from "./apiClient";

export async function getBriefing(): Promise<Briefing> {
  return apiGet<Briefing>("/briefing");
}
