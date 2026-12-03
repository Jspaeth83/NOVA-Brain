import { useEffect, useState } from "react";

import type { Offer } from "../types/offer";

import { getOffers } from "../services/offersService";

export default function OffersView() {

  const [offers, setOffers] =
    useState<Offer[]>([]);

  const [error, setError] = useState("");

  useEffect(() => {

    let active = true;

    getOffers()
      .then((value) => {

        if (active) {
          setOffers(value);
        }

      })
      .catch((cause) => {

        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Offres indisponibles.",
          );
        }

      });

    return () => {
      active = false;
    };

  }, []);

  if (error) {

    return (

      <div className="max-w-5xl mx-auto bg-white rounded-3xl p-10 shadow-sm">

        <h1 className="text-4xl font-black mb-4">Offres</h1>

        <div className="text-red-500">{error}</div>

      </div>

    );

  }

  if (offers.length === 0) {

    return (

      <div className="max-w-5xl mx-auto space-y-8">

        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl">

          <h1 className="text-5xl font-black mb-8">Offres</h1>

          <h2 className="text-3xl font-bold mb-6">
            Aucune offre detectee.
          </h2>

          <p className="text-xl text-zinc-300">
            Les offres seront construites a partir des catalogues,
            tarifs et documents fournisseurs importes. Aucun prix
            n'est invente : sans document, la liste reste vide.
          </p>

        </div>

      </div>

    );

  }

  return (

    <div className="max-w-7xl mx-auto space-y-8">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black mb-4">Offres</h1>

        <p className="text-zinc-300">
          {offers.length} offre(s) construite(s) a partir des produits
          importes.
        </p>

      </div>

      <div className="grid xl:grid-cols-2 gap-6">

        {offers.map((offer, index) => (

          <div
            key={`${offer.ean13}-${index}`}
            className="bg-white rounded-3xl p-6 shadow-sm"
          >

            <div className="text-sm text-zinc-500">
              {offer.supplier}
            </div>

            <h2 className="text-2xl font-bold mt-1 mb-4">
              {offer.product}
            </h2>

            <div className="flex justify-between text-sm">

              <span className="text-zinc-500">
                {offer.ean13 || "EAN inconnu"}
              </span>

              <span className="font-semibold">
                {offer.price.toFixed(2)} {offer.currency}
              </span>

            </div>

          </div>

        ))}

      </div>

    </div>

  );

}
