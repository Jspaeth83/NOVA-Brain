import type { Offer } from "../types/offer";

export async function getOffers(): Promise<Offer[]> {
    return [
        {
            product: "La Ficelle",
            ean13: "3257731715001",
            price: 5.5,
            currency: "EUR",
            status: "active",
        },
        {
            product: "La Ficelle MAGNUM",
            ean13: "3257731715018",
            price: 11.4,
            currency: "EUR",
            status: "active",
        },
        {
            product: "Blanc Premier",
            ean13: "3257731637709",
            price: 5.9,
            currency: "EUR",
            status: "active",
        },
    ];
}