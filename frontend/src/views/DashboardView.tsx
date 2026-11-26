import {
    Rocket,
    CheckCircle2,
} from "lucide-react";

import type { BrainAnalysis } from "../types/brain";

interface DashboardViewProps {
    data: BrainAnalysis;
}

export default function DashboardView({
    data,
}: DashboardViewProps) {

    const startup =
        data.home?.startup;

    if (
        startup?.mode === "startup"
    ) {

        return (

            <div className="max-w-6xl mx-auto">

                <div className="bg-white rounded-3xl p-10 shadow-sm mb-8">

                    <div className="flex items-center gap-4 mb-6">

                        <div className="bg-blue-100 p-4 rounded-2xl">

                            <Rocket
                                size={32}
                            />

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

                        {
                            startup.title
                        }

                    </h2>

                    <p className="text-lg text-zinc-600 mb-4">

                        {
                            startup.message
                        }

                    </p>

                    <p className="text-lg text-zinc-700">

                        {
                            startup.assistant_message
                        }

                    </p>

                </div>

                <div className="bg-white rounded-3xl p-10 shadow-sm mb-8">

                    <h2 className="text-3xl font-bold mb-8">

                        Plan de mise en service

                    </h2>

                    <div className="space-y-6">

                        {startup.steps?.map(
                            (
                                step: any
                            ) => (

                                <div
                                    key={
                                        step.step
                                    }
                                    className="flex items-center gap-4"
                                >

                                    <CheckCircle2
                                        className="text-zinc-400"
                                        size={
                                            26
                                        }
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

        <div className="max-w-6xl mx-auto">

            <div className="bg-white rounded-3xl p-10 shadow-sm">

                <h1 className="text-5xl font-bold mb-4">

                    Bonjour.

                </h1>

                <h2 className="text-3xl font-semibold mb-6">

                    Voici ce qui mérite votre attention aujourd'hui.
                </h2>

                <p className="text-lg text-zinc-600">

                    {
                        data.home?.summary?.message
                    }
                </p>

            </div>

        </div>

    );

}