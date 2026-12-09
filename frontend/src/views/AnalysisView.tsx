/*
 * Retire lors du nettoyage du 2026-12-09.
 *
 * POURQUOI : la vue ne faisait qu'un geste utile — forcer un
 * recalcul par /refresh — et afficher des chiffres deja presents
 * ailleurs. Le geste est conserve sous forme de bouton
 * "Relancer l'analyse" dans le Centre, avec son compteur de
 * secondes ; les chiffres sont passes dans les compteurs du
 * Centre.
 *
 * La route /refresh et le service refreshAnalysis restent :
 * c'est le Centre qui les appelle.
 */
