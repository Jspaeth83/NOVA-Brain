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

    return (

        <div className="max-w-7xl mx-auto">

            <div className="mb-8">

                <h1 className="text-4xl font-bold">
                    Fournisseurs
                </h1>

                <p className="text-zinc-500 mt-2">
                    Fournisseurs analysés par NOVA Brain
                </p>

            </div>

            <div className="bg-white rounded-3xl shadow-sm overflow-hidden">

                <table className="w-full">

                    <thead>

                        <tr className="bg-zinc-900 text-white">

                            <th className="p-4 text-left">
                                Fournisseur
                            </th>

                            <th className="p-4 text-left">
                                Documents
                            </th>

                            <th className="p-4 text-left">
                                Produits
                            </th>

                            <th className="p-4 text-left">
                                Offres
                            </th>

                            <th className="p-4 text-left">
                                Contacts
                            </th>

                        </tr>

                    </thead>

                    <tbody>

                        {suppliers.map(
                            (
                                supplier
                            ) => (

                                <tr
                                    key={supplier.name}
                                    className="border-b border-zinc-200 hover:bg-zinc-50"
                                >

                                    <td className="p-4 font-medium">
                                        {supplier.name}
                                    </td>

                                    <td className="p-4">
                                        {supplier.documents}
                                    </td>

                                    <td className="p-4">
                                        {supplier.products}
                                    </td>

                                    <td className="p-4">
                                        {supplier.offers}
                                    </td>

                                    <td className="p-4">
                                        {supplier.contacts}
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