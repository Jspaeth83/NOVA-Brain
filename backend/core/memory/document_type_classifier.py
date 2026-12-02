class DocumentTypeClassifier:

    def classify(
        self,
        text: str,
    ) -> str:

        upper_text = text.upper()

        score = {
            "SUPPLIER": 0,
            "PRICE_LIST": 0,
            "ORDER": 0,
            "COMMISSION_REPORT": 0,
            "SALES_REPORT": 0,
            "CLIENT_MATRIX": 0,
            "CONTRACT": 0,
            "OFFER": 0,
            "CRM_EXPORT": 0,
            "UNKNOWN": 0,
        }

        #
        # FOURNISSEURS
        #

        supplier_keywords = [
            "DOMAINE",
            "DOMAINES",
            "CHATEAU",
            "CHÂTEAU",
            "MAISON",
            "DISTILLERY",
            "DISTILLING",
            "EARL",
            "SARL",
            "SAS",
            "EURL",
        ]

        for keyword in supplier_keywords:
            if keyword in upper_text:
                score["SUPPLIER"] += 1

        #
        # TARIFS / CATALOGUES
        #

        price_keywords = [
            "TARIF",
            "PRIX",
            "PVC",
            "HT",
            "TTC",
            "CATALOGUE",
            "CUVÉE",
            "CUVEE",
            "EAN",
        ]

        for keyword in price_keywords:
            if keyword in upper_text:
                score["PRICE_LIST"] += 1

        #
        # COMMANDES
        #

        if "BON DE COMMANDE" in upper_text:
            score["ORDER"] += 10

        if "COMMANDE" in upper_text:
            score["ORDER"] += 5

        if "DATE DE COMMANDE" in upper_text:
            score["ORDER"] += 10

        #
        # CONTRATS
        #

        if "CONTRAT" in upper_text:
            score["CONTRACT"] += 10

        if "MANDAT" in upper_text:
            score["CONTRACT"] += 5

        #
        # OFFRES
        #

        if "OFFRE" in upper_text:
            score["OFFER"] += 5

        if "PROMOTION" in upper_text:
            score["OFFER"] += 5

        #
        # RAPPORT COMMISSIONS
        #

        commission_signals = [
            "COMMISSION",
            "COMMISSIONS",
            "TAUX DE COMMISSION",
            "COMMISSION (€)",
            "COMMISSION (%)",
        ]

        for signal in commission_signals:
            if signal in upper_text:
                score["COMMISSION_REPORT"] += 3

        #
        # RAPPORT COMMERCIAL
        #

        sales_signals = [
            "CLIENT",
            "FOURNISSEUR",
            "CA BRUT",
            "CHIFFRE D’AFFAIRES",
            "CHIFFRE D'AFFAIRES",
            "CA CUMULÉ",
            "CA CUMULE",
            "OBJECTIF",
            "PILOTAGE COMMERCIAL",
        ]

        for signal in sales_signals:
            if signal in upper_text:
                score["SALES_REPORT"] += 2

        #
        # MATRICE CLIENTS
        #

        if (
            "CLIENTS ACTIFS" in upper_text
            and "TOTAL CA" in upper_text
        ):
            score["CLIENT_MATRIX"] += 20

        #
        # EXPORT CRM
        #

        crm_signals = [
            "CLIENT",
            "CONTACT",
            "TÉLÉPHONE",
            "TELEPHONE",
            "EMAIL",
            "@",
        ]

        crm_hits = 0

        for signal in crm_signals:
            if signal in upper_text:
                crm_hits += 1

        if crm_hits >= 4:
            score["CRM_EXPORT"] += crm_hits

        #
        # TABLEAU COMMERCIAL STRUCTURÉ
        #

        commercial_columns = [
            "CLIENT",
            "FOURNISSEUR",
            "CA BRUT",
            "COMMISSION",
        ]

        column_count = 0

        for column in commercial_columns:
            if column in upper_text:
                column_count += 1

        if column_count >= 3:
            score["SALES_REPORT"] += 25

        #
        # CHOIX FINAL
        #

        best_type = "UNKNOWN"
        best_score = 0

        for document_type, value in score.items():

            if value > best_score:

                best_score = value
                best_type = document_type

        return best_type