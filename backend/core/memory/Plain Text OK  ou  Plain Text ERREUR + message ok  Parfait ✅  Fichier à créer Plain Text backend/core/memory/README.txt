# Purpose: neutralise un dossier fantome du depot.
#
# CE FICHIER EXISTE POUR REPARER UN ACCIDENT DE CREATION.
#
# Un fichier avait ete cree par erreur a ce chemin, compose du
# texte d'une conversation colle dans un nom de dossier :
#
#   backend/core/memory/Plain Text OK ou Plain Text ERREUR ...
#     ... Fichier a creer Plain Text backend/core/memory/
#       product_packaging_extractor.py
#
# Ce fichier etait un DOUBLON STRICT de
# backend/core/memory/product_packaging_extractor.py : les deux
# portaient le meme SHA (aa8780c8). L'original est intact et a sa
# place ; la copie n'etait referencee par aucun import.
#
# POURQUOI CE N'EST PAS SANS CONSEQUENCE : nova_server.spec copie
# tout le dossier backend/ dans le binaire gele, et
# collect_submodules("backend") parcourt la meme arborescence. Le
# dossier partait donc dans l'executable sous un nom a espaces, un
# emoji et un point d'interrogation — de quoi faire echouer une
# archive selon l'encodage, pour du code qui n'etait appele par
# personne.
#
# CE MARQUEUR RESTE POUR QUE L'ACCIDENT NE REVIENNE PAS : si un
# outil recree ce chemin, le fichier suivant sera evident.

raise SystemExit(
    "Ce dossier est un vestige, il ne doit contenir aucun code. "
    "Voir ce fichier pour l'explication."
)
