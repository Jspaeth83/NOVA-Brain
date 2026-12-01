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
      ? prices.reduce(
          (a, b) => a + b,
          0,
        ) / prices.length
      : 0;

  if (offers.length === 0) {

    return (

      <div className="max-w-5xl mx-auto">

        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl">

          <h1 className="text-5xl font-black mb-8">
            Offres
          </h1>

          <h2 className="text-3xl font-bold mb-6">
            Aucune offre disponible.
          </h2>

          <p className="text-xl text-zinc-300">
            Les offres seront générées à partir des
            catalogues, tarifs, promotions et documents
            fournisseurs détectés par NOVA.
          </p>

        </div>

      </div>

    );

  }

  return (

    <div className="max-w-7xl mx-auto space-y-8">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black mb-4">
          Offres
        </h1>

        <p className="text-zinc-300">
          Produits et opportunités commerciales détectés.
        </p>

      </div>

      <div className="grid xl:grid-cols-4 md:grid-cols-2 gap-5">

        <StatCard
          title="Offres"
          value={offers.length}
        />

        <StatCard
          title="Prix mini"
          value={`${minPrice.toFixed(2)} €`}
        />

        <StatCard
          title="Prix moyen"
          value={`${averagePrice.toFixed(2)} €`}
        />

        <StatCard
          title="Prix maxi"
          value={`${maxPrice.toFixed(2)} €`}
        />

      </div>

      <div className="grid xl:grid-cols-2 gap-6">

        {offers.map((offer) => (

          <div
            key={`${offer.ean13}-${offer.product}`}
            className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-lg transition"
          >

            <div className="flex justify-between items-start mb-6">

              <div>

                <div className="text-sm text-zinc-500">
                  Fournisseur
                </div>

                <div className="font-semibold">
                  {offer.supplier}
                </div>

              </div>

              <span className="px-3 py-1 rounded-full bg-green-100 text-green-700 text-sm">
                {offer.status}
              </span>

            </div>

            <h2 className="text-2xl font-bold mb-4">
              {offer.product}
            </h2>

            <div className="grid grid-cols-2 gap-4">

              <InfoTile
                label="EAN13"
                value={offer.ean13}
              />

              <InfoTile
                label="Prix"
                value={`${offer.price.toFixed(2)} ${offer.currency}`}
              />

            </div>

          </div>

        ))}

      </div>

    </div>

  );

}

function StatCard({
  title,
  value,
}: {
  title: string;
  value: string | number;
}) {
  return (
    <div className="bg-white rounded-3xl p-6 shadow-sm">

      <div className="text-sm text-zinc-500">
        {title}
      </div>

      <div className="text-3xl font-black mt-2">
        {value}
      </div>

    </div>
  );
}

function InfoTile({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="bg-zinc-100 rounded-2xl p-4">

      <div className="text-xs uppercase tracking-wide text-zinc-500 mb-2">
        {label}
      </div>

      <div className="font-semibold break-all">
        {value}
      </div>

    </div>
  );
}