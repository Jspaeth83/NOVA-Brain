"""
Ce qu'un document de tarifs est, et ce qu'il n'est pas.

UN BON DE COMMANDE N'EST PAS UN TARIF. NI UN DEVIS. NI UNE FACTURE.

Sans ce filtre, la vue Tarifs listait des centaines de documents
comme "non lus" : bons de commande Leclerc, devis Lissenheim,
factures, historiques. Aucun n'est un catalogue. Le lecteur les
essayait, ne trouvait rien, et l'interface les affichait.

TROIS REPONSES POSSIBLES, ET ELLES SONT DISTINCTES :

  catalogue  — c'est un tarif : NOVA le lit ;
  document   — c'est une piece commerciale : NOVA l'ignore en
               silence, il n'a rien a faire dans cette vue ;
  inconnu    — on ne sait pas : on le propose a l'ouverture d'un
               clic, sans le lire.

LA REGLE DE JUSTESSE :

ce qui n'est pas lisible avec certitude reste LISTE, ouvrable d'un
clic, et n'entre pas au catalogue. Un prix deduit d'une mise en
page se propage dans un chiffre d'affaires ; un "a ouvrir" ne se
propage pas.
"""

from typing import List

# Ce qui designe un catalogue.
CATALOG_MARKERS = (
    "tarif",
    "tarifs",
    "brochure",
    "catalogue",
    "catalog",
    "game",
    "gamme",
)

# Ce qui designe une piece commerciale, jamais un catalogue.
DOCUMENT_MARKERS = (
    "bon de commande",
    "bon de livraison",
    "bon de preparation",
    "devis",
    "facture",
    "factures",
    "avoir",
    "proforma",
    "releve",
    "historique",
    "histo",
    "commande",
    "livraison",
    "preparation",
    "prepa",
    "note de debit",
    "duplicata",
)

YEARS = (
    "2024",
    "2025",
    "2026",
    "2027",
    "2028",
)


def _fold(text: str) -> str:

    import unicodedata

    value = unicodedata.normalize("NFKD", str(text or ""))

    return "".join(
        c for c in value
        if not unicodedata.combining(c)
    ).lower()


def classify(text: str) -> str:

    """
    "catalogue", "document" ou "inconnu", d'apres un titre.

    La piece commerciale est testee AVANT le catalogue : un fichier
    nomme "Tarifs - Bon de commande" est un bon de commande.
    """

    low = _fold(text)

    if not low.strip():

        return "inconnu"

    for marker in DOCUMENT_MARKERS:

        if _fold(marker) in low:

            return "document"

    for marker in CATALOG_MARKERS:

        if _fold(marker) in low:

            return "catalogue"

    for year in YEARS:

        if year in low:

            return "catalogue"

    return "inconnu"


def classify_document(name: str, headings: List[str] = None) -> str:

    """
    Le type d'un document : son nom d'abord, puis ses titres.

    Le nom du fichier suffit dans la plupart des cas. Les titres
    sont la seconde chance : un classeur nomme "doc1.xlsx" dont
    l'entete annonce "TARIF 2026" est un catalogue.
    """

    kind = classify(name)

    if kind != "inconnu":

        return kind

    for heading in headings or []:

        kind = classify(heading)

        if kind != "inconnu":

            return kind

    return "inconnu"


def is_catalog(name: str, headings: List[str] = None) -> bool:

    """Vrai seulement quand on est sur : un bon de commande ne l'est pas."""

    return classify_document(name, headings) == "catalogue"
