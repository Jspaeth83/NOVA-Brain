/*
 * Retire lors du nettoyage du 2026-12-07.
 *
 * POURQUOI : la vue ne montrait que des compteurs — fournisseurs,
 * clients, produits, lignes de vente, commissions, CA — et ces
 * chiffres prennent leur sens a cote des actions, pas dans une
 * vue separee. Ils sont desormais en tete du Centre de decision,
 * ou ils disent sur quoi repose le conseil qu'on lit juste apres.
 *
 * La route /knowledge et le service knowledgeService restent :
 * c'est le Centre qui les consomme maintenant.
 */
