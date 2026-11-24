import type { Offer } from "../types/offer";

interface OffersViewProps {
    offers: Offer[];
}

export default function OffersView({
    offers,
}: OffersViewProps) {

    const prices = offers.map(
        (offer) => offer.price
    );

    const minPrice =
        prices.length > 0
            ? Math.min(...prices)
            : 0;

    const maxPrice =
        prices.length > 0
            ? Math.max(...prices)
            : 0;

    const averagePrice =
        prices.length > 0
            ? (
                  prices.reduce(
                      (a, b) => a + b,
                      0
                  ) / prices.length
              )
            : 0;

    return (
        <div className="max-w-7xl mx-auto">

            <div className="mb-8">

                <h1 className="text-4xl font-bold">
                    Offres Commerciales
                </h1>

                <p className="text-zinc-500 mt-2">
                    Offres détectées automatiquement depuis les catalogues fournisseurs
                </p>

            </div>

            <div className="grid grid-cols-4 gap-4 mb-6">

                <div className="bg-white rounded-3xl p-6 shadow-sm">
                    <div className="text-zinc-500 text-sm">
                        Offres
                    </div>

                    <div className="text-3xl font-bold mt-2">
                        {offers.length}
                    </div>
                </div>

                <div className="bg-white rounded-3xl p-6 shadow-sm">
                    <div className="text-zinc-500 text-sm">
                        Prix mini
                    </div>

                    <div className="text-3xl font-bold mt-2">
                        {minPrice.toFixed(2)} €
                    </div>
                </div>

                <div className="bg-white rounded-3xl p-6 shadow-sm">
                    <div className="text-zinc-500 text-sm">
                        Prix moyen
                    </div>

                    <div className="text-3xl font-bold mt-2">
                        {averagePrice.toFixed(2)} €
                    </div>
                </div>

                <div className="bg-white rounded-3xl p-6 shadow-sm">
                    <div className="text-zinc-500 text-sm">
                        Prix maxi
                    </div>

                    <div className="text-3xl font-bold mt-2">
                        {maxPrice.toFixed(2)} €
                    </div>
                </div>

            </div>

            <div className="bg-white rounded-3xl shadow-sm overflow-hidden">

                <table className="w-full">

                    <thead>

                        <tr className="bg-zinc-900 text-white">

                            <th className="p-4 text-left">
                                Fournisseur
                            </th>

                            <th className="p-4 text-left">
                                Produit
                            </th>

                            <th className="p-4 text-left">
                                EAN13
                            </th>

                            <th className="p-4 text-left">
                                Prix
                            </th>

                            <th className="p-4 text-left">
                                Statut
                            </th>

                        </tr>

                    </thead>

                    <tbody>

                        {offers.map(
                            (offer) => (
                                <tr
                                    key={offer.ean13}
                                    className="border-b border-zinc-200 hover:bg-zinc-50"
                                >

                                    <td className="p-4">
                                        {offer.supplier}
                                    </td>

                                    <td className="p-4 font-medium">
                                        {offer.product}
                                    </td>

                                    <td className="p-4 font-mono text-sm">
                                        {offer.ean13}
                                    </td>

                                    <td className="p-4 font-semibold">
                                        {offer.price.toFixed(2)} €
                                    </td>

                                    <td className="p-4">
                                        <span className="px-3 py-1 rounded-full bg-green-100 text-green-700 text-sm">
                                            {offer.status}
                                        </span>
                                    </td>

                                </tr>
                            )
                        )}

                    </tbody>

                </table>

            </div>

        </div>
    );
}