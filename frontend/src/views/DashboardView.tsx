import {
    Rocket,
    CheckCircle2,
    Target,
    TrendingUp,
    Lightbulb,
} from "lucide-react";

import type { BrainAnalysis } from "../types/brain";

interface DashboardViewProps {
    data: BrainAnalysis;
}

export default function DashboardView({
    data,
}: DashboardViewProps) {

    const startup = data.home?.startup;

    if (startup?.mode === "startup") {

        return (

            <div className="max-w-6xl mx-auto">

                <div className="bg-white rounded-3xl p-10 shadow-sm mb-8">

                    <div className="flex items-center gap-4 mb-6">

                        <div className="bg-blue-100 p-4 rounded-2xl">

                            <Rocket size={32} />

                        </div>

                        <div>

                            <h1 className="text-5xl font-bold">
                                NOVA Brain
                            </h1>

                            <p className="text-zinc-500 mt-2">
                                Votre directeur commercial IA
                            </p>

                        </div>

                    </div>

                    <h2 className="text-3xl font-bold mb-4">
                        {startup.title}
                    </h2>

                    <p className="text-lg text-zinc-600 mb-4">
                        {startup.message}
                    </p>

                    <p className="text-lg text-zinc-700">
                        {startup.assistant_message}
                    </p>

                </div>

                <div className="bg-white rounded-3xl p-10 shadow-sm mb-8">

                    <h2 className="text-3xl font-bold mb-8">
                        Plan de mise en service
                    </h2>

                    <div className="space-y-6">

                        {startup.steps?.map(
                            (step: any) => (

                                <div
                                    key={step.step}
                                    className="flex items-center gap-4"
                                >

                                    <CheckCircle2
                                        className="text-zinc-400"
                                        size={26}
                                    />

                                    <div>

                                        <div className="font-bold text-xl">
                                            Étape {step.step}
                                        </div>

                                        <div className="text-zinc-600">
                                            {step.title}
                                        </div>

                                    </div>

                                </div>
                            )
                        )}

                    </div>

                </div>

                <div className="bg-white rounded-3xl p-10 shadow-sm">

                    <h2 className="text-3xl font-bold mb-6">
                        Ce que NOVA analysera automatiquement
                    </h2>

                    <div className="grid grid-cols-2 gap-4 text-lg">

                        <div>• PDF</div>
                        <div>• Excel</div>
                        <div>• Word</div>
                        <div>• Factures</div>
                        <div>• Commandes</div>
                        <div>• Contrats</div>
                        <div>• Tarifs</div>
                        <div>• Catalogues</div>
                        <div>• Documents fournisseurs</div>
                        <div>• Dossiers commerciaux</div>

                    </div>

                </div>

            </div>

        );
    }

    return (

        <div className="max-w-7xl mx-auto space-y-6">

            <div className="bg-white rounded-3xl p-10 shadow-sm">

                <h1 className="text-5xl font-bold mb-4">
                    Bonjour.
                </h1>

                <h2 className="text-3xl font-semibold mb-6">
                    Voici ce qui mérite votre attention aujourd'hui.
                </h2>

                <p className="text-lg text-zinc-600">
                    {data.home?.summary?.message}
                </p>

            </div>

            <div className="grid lg:grid-cols-3 gap-6">

                <InfoCard
                    title="Focus du jour"
                    icon={<Target />}
                >

                    {data.home?.focus?.length ? (

                        data.home.focus.map(
                            (
                                item: any,
                                index: number,
                            ) => (

                                <div
                                    key={index}
                                    className="border-b border-zinc-100 py-3"
                                >

                                    <div className="font-semibold">
                                        {item.title}
                                    </div>

                                    <div className="text-sm text-zinc-500">
                                        {item.reason}
                                    </div>

                                </div>

                            )
                        )

                    ) : (

                        <div className="text-zinc-500">
                            Aucun focus disponible.
                        </div>

                    )}

                </InfoCard>

                <InfoCard
                    title="Top recommandations"
                    icon={<Lightbulb />}
                >

                    {data.recommendations
                        ?.slice(0, 5)
                        .map(
                            (
                                recommendation,
                                index,
                            ) => (

                                <div
                                    key={index}
                                    className="border-b border-zinc-100 py-3"
                                >

                                    <div className="font-semibold">
                                        {recommendation.title}
                                    </div>

                                    <div className="text-sm text-zinc-500">
                                        {recommendation.reason}
                                    </div>

                                </div>

                            )
                        )}

                </InfoCard>

                <InfoCard
                    title="Signaux marché"
                    icon={<TrendingUp />}
                >

                    {data.market_signals?.map(
                        (
                            signal,
                            index,
                        ) => (

                            <div
                                key={index}
                                className="border-b border-zinc-100 py-3"
                            >

                                <div className="font-semibold">
                                    {signal.title}
                                </div>

                                <div className="text-sm text-zinc-500">
                                    Impact : {signal.impact}
                                </div>

                            </div>

                        )
                    )}

                </InfoCard>

            </div>

        </div>

    );

}

function InfoCard({
    title,
    icon,
    children,
}: any) {

    return (

        <div className="bg-white rounded-3xl p-6 shadow-sm">

            <div className="flex items-center gap-3 mb-5">

                {icon}

                <h2 className="text-xl font-bold">
                    {title}
                </h2>

            </div>

            {children}

        </div>

    );

}