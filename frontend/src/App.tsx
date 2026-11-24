import { useEffect, useState } from "react";

import type { BrainAnalysis } from "./types/brain";
import type { Offer } from "./types/offer";
import type { NavigationView } from "./types/navigation";

import { getBrainAnalysis } from "./services/novaApi";
import { getOffers } from "./services/offersService";

import DashboardView from "./views/DashboardView";
import OffersView from "./views/OffersView";
import ImportView from "./views/ImportView";
import SuppliersView from "./views/SuppliersView";

function App() {
    const [view, setView] =
        useState<NavigationView>(
            "dashboard"
        );

    const [data, setData] =
        useState<BrainAnalysis | null>(
            null
        );

    const [offers, setOffers] =
        useState<Offer[]>([]);

    const [loading, setLoading] =
        useState(true);

    useEffect(() => {
        async function load() {
            try {
                const loadedOffers =
                    await getOffers();

                setOffers(
                    loadedOffers
                );

                try {
                    const result =
                        await getBrainAnalysis();

                    setData(
                        result
                    );
                } catch {
                    console.log(
                        "Backend indisponible"
                    );
                }
            } finally {
                setLoading(false);
            }
        }

        load();
    }, []);

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-zinc-100">
                <div className="text-2xl font-semibold">
                    Chargement NOVA Brain...
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-zinc-100 flex">

            <aside className="w-72 bg-zinc-950 text-white p-6">

                <h1 className="text-3xl font-bold">
                    NOVA Brain
                </h1>

                <p className="text-zinc-400 text-sm mt-2 mb-10">
                    Chef des ventes IA
                </p>

                <nav className="space-y-3">

                    <SidebarItem
                        icon="🏠"
                        label="Centre de Décision"
                        active={
                            view ===
                            "dashboard"
                        }
                        onClick={() =>
                            setView(
                                "dashboard"
                            )
                        }
                    />

                    <SidebarItem
                        icon="🚚"
                        label="Offres"
                        active={
                            view ===
                            "offers"
                        }
                        onClick={() =>
                            setView(
                                "offers"
                            )
                        }
                    />

                    <SidebarItem
                        icon="📁"
                        label="Import"
                        active={
                            view ===
                            "imports"
                        }
                        onClick={() =>
                            setView(
                                "imports"
                            )
                        }
                    />

                    <SidebarItem
                        icon="🏭"
                        label="Fournisseurs"
                        active={
                            view ===
                            "suppliers"
                        }
                        onClick={() =>
                            setView(
                                "suppliers"
                            )
                        }
                    />

                </nav>

            </aside>

            <main className="flex-1 p-8 overflow-y-auto">

                {view ===
                    "dashboard" &&
                    data && (
                        <DashboardView
                            data={data}
                        />
                    )}

                {view ===
                    "dashboard" &&
                    !data && (
                        <div className="max-w-7xl mx-auto">

                            <div className="bg-white rounded-3xl p-8 shadow-sm">

                                <h1 className="text-4xl font-bold mb-4">
                                    NOVA Brain
                                </h1>

                                <div className="text-red-500">
                                    Impossible de joindre NOVA Brain
                                </div>

                            </div>

                        </div>
                    )}

                {view === "offers" && (
                    <OffersView
                        offers={offers}
                    />
                )}

                {view === "imports" && (
                    <ImportView />
                )}

                {view === "suppliers" && (
                    <SuppliersView />
                )}

            </main>

        </div>
    );
}

function SidebarItem({
    icon,
    label,
    active,
    onClick,
}: {
    icon: string;
    label: string;
    active?: boolean;
    onClick?: () => void;
}) {
    return (
        <button
            onClick={onClick}
            className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition ${
                active
                    ? "bg-zinc-800"
                    : "hover:bg-zinc-900"
            }`}
        >
            <span>{icon}</span>
            <span>{label}</span>
        </button>
    );
}

export default App;