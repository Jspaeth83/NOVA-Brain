export interface SupplierRecord {
  name: string;
  revenue: number;
  commission: number;
  share: number;
  clients: number;
  products: number;

  /*
   * Chemin REEL du dossier du fournisseur sur le disque. Vide
   * quand NOVA n'a trouve aucun dossier correspondant : l'interface
   * n'affiche alors pas de bouton d'ouverture, plutot qu'un lien
   * qui ne menerait nulle part.
   */
  folder: string;
}
