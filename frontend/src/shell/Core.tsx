import { useEffect, useState } from "react";

import type { NavigationView } from "../types/navigation";

/*
 * Le noyau — l'identite de NOVA.
 *
 * UN VRAI LOGO, CONSTRUIT, PAS UNE DECORATION.
 *
 * La version precedente empilait trois anneaux et un mot pose
 * dessous, sans articulation entre eux : un rond, du texte, et
 * des barres. Il en manquait l'essentiel — une FORME qui se
 * retienne.
 *
 * CE QUI LE REMPLACE :
 *
 *   - un disque central, la ou se lit le nom ;
 *   - un anneau orbitaire incline, qui coupe le disque et donne
 *     la lecture d'un noyau en rotation ;
 *   - quatre points cardinaux sur cet anneau, comme les reperes
 *     d'un instrument ;
 *   - une couronne de graduations, dont la densite dit l'etat
 *     reel — le nombre de documents lus ;
 *   - deux arcs fins, qui reprennent la courbure de la couronne
 *     et ferment la composition.
 *
 * Le tout reste dans la charte : cyan sur fond nocturne, aucun
 * mouvement qui ne signale une information.
 *
 * POSITIONNEMENT : le decalage horizontal est isole dans une
 * variable de la feuille de style (--nova-core-shift), fixee a
 * 1 cm. Une seule valeur a changer pour le deplacer.
 */

const GRADUATIONS = 72;

/* Les quatre reperes cardinaux, poses sur l'anneau. */
const CARDINALS = [0, 90, 180, 270];

function Core({
  view,
  documents,
  ready,
}: {
  view: NavigationView;
  documents: number;
  ready: boolean;
}) {
  const [turn, setTurn] = useState(0);

  useEffect(() => {
    const timer = window.setInterval(() => {
      setTurn((value) => (value + 1) % 360);
    }, 6000);

    return () => {
      window.clearInterval(timer);
    };
  }, []);

  /*
   * La couronne s'allume a proportion de ce que NOVA a lu : les
   * graduations basculent en cyan a mesure que la memoire se
   * remplit. Sans document, la couronne est eteinte —
   * l'instrument dit la verite.
   */
  const lit = Math.round(
    Math.min(documents / 500, 1) * GRADUATIONS,
  );

  return (
    <div
      className={ready ? "nova-core is-ready" : "nova-core"}
      data-view={view}
    >
      <div className="nova-core-halo" />

      <svg
        className="nova-core-emblem"
        viewBox="0 0 200 200"
        role="img"
        aria-label="NOVA Brain"
      >
        <defs>
          <radialGradient id="nova-nucleus" cx="38%" cy="32%">
            <stop offset="0%" stopColor="#f4f9ff" />
            <stop offset="55%" stopColor="#38e0ff" />
            <stop offset="100%" stopColor="#0b1424" />
          </radialGradient>

          <linearGradient
            id="nova-orbit"
            x1="0"
            y1="0"
            x2="1"
            y2="1"
          >
            <stop offset="0%" stopColor="#38e0ff" stopOpacity="0.9" />
            <stop offset="55%" stopColor="#38e0ff" stopOpacity="0.35" />
            <stop offset="100%" stopColor="#38e0ff" stopOpacity="0.02" />
          </linearGradient>
        </defs>

        {/* Le disque central */}
        <circle
          cx="100"
          cy="100"
          r="44"
          fill="url(#nova-nucleus)"
          opacity="0.28"
        />

        <circle
          cx="100"
          cy="100"
          r="44"
          fill="none"
          stroke="#38e0ff"
          strokeOpacity="0.35"
          strokeWidth="0.8"
        />

        {/* L'anneau orbitaire, incline : il coupe le disque */}
        <ellipse
          cx="100"
          cy="100"
          rx="88"
          ry="30"
          fill="none"
          stroke="url(#nova-orbit)"
          strokeWidth="1.6"
          transform="rotate(-24 100 100)"
        />

        {/* La couronne de graduations */}
        <g>
          {Array.from({ length: GRADUATIONS }).map(
            (_, index) => {
              const angle = (index / GRADUATIONS) * 360 - 90;

              const on = index < lit;

              return (
                <line
                  key={index}
                  x1="100"
                  y1="66"
                  x2="100"
                  y2={on ? 57 : 60}
                  stroke="#38e0ff"
                  strokeOpacity={on ? 0.85 : 0.18}
                  strokeWidth={on ? 1.2 : 0.8}
                  transform={`rotate(${angle} 100 100)`}
                />
              );
            },
          )}
        </g>

        {/* Deux arcs fins, pour fermer la composition */}
        <path
          d="M 28 118 A 76 76 0 0 0 172 118"
          fill="none"
          stroke="#38e0ff"
          strokeOpacity="0.22"
          strokeWidth="0.9"
        />

        <path
          d="M 46 84 A 66 66 0 0 1 154 84"
          fill="none"
          stroke="#38e0ff"
          strokeOpacity="0.14"
          strokeWidth="0.7"
        />

        {/* Les quatre reperes cardinaux */}
        {CARDINALS.map((angle) => (
          <circle
            key={angle}
            cx="100"
            cy="12"
            r="2.4"
            fill="#38e0ff"
            transform={`rotate(${angle} 100 100)`}
          />
        ))}
      </svg>

      <div className="nova-core-name">
        <span className="nova-core-name-main">NOVA</span>

        <span className="nova-core-name-sub">Brain</span>
      </div>
    </div>
  );
}

export default Core;
