import {
    BarChart3,
    Flame,
    AlertTriangle,
    TrendingUp,
    Users,
    Calendar,
    CloudSun,
    ShieldAlert,
} from "lucide-react";

import type { BrainAnalysis } from "../types/brain";

interface DashboardViewProps {
    data: BrainAnalysis;
}

export default function DashboardView({
    data,
}: DashboardViewProps) {
    return (
        <div className="max-w-7xl mx-auto">

            <div className="mb-8">
                <h1 className="text-4xl font-bold">
                    Centre de Décision
                </h1>

                <p className="text-zinc-500 mt-2">
                    Analyse temps réel NOVA Brain
                </p>
            </div>

            <div className="grid grid-cols-4 gap-5 mb-8">

                <StatCard
                    title="Clients"
                    value={String(
                        data.resume_executif.clients
                    )}
                />

                <StatCard
                    title="Fournisseurs"
                    value={String(
                        data.resume_executif.suppliers
                    )}
                />

                <StatCard
                    title="CA"
                    value={`${Math.round(
                        data.resume_executif.revenue
                    ).toLocaleString()} €`}
                />

                <StatCard
                    title="Commissions"
                    value={`${Math.round(
                        data.resume_executif.commission
                    ).toLocaleString()} €`}
                />

            </div>

            <div className="bg-white rounded-3xl p-8 shadow-sm border-l-8 border-amber-500 mb-8">

                <div className="flex items-center gap-3 mb-4">
                    <Flame className="text-amber-500" />

                    <h2 className="text-3xl font-bold">
                        Priorité n°1
                    </h2>
                </div>

                <h3 className="text-2xl font-semibold">
                    {data.priorite_1?.client}
                </h3>

                <p className="text-zinc-600 mt-2">
                    {data.priorite_1?.reason}
                </p>

                <p className="text-zinc-600 mt-2">
                    Impact estimé :
                    {" "}
                    {data.priorite_1?.impact}
                    €
                </p>

            </div>

            <div className="grid grid-cols-2 gap-6 mb-6">

                <Card
                    title="Actions de la semaine"
                    icon={<BarChart3 />}
                >
                    {data.actions_semaine?.map(
                        (action, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {action.client}
                                </div>

                                <div className="text-zinc-500">
                                    {action.title}
                                </div>

                                <div className="text-zinc-500">
                                    {action.reason}
                                </div>

                                <div className="font-semibold mt-1">
                                    Impact : {action.impact} €
                                </div>

                            </div>
                        )
                    )}
                </Card>

                <Card
                    title="Signaux Marché"
                    icon={<TrendingUp />}
                >
                    {data.market_signals?.map(
                        (signal, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {signal.title}
                                </div>

                                <div className="text-zinc-500">
                                    Impact : {signal.impact}
                                </div>

                            </div>
                        )
                    )}
                </Card>

            </div>

            <div className="grid grid-cols-2 gap-6 mb-6">

                <Card
                    title="Saisonnalité"
                    icon={<Calendar />}
                >
                    {data.seasonality_signals?.map(
                        (signal, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {signal.title}
                                </div>

                                <div className="text-zinc-500">
                                    Période : {signal.period}
                                </div>

                                <div className="text-zinc-500">
                                    Importance : {signal.importance}
                                </div>

                            </div>
                        )
                    )}
                </Card>

                <Card
                    title="Opportunités Marché"
                    icon={<TrendingUp />}
                >
                    {data.market_opportunities?.map(
                        (opportunity, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {opportunity.title}
                                </div>

                                <div className="text-zinc-500">
                                    {opportunity.reason}
                                </div>

                            </div>
                        )
                    )}
                </Card>

            </div>

            <div className="grid grid-cols-2 gap-6 mb-6">

                <Card
                    title="Intelligence Météo"
                    icon={<CloudSun />}
                >
                    {data.weather_signals?.map(
                        (signal, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {signal.title}
                                </div>

                                <div className="text-zinc-500">
                                    Impact : {signal.impact}
                                </div>

                                <div className="text-zinc-500">
                                    Importance : {signal.importance}
                                </div>

                            </div>
                        )
                    )}
                </Card>

                <Card
                    title="Veille Concurrentielle"
                    icon={<ShieldAlert />}
                >
                    {data.competitive_signals?.map(
                        (signal, index) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {signal.title}
                                </div>

                                <div className="text-zinc-500">
                                    Impact : {signal.impact}
                                </div>

                                <div className="text-zinc-500">
                                    Importance : {signal.importance}
                                </div>

                            </div>
                        )
                    )}
                </Card>

            </div>

            <div className="grid grid-cols-2 gap-6">

                <Card
                    title="Clients à risque"
                    icon={<AlertTriangle />}
                >
                    {data.clients_risque?.map(
                        (client: any, index: number) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {client.client}
                                </div>

                                <div className="text-zinc-500">
                                    {client.days_since} jours sans commande
                                </div>

                                <div className="text-zinc-500">
                                    CA : {Math.round(client.revenue)} €
                                </div>

                                <div className="text-zinc-500">
                                    Score : {client.score}
                                </div>

                            </div>
                        )
                    )}
                </Card>

                <Card
                    title="Clients à potentiel"
                    icon={<Users />}
                >
                    {data.clients_potentiel?.map(
                        (client: any, index: number) => (
                            <div
                                key={index}
                                className="border-b border-zinc-200 py-4"
                            >
                                <div className="font-semibold">
                                    {client.client}
                                </div>

                                <div className="text-zinc-500">
                                    Segment : {client.segment}
                                </div>

                                <div className="text-zinc-500">
                                    CA : {Math.round(client.revenue)} €
                                </div>

                                <div className="text-zinc-500">
                                    Score : {client.score}
                                </div>

                            </div>
                        )
                    )}
                </Card>

            </div>

        </div>
    );
}

function Card({
    title,
    icon,
    children,
}: any) {
    return (
        <div className="bg-white rounded-3xl p-6 shadow-sm">

            <div className="flex items-center gap-3 mb-5">

                {icon}

                <h2 className="text-2xl font-bold">
                    {title}
                </h2>

            </div>

            {children}

        </div>
    );
}

function StatCard({
    title,
    value,
}: {
    title: string;
    value: string;
}) {
    return (
        <div className="bg-white rounded-3xl p-6 shadow-sm">

            <p className="text-zinc-500 text-sm">
                {title}
            </p>

            <h2 className="text-3xl font-bold mt-2">
                {value}
            </h2>

        </div>
    );
}