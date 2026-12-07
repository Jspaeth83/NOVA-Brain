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

  /*
   * Justesse de la correspondance entre le nom du fournisseur et
   * le dossier trouve. 0 quand aucun rapprochement n'a ete fait.
   */
  folder_confidence: number;

  /*
   * true quand le fournisseur vient des documents LUS, false
   * quand il vient seulement d'un dossier present sur le disque
   * dont les documents n'ont pas encore ete analyses. L'interface
   * ne presente pas les deux de la meme facon : un dossier non lu
   * n'a pas de chiffres, et le dire evite de croire a un zero.
   */
  known: boolean;
}
