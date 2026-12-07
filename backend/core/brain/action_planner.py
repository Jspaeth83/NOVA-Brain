"""
Plan d'action commercial quotidien.

Un conseil n'est utile que s'il dit QUOI FAIRE, A QUI, COMBIEN cela
peut rapporter, et D'OU VIENT l'information.

TROIS PRINCIPES :

1. Aucune contradiction. Le detecteur ecarte les opportunites
   contredites par un risque.

2. Des cibles nommees. "Identifier des fournisseurs alternatifs"
   ne veut rien dire ; "Demander une offre comparative a X et Y"
   se comprend et se fait.

3. Des sources citables. Une action issue d'un article de presse
   arrive avec ses references : titre, media, date, lien. Une
   action issue des ventes indique les chiffres qui la fondent.
   L'utilisateur remonte toujours a l'information d'origine.
"""

from datetime import date
from datetime import timedelta
from typing import Any
from typing import Dict
from typing import List
from typing import Optional


class ActionPlanner:

    HIGH_IMPACT = 3000.0

    MEDIUM_IMPACT = 1000.0

    UNDERDEVELOPED_SHARE = 15.0

    MAX_ALTERNATIVES = 2

    MAX_SOURCES = 3

    def build(
        self,
        opportunities,
        risks,
        reference: Optional[date] = None,
        portfolio=None,
        supplier_shares=None,
        dependency_table=None,
        supplier_clients=None,
        signals=None,
    ) -> Dict[str, Any]:

        today = reference or date.today()

        shares = supplier_shares or {}

        dependency = dependency_table or []

        dependent = {
            row["supplier"]
            for row in dependency
            if row.get("share", 0) >= 40
        }

        alternatives = self._alternatives(
            dependency,
            dependent,
        )

        actions: List[Dict[str, Any]] = []

        for risk in risks or []:

            action = self._from_risk(
                risk,
                today,
                portfolio,
                alternatives,
                supplier_clients or {},
            )

            if action:

                actions.append(action)

        for opportunity in opportunities or []:

            action = self._from_opportunity(
                opportunity,
                today,
                portfolio,
                shares,
                dependency,
            )

            if action:

                actions.append(action)

        for signal in self._business_signals(
            signals
        ):

            action = self._from_signal(
                signal,
                today,
            )

            if action:

                actions.append(action)

        actions.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        for index, action in enumerate(actions, start=1):

            action["rank"] = index

        week = actions[:5]

        return {
            "week": {
                "label": (
                    "Semaine du "
                    f"{today.strftime('%d/%m/%Y')}"
                ),
                "actions": week,
                "count": len(week),
            },
            "all_actions": actions,
            "total_actions": len(actions),
            "priority_count": len(
                [
                    item
                    for item in actions
                    if item["priority"] == "haute"
                ]
            ),
            "estimated_potential": round(
                sum(
                    item["potential"]
                    for item in week
                ),
                2,
            ),
            "kind_counts": self._kind_counts(
                actions
            ),
            "origin_counts": self._origin_counts(
                actions
            ),
        }

    def _kind_counts(self, actions) -> Dict[str, int]:

        counts: Dict[str, int] = {}

        for action in actions:

            kind = action["kind"]

            counts[kind] = (
                counts.get(kind, 0) + 1
            )

        return counts

    def _origin_counts(self, actions) -> Dict[str, int]:

        counts: Dict[str, int] = {}

        for action in actions:

            origin = action.get("origin", "donnees")

            counts[origin] = (
                counts.get(origin, 0) + 1
            )

        return counts

    def _in_portfolio(self, name, portfolio) -> bool:

        if not name or portfolio is None:

            return False

        return portfolio.contains(name)

    #
    # --------------------------------------------------
    # Cibles concretes

    def _alternatives(
        self,
        dependency,
        dependent,
    ) -> List[str]:

        candidates = [
            row["supplier"]
            for row in dependency
            if row["supplier"] not in dependent
            and row.get("share", 0) > 0
        ]

        return candidates[
            : self.MAX_ALTERNATIVES
        ]

    #
    # --------------------------------------------------
    # Veille : articles retenus parce qu'ils touchent votre activite

    def _business_signals(
        self,
        signals,
    ) -> List[Dict[str, Any]]:

        """
        Ne garde que les signaux rattaches a l'activite : un client,
        un fournisseur ou une maison reconnue dans l'article.
        """

        return [
            signal
            for signal in (signals or [])
            if signal.get("our_business")
        ]

    def _from_signal(
        self,
        signal,
        today,
    ):

        supplier = (
            signal.get("suppliers") or [""]
        )[0]

        client = (
            signal.get("clients") or [""]
        )[0]

        house = (
            signal.get("houses") or [""]
        )[0]

        if supplier:

            target, target_type = supplier, "supplier"

        elif client:

            target, target_type = client, "client"

        elif house:

            target, target_type = house, "produit"

        else:

            return None

        sector_label = signal.get("sector_label") or ""

        context = (
            f" votre rayon {sector_label}"
            if sector_label
            else " votre activite"
        )

        return self._action(
            kind="veille",
            target=target,
            target_type=target_type,
            title=(
                f"Verifier {target} : "
                f"{signal.get('title', '')[:60]}"
            ),
            why=signal.get("summary", ""),
            gesture=(
                "Lire l'article d'origine, puis "
                f"verifier l'effet sur{context} "
                "avant la prochaine commande."
            ),
            argument=(
                f"{signal.get('source', '')} signale "
                f"un mouvement qui touche "
                f"{target}. Source ouverte : "
                "vous jugez sur piece."
            ),
            potential=0.0,
            priority="moyenne",
            due=today + timedelta(days=7),
            origin="veille",
            sources=[self._signal_source(signal)],
        )

    def _signal_source(
        self,
        signal,
    ) -> Dict[str, Any]:

        """Reference citable d'un article de veille."""

        return {
            "title": signal.get("title", ""),
            "media": signal.get("source", ""),
            "date": signal.get("date", ""),
            "url": (
                signal.get("link")
                or signal.get("source_url", "")
            ),
            "lang": signal.get("lang", "fr"),
            "translatable": bool(
                signal.get("translatable")
            ),
        }

    #
    # --------------------------------------------------
    # Risques

    def _from_risk(
        self,
        risk,
        today,
        portfolio=None,
        alternatives=None,
        supplier_clients=None,
    ):

        risk_type = risk.get("type", "")

        severity = risk.get("severity", "eleve")

        revenue = float(risk.get("revenue", 0) or 0)

        if risk_type == "inactive_client":

            months = risk.get("months_inactive", 0)

            return self._action(
                kind="visite",
                target=risk.get("client", ""),
                target_type="client",
                title=(
                    "Reprendre contact avec "
                    f"{risk.get('client', '')}"
                ),
                why=risk.get("detail", ""),
                gesture=(
                    "Appeler cette semaine, puis "
                    "proposer un rendez-vous de 30 "
                    "minutes. Preparer la liste des "
                    "references qu'il achetait avant "
                    f"({revenue:,.0f} EUR au total)."
                ),
                argument=(
                    "Un client qui commandait "
                    "regulierement est plus facile a "
                    "reactiver qu'un prospect : il "
                    "connait deja la gamme."
                ),
                potential=revenue * 0.20,
                priority=(
                    "haute"
                    if severity == "critique"
                    else "moyenne"
                ),
                due=today + timedelta(days=3),
                origin="donnees",
                sources=[
                    {
                        "title": (
                            "Ventes du client "
                            f"{risk.get('client', '')}"
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": (
                            f"Aucune commande depuis "
                            f"{months} mois, "
                            f"{revenue:,.0f} EUR "
                            "au total."
                        ),
                    }
                ],
            )

        if risk_type == "supplier_dependency":

            share = float(risk.get("share", 0) or 0)

            supplier = risk.get("supplier", "")

            names = alternatives or []

            if names:

                gesture = (
                    "Demander une offre comparative "
                    "a " + " et ".join(names)
                    + ", sur les references que "
                    f"vous achetez chez {supplier}."
                )

            else:

                gesture = (
                    "Demander une offre comparative "
                    "a un fournisseur non encore "
                    "represente, sur les references "
                    f"achetees chez {supplier}."
                )

            return self._action(
                kind="diversification",
                target=supplier,
                target_type="supplier",
                title=(
                    f"Securiser {supplier} "
                    f"({share:.0f} % du CA)"
                ),
                why=risk.get("detail", ""),
                gesture=gesture,
                argument=(
                    f"{revenue:,.0f} EUR de votre "
                    "chiffre d'affaires reposent sur "
                    "un seul fournisseur. Une rupture "
                    "d'approvisionnement ou une hausse "
                    "tarifaire aurait un effet "
                    "immediat."
                ),
                potential=revenue * 0.05,
                priority=(
                    "haute" if share >= 40 else "moyenne"
                ),
                due=today + timedelta(days=7),
                origin="donnees",
                sources=[
                    {
                        "title": (
                            "Ventes du fournisseur "
                            f"{supplier}"
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": (
                            f"{revenue:,.2f} EUR, "
                            f"soit {share:.1f} % du "
                            "chiffre d'affaires suivi."
                        ),
                    }
                ],
            )

        if risk_type == "client_concentration":

            share = float(risk.get("share", 0) or 0)

            return self._action(
                kind="fidelisation",
                target=risk.get("client", ""),
                target_type="client",
                title=(
                    "Fideliser "
                    f"{risk.get('client', '')} "
                    f"({share:.0f} % du CA)"
                ),
                why=risk.get("detail", ""),
                gesture=(
                    "Proposer un engagement annuel "
                    "avec un tarif preferentiel, et "
                    "verifier qu'un second contact est "
                    "identifie chez ce client."
                ),
                argument=(
                    f"Un client qui pese {share:.0f} % "
                    "du CA est une force et une "
                    "fragilite : le perdre ferait "
                    "basculer l'exercice."
                ),
                potential=revenue * 0.08,
                priority="haute",
                due=today + timedelta(days=10),
                origin="donnees",
                sources=[
                    {
                        "title": (
                            "Ventes du client "
                            f"{risk.get('client', '')}"
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": (
                            f"{revenue:,.2f} EUR, "
                            f"soit {share:.1f} % du "
                            "chiffre d'affaires suivi."
                        ),
                    }
                ],
            )

        return None

    #
    # --------------------------------------------------
    # Opportunites

    def _from_opportunity(
        self,
        opportunity,
        today,
        portfolio=None,
        shares=None,
        dependency=None,
    ):

        kind = opportunity.get("type", "")

        impact = float(
            opportunity.get("impact", 0) or 0
        )

        supplier = opportunity.get("supplier", "")

        client = opportunity.get("client", "")

        in_portfolio = self._in_portfolio(
            supplier,
            portfolio,
        )

        if kind == "supplier_growth":

            growth = opportunity.get("growth", 0)

            trend = (
                "a la hausse"
                if growth > 0
                else "en recul"
            )

            return self._action(
                kind="developpement",
                target=supplier,
                target_type="supplier",
                title=(
                    f"Accompagner {supplier} "
                    f"({growth:+.0f} %)"
                ),
                why=opportunity.get("detail", ""),
                gesture=(
                    "Demander les references "
                    "manquantes au catalogue et "
                    "negocier un volume sur "
                    f"{supplier}, dont les ventes "
                    f"sont {trend}."
                ),
                argument=(
                    "Une marque que vous representez "
                    "et qui bouge merite un ajustement "
                    "de vos conditions, pas seulement "
                    "un constat."
                ),
                potential=abs(impact),
                priority=(
                    "haute"
                    if in_portfolio
                    or impact >= self.HIGH_IMPACT
                    else "moyenne"
                ),
                due=today + timedelta(days=5),
                origin="donnees",
                sources=[
                    {
                        "title": (
                            "Ventes du fournisseur "
                            f"{supplier}"
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": opportunity.get(
                            "detail", ""
                        ),
                    }
                ],
            )

        if kind == "client_potential":

            return self._action(
                kind="developpement",
                target=client,
                target_type="client",
                title=(
                    f"Etendre la gamme chez {client}"
                ),
                why=opportunity.get("detail", ""),
                gesture=(
                    "Preparer un rendez-vous avec "
                    "le catalogue complet, en ciblant "
                    "les references qu'il n'achete pas "
                    "encore."
                ),
                argument=(
                    "C'est l'un de vos premiers "
                    "clients : un rayon supplementaire "
                    "chez lui vaut plus qu'un nouveau "
                    "prospect."
                ),
                potential=impact,
                priority=(
                    "haute"
                    if impact >= self.HIGH_IMPACT
                    else "moyenne"
                ),
                due=today + timedelta(days=7),
                origin="donnees",
                sources=[
                    {
                        "title": (
                            "Ventes du client "
                            f"{client}"
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": opportunity.get(
                            "detail", ""
                        ),
                    }
                ],
            )

        if kind in (
            "supplier_single_client",
            "client_mono_supplier",
        ):

            return self._action(
                kind="diversification",
                target=client
                or opportunity.get(
                    "supplier", ""
                ),
                target_type=(
                    "client" if client else "supplier"
                ),
                title=opportunity.get("title", ""),
                why=opportunity.get("detail", ""),
                gesture=(
                    "Presenter les references d'une "
                    "deuxieme marque que vous "
                    "representez, en commencant par "
                    "celles du meme univers."
                ),
                argument=(
                    "Un client qui ne connait "
                    "qu'une marque de votre "
                    "portefeuille est un client a qui "
                    "il reste beaucoup a vendre."
                ),
                potential=impact,
                priority=(
                    "moyenne"
                    if impact >= self.MEDIUM_IMPACT
                    else "basse"
                ),
                due=today + timedelta(days=14),
                origin="donnees",
                sources=[
                    {
                        "title": opportunity.get(
                            "title", ""
                        ),
                        "media": (
                            "Votre fichier de ventes"
                        ),
                        "date": "",
                        "url": "",
                        "lang": "fr",
                        "translatable": False,
                        "evidence": opportunity.get(
                            "detail", ""
                        ),
                    }
                ],
            )

        return None

    #
    # --------------------------------------------------
    # Fabrique

    def _action(
        self,
        kind,
        target,
        target_type,
        title,
        why,
        gesture,
        argument,
        potential,
        priority,
        due,
        origin="donnees",
        sources=None,
    ):

        score = potential

        if priority == "haute":

            score += 10000

        elif priority == "moyenne":

            score += 5000

        cleaned = [
            {
                "title": source.get("title", ""),
                "media": source.get("media", ""),
                "date": source.get("date", ""),
                "url": source.get("url", ""),
                "lang": source.get("lang", "fr"),
                "translatable": bool(
                    source.get("translatable")
                ),
                "evidence": source.get(
                    "evidence", ""
                ),
            }
            for source in (sources or [])
            if source.get("title")
            or source.get("url")
        ][: self.MAX_SOURCES]

        return {
            "kind": kind,
            "origin": origin,
            "target": target,
            "target_type": target_type,
            "title": title,
            "why": why,
            "gesture": gesture,
            "argument": argument,
            "potential": round(potential, 2),
            "priority": priority,
            "due": due.isoformat(),
            "due_label": due.strftime(
                "%d/%m/%Y"
            ),
            "score": round(score, 2),
            "sources": cleaned,
            "has_sources": bool(cleaned),
        }
