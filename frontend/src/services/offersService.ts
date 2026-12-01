import type { Offer } from "../types/offer";

export async function getOffers(): Promise<Offer[]> {

  const response = await fetch(
    "http://127.0.0.1:8000/offers"
  );

  return response.json();

}