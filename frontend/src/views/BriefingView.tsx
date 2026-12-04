import { useEffect, useState } from "react";

import type { Briefing } from "../types/briefing";

import { getBriefing } from "../services/briefingService";

export default function BriefingView() {
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [error, setError] = useState("");
  const [speaking, setSpeaking] = useState(false);

  const voiceAvailable =
    typeof window !== "undefined" && "speechSynthesis" in window;

  useEffect(() => {
    let active = true;

    getBriefing()
      .then((value) => {
        if (active) {
          setBriefing(value);
          setError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Briefing indisponible",
          );
        }
      });

    return () => {
      active = false;
      if (voiceAvailable) {
        window.speechSynthesis.cancel();
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function speak() {
    if (!briefing || !voiceAvailable) {
      return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(briefing.spoken);

    const voices = window.speechSynthesis.getVoices();
    const french = voices.find((v) => v.lang.startsWith("fr"));
    if (french) {
      utterance.voice = french;
    }

    utterance.lang = "fr-FR";
    utterance.rate = 0.98;
    utterance.pitch = 1;

    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);

    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  function stop() {
    if (voiceAvailable) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }

  if (error) {
    return (
      <Card title="Briefing">
        <div className="text-red-500">{error}</div>
      </Card>
    );
  }

  if (!briefing) {
    return <Card title="Briefing">Préparation du briefing...</Card>;
  }

  const s = briefing.segments;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Briefing</h1>

        <p className="text-zinc-300 mt-3">
          Votre situation en une phrase, prête à écouter.
        </p>
      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">
        <p className="text-xl leading-relaxed text-zinc-800 mb-6">
          {briefing.spoken}
        </p>

        {voiceAvailable ? (
          <div className="flex gap-3">
            <button
              onClick={speak}
              className="px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition"
            >
              {speaking ? "Relire le briefing" : "Écouter le briefing"}
            </button>

            {speaking && (
              <button
                onClick={stop}
                className="px-6 py-4 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition"
              >
                Arrêter
              </button>
            )}
          </div>
        ) : (
          <div className="text-amber-700 bg-amber-50 border border-amber-200 rounded-2xl p-4 text-sm">
            La lecture vocale n'est pas disponible dans ce navigateur. Le
            texte reste lisible ci-dessus.
          </div>
        )}
      </div>

      <div className="grid md:grid-cols-3 gap-5">
        <Stat title="Chiffre d'affaires" value={money(s.revenue)} />
        <Stat title="Commissions" value={money(s.commission)} />
        <Stat title="À percevoir" value={money(s.pending)} highlight />
      </div>

      <Card title="Priorités">
        {s.priorities.length === 0 ? (
          <div className="text-zinc-500">Aucune priorité identifiée.</div>
        ) : (
          s.priorities.map((p, i) => (
            <div key={i} className="py-3 border-b border-zinc-100">
              <div className="font-semibold">{p.title}</div>

              <div className="text-sm text-zinc-500">
                échéance {p.due} — gain estimé {money(p.potential)}
              </div>
            </div>
          ))
        )}
      </Card>

      <Card title="Sources du briefing">
        <Line label="Documents métier" on={briefing.sources.documents} />
        <Line label="Calendrier professionnel" on={briefing.sources.calendar} />
        <Line label="Mails urgents" on={briefing.sources.mail} />

        {(!briefing.sources.calendar || !briefing.sources.mail) && (
          <p className="text-sm text-zinc-500 pt-4">
            Les sources déconnectées sont simplement tues : le briefing reste
            juste, il ne les invente pas.
          </p>
        )}
      </Card>
    </div>
  );
}

function money(value: number) {
  return `${value.toLocaleString("fr-FR", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  })} €`;
}

function Line({ label, on }: { label: string; on: boolean }) {
  return (
    <div className="flex justify-between py-3 border-b border-zinc-100">
      <span className="text-zinc-600">{label}</span>
      <span className={on ? "text-green-600 font-semibold" : "text-zinc-400"}>
        {on ? "connectée" : "non connectée"}
      </span>
    </div>
  );
}

function Card({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="bg-white rounded-3xl p-8 shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{title}</h2>
      {children}
    </div>
  );
}

function Stat({
  title,
  value,
  highlight,
}: {
  title: string;
  value: string;
  highlight?: boolean;
}) {
  return (
    <div
      className={`rounded-3xl p-6 shadow-sm ${
        highlight ? "bg-green-50" : "bg-white"
      }`}
    >
      <div className="text-zinc-500 text-sm">{title}</div>

      <div
        className={`text-2xl font-black mt-2 ${
          highlight ? "text-green-700" : ""
        }`}
      >
        {value}
      </div>
    </div>
  );
}
