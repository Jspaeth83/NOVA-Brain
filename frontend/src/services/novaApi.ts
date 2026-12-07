/*
 * Retire lors du nettoyage du 2026-12-07.
 *
 * Ce n'etait PAS un doublon d'apiClient : c'etait une couche
 * metier correcte, qui exposait /brain/analyze et /memory. Mais
 * aucun fichier de l'application ne l'importait : AnalysisView
 * et KnowledgeView passent par leurs propres services. Code non
 * appele, donc retire.
 *
 * Les deux routes restent disponibles : voir analysisService et
 * knowledgeService.
 */
