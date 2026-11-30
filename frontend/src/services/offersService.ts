import type { Offer } from "../types/offer";

export async function getOffers(): Promise<Offer[]> {
  try {
    const response = await fetch(
      "/offers.json"
    );

    if (!response.ok) {
      return [];
    }

    return await response.json();
  } catch {
    return [];
  }
}