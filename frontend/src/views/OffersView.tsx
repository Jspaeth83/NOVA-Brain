/*
 * Retire lors du nettoyage du 2026-12-07.
 *
 * POURQUOI : la vue ne montrait que quatre champs — fournisseur,
 * produit, EAN, prix — soit exactement ce que porte le catalogue
 * produits. Avec des tarifs consultables par ailleurs, elle
 * creait un second endroit ou lire un prix, donc un risque reel
 * de se tromper.
 *
 * RETABLIR : si un jour les offres doivent porter ce que les
 * tarifs ne portent pas — une remise negociee, une duree de
 * validite, une condition d'achat — la vue se reconstruit depuis
 * la route /offers, qui est intacte.
 */
