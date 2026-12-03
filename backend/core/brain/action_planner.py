"""
Plan d'action commercial quotidien.

C'est la couche qui repond a : "Que dois-je faire aujourd'hui ?"

L'agent commercial represente tous les fournisseurs presents dans
ses ventes : un fournisseur a faible CA n'est donc pas moins
prioritaire qu'un gros. La priorite se joue sur le POTENTIEL DE
DEVELOPPEMENT, pas sur le montant deja realise.

Aucune action n'est produite sans donnee reelle a l'appui.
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

    def build(
        self,
        opportunities,
        risks,
        reference: Optional[date] = None,
        portfolio=None,
        supplier_shares=None,
    ) -> Dict[str, Any]:

        today = reference or date.today()

        actions: List[Dict[str, Any]] = []

        for risk in risks or []:

            action = self._from_risk(
                risk,
                today,
                portfolio,
            )

            if action:
                actions.append(action)

        for opportunity in opportunities or []:

            action = self._from_opportunity(
                opportunity,
                today,
                portfolio,
                supplier_shares or {},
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

        if not name:
            return False

        if portfolio is None:
            return False

        return portfolio.contains(name)

    def _from_risk(
        self,
        risk,
        today,
        portfolio=None,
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

            return self._action(
                kind="visite",
                target=risk.get("client", ""),
                target_type="client",
                title=(
                    "Relancer "
                    f"{risk.get('client', '')}"
                ),
                why=risk.get("detail", ""),
                gesture=(
                    "Appeler puis programmer "
                    "une visite : aucun contact "
                    f"depuis {months} mois."
                ),
                argument=self._argument_for(
                    risk,
                    "client",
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

            return self._action(
                kind="diversification",
                target=supplier,
                target_type="supplier",
                title=(
                    "Reduire la dependance "
                    f"a {supplier}"
                ),
                why=risk.get("detail", ""),
                gesture=(
                    "Identifier deux "
                    "fournisseurs alternatifs "
                    "et leur demander une offre "
                    "comparative."
                ),
                argument=self._argument_for(
                    risk,
                    "supplier",
                ),
                potential=revenue * 0.05,
                priority=(
                    "haute"
                    if share >= 40
                    or self._in_portfolio(
                        supplier,
                        portfolio,
                    )
                    else "moyenne"
                ),
                due=today + timedelta(days=7),
            )

        if risk_type == "client_concentration":

            return self._action(
                kind="fidelisation",
                target=risk.get("client", ""),
                target_type="client",
                title=(
                    "Securiser "
                    f"{risk.get('client', '')}"
                ),
                why=risk.get("detail", ""),
                gesture=(
                    "Proposer un engagement "
                    "annuel pour stabiliser "
                    "cette part du CA."
                ),
                argument=self._argument_for(
                    risk,
                    "client",
                ),
                potential=revenue * 0.08,
                priority="haute",
                due=today + timedelta(days=10),
            )

        return None

    def _from_opportunity(
        self,
        opportunity,
        today,
        portfolio=None,
        supplier_shares=None,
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
            (supplier_shares or {}).get(
                supplier,
                0.0,
            )
            or 0.0
        )

        #
        # Un fournisseur represente qui pese peu est un
        # fournisseur sous-exploite : c'est le premier gisement.
        #

        underdeveloped = (
            in_portfolio
            and 0 < share
            < self.UNDERDEVELOPED_SHARE
        )

        if kind == "supplier_growth":

            growth = opportunity.get(
                "growth",
                0,
            )

            return self._action(
                kind="developpement",
                target=supplier,
                target_type="supplier",
                title=(
                    "Capitaliser sur "
                    f"{supplier}"
                ),
                why=opportunity.get(
                    "detail",
                    "",
                ),
                gesture=(
                    "Negocier des "
                    "conditions et un volume "
                    "pour accompagner la "
                    "croissance de "
                    f"{growth:.0f} %."
                ),
                argument=self._argument_for(
                    opportunity,
                    "supplier",
                ),
                potential=impact,
                priority=(
                    "haute"
                    if in_portfolio
                    or impact >= self.HIGH_IMPACT
                    else "moyenne"
                ),
                due=today + timedelta(days=5),
            )

        if kind == "client_potential":

            return self._action(
                kind="developpement",
                target=opportunity.get(
                    "client",
                    "",
                ),
                target_type="client",
                title=(
                    "Developper "
                    f"{opportunity.get('client', '')}"
                ),
                why=opportunity.get(
                    "detail",
                    "",
                ),
                gesture=(
                    "Proposer les "
                    "references non encore "
                    "achetees par ce client."
                ),
                argument=self._argument_for(
                    opportunity,
                    "client",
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
                    "Presenter le catalogue "
                    "complet pour elargir "
                    "la relation."
                ),
                argument=self._argument_for(
                    opportunity,
                    "client",
                ),
                potential=impact,
                priority=(
                    "haute"
                    if in_portfolio
                    and underdeveloped
                    else (
                        "moyenne"
                        if impact
                        >= self.MEDIUM_IMPACT
                        else "basse"
                    )
                ),
                due=today + timedelta(days=14),
            )

        return None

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

    def _argument_for(
        self,
        item,
        target_type,
    ) -> str:

        revenue = float(
            item.get("revenue", 0) or 0
        )

        share = float(
            item.get("share", 0) or 0
        )

        if target_type == "client":

            if share > 0:

                return (
                    "Ce client pese "
                    f"{share:.1f} % du CA "
                    f"({revenue:,.2f} EUR)."
                )

            return (
                "CA concerne : "
                f"{revenue:,.2f} EUR."
            )

        return (
            "CA fournisseur : "
            f"{revenue:,.2f} EUR."
        )
