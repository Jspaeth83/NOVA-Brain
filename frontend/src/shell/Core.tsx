/*
 * Le noyau — l'identite de NOVA.
 *
 * UN VRAI LOGO, CONSTRUIT, PAS UNE DECORATION :
 *
 *   - un disque central, la ou se lit le nom ;
 *   - un anneau orbitaire incline, qui coupe le disque ;
 *   - quatre points cardinaux sur cet anneau, comme les
 *     reperes d'un instrument ;
 *   - une couronne de graduations, dont la densite dit le
 *     nombre de documents lus ;
 *   - deux arcs fins, qui ferment la composition.
 *
 * LE MOUVEMENT DIT L'ETAT, ET RIEN D'AUTRE :
 *
 *   - PENDANT LA LECTURE, la couronne tourne : c'est un
 *     instrument qui cherche. Le tour est rapide au debut, puis
 *     ralentit, pour ne pas paraitre fige quand l'attente dure.
 *   - QUAND LA MEMOIRE EST PRETE, elle s'arrete net. Le silence
 *     du mouvement est le signal : il n'y a plus rien a attendre.
 *
 * CE QUI A ETE CORRIGE, ET POURQUOI :
 *
 * la couronne suivait la prop `ready` d'App.tsx, qui passe a vrai
 * des que /workspace repond. Or /workspace repond en premier, bien
 * avant que la memoire soit construite : la couronne s'arretait
 * donc avant que le Centre soit rempli, et l'instrument mentait —
 * il disait "fini" pendant que NOVA lisait encore.
 *
 * Elle suit desormais `reading`, l'etat de LECTURE reelle, que la
 * vue du Centre fait remonter pendant et apres son chargement.
 * Tant que la lecture dure, la couronne tourne.
 *
 * Aucune animation ne tourne pour rien, et aucune ne s'arrete
 * sans raison : chaque etat a le comportement qu'il merite.
 *
 * POSITIONNEMENT : le decalage horizontal est isole dans la
 * variable --nova-core-shift, fixee a 1 cm, au debut de la
 * feuille de style. Une seule valeur a changer pour deplacer.
 */

import { useEffect, useState } from "react";

import type { NavigationView } from "../types/navigation";

const GRADUATIONS = 72;

/* Les quatre reperes cardinaux, poses sur l'anneau. */
const CARDINALS = [0, 90, 180, 270];

/*
 * Periodes de rotation, en millisecondes. Deux vitesses plutot
 * qu'une : le premier tour est vif — l'application repond — les
 * suivants sont lents, pour ne pas transformer l'attente en
 * manège.
 */
const TURN_FAST = 2600;
const TURN_SLOW = 5200;

function Core({
  view,
  documents,
  reading,
}: {
  view: NavigationView;
  documents: number;
  reading: boolean;
}) {
  const [turn, setTurn] = useState(0);

  const [slow, setSlow] = useState(false);

  /*
   * La couronne tourne TANT QUE LA LECTURE DURE. `reading` vient
   * du Centre : il est vrai pendant que la memoire se construit,
   * et faux une fois qu'elle est servie.
   */
  const loading = reading;

  useEffect(() => {
    if (!loading) {
      /*
       * On arrete, et on remet l'angle a zero : la fin de la
       * lecture laisse le logo dans une position stable et
       * reproductible, pas dans un angle aleatoire.
       */
      setTurn(0);
      setSlow(false);

      return;
    }

    const period = slow ? TURN_SLOW : TURN_FAST;

    const timer = window.setInterval(() => {
      setTurn((value) => (value + 0.6) % 360);
    }, period / 60);

    return () => {
      window.clearInterval(timer);
    };
  }, [loading, slow]);

  /*
   * Apres un premier tour complet, on ralentit. Le changement
   * n'a lieu qu'une fois : l'instrument s'installe dans son
   * regime d'attente, il ne s'agite pas.
   */
  useEffect(() => {
    if (!loading) {
      return;
    }

    const timer = window.setTimeout(() => {
      setSlow(true);
    }, TURN_FAST);

    return () => {
      window.clearTimeout(timer);
    };
  }, [loading]);

  /*
   * La couronne s'allume a proportion de ce que NOVA a lu. Sans
   * document, elle reste eteinte — l'instrument dit la verite.
   */
  const lit = Math.round(
    Math.min(documents / 500, 1) * GRADUATIONS,
  );

  /*
   * Pendant la lecture, toutes les graduations sont allumees
   * faiblement : la couronne est complete, mais en attente. A
   * l'arrivee des donnees, seules les graduees lues restent
   * vives.
   */
  const opacity = (index: number) => {
    if (loading) {
      return index % 6 === 0 ? 0.7 : 0.22;
    }

    return index < lit ? 0.85 : 0.18;
  };

  return (
    <div
      className={loading ? "nova-core" : "nova-core is-ready"}
      data-view={view}
      data-loading={loading ? "true" : "false"}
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
          opacity={loading ? 0.4 : 0.28}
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

        {/*
         * L'anneau orbitaire. Il tourne avec la couronne pendant
         * la lecture : c'est lui qui donne la lecture d'un
         * noyau en rotation, sans autre artifice.
         */}
        <ellipse
          cx="100"
          cy="100"
          rx="88"
          ry="30"
          fill="none"
          stroke="url(#nova-orbit)"
          strokeWidth="1.6"
          transform={`rotate(${-24 + turn * 0.4} 100 100)`}
        />

        {/* La couronne de graduations */}
        <g transform={`rotate(${turn} 100 100)`}>
          {Array.from({ length: GRADUATIONS }).map(
            (_, index) => {
              const angle = (index / GRADUATIONS) * 360 - 90;

              const vivid = opacity(index);

              return (
                <line
                  key={index}
                  x1="100"
                  y1="66"
                  x2="100"
                  y2={vivid > 0.5 ? 57 : 60}
                  stroke="#38e0ff"
                  strokeOpacity={vivid}
                  strokeWidth={vivid > 0.5 ? 1.2 : 0.8}
                  transform={`rotate(${angle} 100 100)`}
                />
              );
            },
          )}
        </g>

        {/* Deux arcs fins, pour fermer la composition */}
        <g transform={`rotate(${turn * -0.25} 100 100)`}>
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
        </g>

        {/* Les quatre reperes cardinaux */}
        {CARDINALS.map((angle) => (
          <circle
            key={angle}
            cx="100"
            cy="12"
            r="2.4"
            fill="#38e0ff"
            transform={`rotate(${angle + turn * 0.15} 100 100)`}
            opacity={loading ? 0.75 : 1}
          />
        ))}
      </svg>

      <div className="nova-core-name">
        <span className="nova-core-name-main">NOVA</span>

        <span className="nova-core-name-sub">
          {loading ? "Lecture..." : "Brain"}
        </span>
      </div>
    </div>
  );
}

export default Core;
