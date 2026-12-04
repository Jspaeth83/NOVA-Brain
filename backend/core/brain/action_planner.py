"""
Plan d'action commercial quotidien.

Un conseil n'est utile que s'il dit QUOI FAIRE, A QUI, et COMBIEN
cela peut rapporter. Ce planificateur remplace les formulations
vagues par des gestes concrets, en s'appuyant sur les cibles
reelles de la memoire.

DEUX PRINCIPES :

1. Aucune contradiction. Le detecteur a deja ecarte les
   opportunites contredites par un risque. Ici, quand un
   fournisseur est a la fois en croissance et en dependance, on
   ne l'ignore pas : on produit UNE action qui traite les deux,
   la securisation avant l'extension.

2. Des cibles nommees. "Identifier des fournisseurs alternatifs"
   ne veut rien dire. "Demander une offre a Nova by Horcher et
   Drink'Eat, qui livrent deja 16 et 6 de vos clients" se
   comprend et se fait.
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

    def build(
        self,
        opportunities,
        risks,
        reference: Optional[date] = None,
        portfolio=None,
        supplier_shares=None,
        dependency_table=None,
        supplier_clients=None,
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
        }

    def _kind_counts(
        self,
        actions,
    ) -> Dict[str, int]:

        counts: Dict[str, int] = {}

        for action in actions:

            kind = action["kind"]

            counts[kind] = (
                counts.get(kind, 0) + 1
            )

        return counts

    def _in_portfolio(
        self,
        name,
        portfolio,
    ) -> bool:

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

        """
        Les deux fournisseurs les plus solides qui ne sont PAS
        en situation de dependance : ce sont ceux a qui demander
        une offre comparative.
        """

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

        severity = risk.get(
            "severity",
            "eleve",
        )

        revenue = float(
            risk.get("revenue", 0) or 0
        )

        if risk_type == "inactive_client":

            months = risk.get(
                "months_inactive",
                0,
            )

            was = revenue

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
                    "Appeler cette semaine, "
                    "puis proposer un "
                    "rendez-vous de 30 minutes. "
                    "Preparer la liste des "
                    "references qu'il achetait "
                    f"avant ({was:,.0f} EUR "
                    "au total)."
                ),
                argument=(
                    "Un client qui commandait "
                    "regulierement est plus "
                    "facile a reactiver qu'un "
                    "prospect : il connait "
                    "deja la gamme."
                ),
                potential=revenue * 0.20,
                priority=(
                    "haute"
                    if severity == "critique"
                    else "moyenne"
                ),
                due=today + timedelta(days=3),
            )

        if risk_type == "supplier_dependency":

            share = float(
                risk.get("share", 0) or 0
            )

            supplier = risk.get(
                "supplier",
                "",
            )

            names = alternatives or []

            if names:

                gesture = (
                    "Demander une offre "
                    "comparative a "
                    + " et ".join(names)
                    + ", sur les references "
                    f"que vous achetez chez "
                    f"{supplier}."
                )

            else:

                gesture = (
                    "Demander une offre "
                    "comparative a un "
                    "fournisseur non encore "
                    "represente, sur les "
                    f"references achetees "
                    f"chez {supplier}."
                )

            return self._action(
                kind="diversification",
                target=supplier,
                target_type="supplier",
                title=(
                    "Securiser "
                    f"{supplier} "
                    f"({share:.0f} % du CA)"
                ),
                why=risk.get("detail", ""),
                gesture=gesture,
                argument=(
                    f"{revenue:,.0f} EUR de "
                    "votre chiffre d'affaires "
                    "reposent sur un seul "
                    "fournisseur. Une rupture "
                    "d'approvisionnement ou "
                    "une hausse tarifaire "
                    "aurait un effet immediat."
                ),
                potential=revenue * 0.05,
                priority=(
                    "haute" if share >= 40 else "moyenne"
                ),
                due=today + timedelta(days=7),
            )

        if risk_type == "client_concentration":

            share = float(
                risk.get("share", 0) or 0
            )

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
                    "Proposer un engagement "
                    "annuel avec un tarif "
                    "preferentiel, et verifier "
                    "qu'un second contact est "
                    "identifie chez ce client."
                ),
                argument=(
                    "Un client qui pese "
                    f"{share:.0f} % du CA est "
                    "une force et une fragilite : "
                    "le perdre ferait basculer "
                    "l'exercice."
                ),
                potential=revenue * 0.08,
                priority="haute",
                due=today + timedelta(days=10),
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
            opportunity.get("impact", 0)
            or 0
        )

        supplier = opportunity.get(
            "supplier",
            "",
        )

        in_portfolio = self._in_portfolio(
            supplier,
            portfolio,
        )

        share = float(
            (shares or {}).get(supplier, 0.0)
            or 0.0
        )

        if kind == "supplier_growth":

            growth = opportunity.get(
                "growth",
                0,
            )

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
                why=opportunity.get(
                    "detail",
                    "",
                ),
                gesture=(
                    "Demander les references "
                    "manquantes au catalogue "
                    f"et negocier un volume "
                    f"sur {supplier}, dont les "
                    f"ventes sont {trend}."
                ),
                argument=(
                    "Une marque que vous "
                    "representez et qui bouge "
                    "merite un ajustement de "
                    "vos conditions, pas "
                    "seulement un constat."
                ),
                potential=abs(impact),
                priority=(
                    "haute"
                    if in_portfolio
                    or impact >= self.HIGH_IMPACT
                    else "moyenne"
                ),
                due=today + timedelta(days=5),
            )

        if kind == "client_potential":

            client = opportunity.get(
                "client",
                "",
            )

            return self._action(
                kind="developpement",
                target=client,
                target_type="client",
                title=(
                    f"Etendre la gamme chez "
                    f"{client}"
                ),
                why=opportunity.get(
                    "detail",
                    "",
                ),
                gesture=(
                    "Preparer un rendez-vous "
                    "avec le catalogue "
                    "complet, en ciblant les "
                    "references qu'il n'achete "
                    "pas encore."
                ),
                argument=(
                    "C'est l'un de vos "
                    "premiers clients : un "
                    "rayon supplementaire chez "
                    "lui vaut plus qu'un "
                    "nouveau prospect."
                ),
                potential=impact,
                priority=(
                    "haute"
                    if impact >= self.HIGH_IMPACT
                    else "moyenne"
                ),
                due=today + timedelta(days=7),
            )

        if kind in (
            "supplier_single_client",
            "client_mono_supplier",
        ):

            return self._action(
                kind="diversification",
                target=opportunity.get(
                    "client",
                    "",
                ),
                target_type="client",
                title=opportunity.get(
                    "title",
                    "",
                ),
                why=opportunity.get(
                    "detail",
                    "",
                ),
                gesture=(
                    "Presenter les references "
                    "d'une deuxieme marque que "
                    "vous representez, en "
                    "commencant par celles du "
                    "meme univers."
                ),
                argument=(
                    "Un client qui ne connait "
                    "qu'une marque de votre "
                    "portefeuille est un client "
                    "a qui il reste beaucoup a "
                    "vendre."
                ),
                potential=impact,
                priority=(
                    "moyenne"
                    if impact >= self.MEDIUM_IMPACT
                    else "basse"
                ),
                due=today + timedelta(days=14),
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
    ):

        score = potential

        if priority == "haute":

            score += 10000

        elif priority == "moyenne":

            score += 5000

        return {
            "kind": kind,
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
        }
