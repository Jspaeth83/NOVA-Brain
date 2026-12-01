import { useEffect, useState } from "react";

import type { Supplier } from "../types/supplier";
import { getSuppliers } from "../services/suppliersService";

export default function SuppliersView() {

  const [suppliers, setSuppliers] =
    useState<Supplier[]>([]);

  useEffect(() => {

    getSuppliers()
      .then(setSuppliers);

  }, []);

  if (suppliers.length === 0) {

    return (

      <div className="max-w-5xl mx-auto space-y-8">

        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl">

          <h1 className="text-5xl font-black mb-8">
            Fournisseurs
          </h1>

          <h2 className="text-3xl font-bold mb-6">
            Aucun fournisseur identifié.
          </h2>

          <p className="text-xl text-zinc-300">
            Commencez par importer un premier dossier métier.
            NOVA détectera automatiquement les fournisseurs
            et construira sa base de connaissances.
          </p>

        </div>

      </div>

    );

  }

  return (

    <div className="max-w-7xl mx-auto space-y-8">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black mb-4">
          Fournisseurs
        </h1>

        <p className="text-zinc-300">
          Fournisseurs identifiés dans la mémoire NOVA.
        </p>

      </div>

      <div className="grid xl:grid-cols-3 lg:grid-cols-2 gap-6">

        {suppliers.map(
          (supplier) => (

            <SupplierCard
              key={supplier.name}
              supplier={supplier}
            />

          )
        )}

      </div>

    </div>

  );

}

function SupplierCard({
  supplier,
}: {
  supplier: Supplier;
}) {

  return (

    <div className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-xl transition-all duration-300">

      <div className="mb-6">

        <h2 className="text-2xl font-bold">
          {supplier.name}
        </h2>

      </div>

      <div className="grid grid-cols-2 gap-4">

        <MetricTile
          title="Documents"
          value={supplier.documents}
        />

        <MetricTile
          title="Produits"
          value={supplier.products}
        />

        <MetricTile
          title="Offres"
          value={supplier.offers}
        />

        <MetricTile
          title="Contacts"
          value={supplier.contacts}
        />

      </div>

    </div>

  );

}

function MetricTile({
  title,
  value,
}: {
  title: string;
  value: number;
}) {

  return (

    <div className="bg-zinc-100 rounded-2xl p-4">

      <div className="text-xs uppercase tracking-wide text-zinc-500 mb-2">
        {title}
      </div>

      <div className="text-2xl font-black">
        {value}
      </div>

    </div>

  );

}