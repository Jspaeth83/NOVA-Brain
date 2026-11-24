import type { Offer } from "../types/offer";

export async function getOffers(): Promise<Offer[]> {

    const response =
        await fetch(
            "/offers.json"
        );

    return response.json();
}