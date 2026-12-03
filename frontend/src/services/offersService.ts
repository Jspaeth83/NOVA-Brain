import type { Offer } from "../types/offer";
import { apiGet } from "./apiClient";

export async function getOffers(): Promise<Offer[]> {
  return apiGet<Offer[]>("/offers");
}