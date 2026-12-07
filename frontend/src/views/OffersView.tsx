/*
 * Retire lors du nettoyage du 2026-12-07.
 *
 * POURQUOI : la vue ne montrait que quatre champs — fournisseur,
 * produit, EAN, prix — soit exactement ce que porte le catalogue
 * produits. Avec des tarifs consultables par ailleurs, elle
 * creait un second endroit ou lire un prix, donc un risque reel
 * de se tromper. Elle n'est pas a retablir : les tarifs font foi.
 *
 * La route /offers reste cote backend, sans appelant : la
 * retirer est un autre chantier, a faire quand on saura si
 * quelque chose d'autre s'y adosse.
 */
