/*
 * Les catalogues fournisseurs.
 *
 * La route rend les produits deja groupes, dans l'ordre demande :
 * univers -> fournisseur -> famille -> type. L'interface n'a donc
 * aucun tri a faire : elle affiche l'ordre qu'elle recoit.
 *
 * ELLE RECOIT AUSSI LES CHOIX POSSIBLES : les cinq univers du
 * logiciel, et les fournisseurs rencontres. C'est ce qui remplit
 * le menu de correction d'un produit mal classe.
 *
 * CORRIGER NE TOUCHE PAS UN CHIFFRE : la correction deplace un
 * classement, elle ne change ni un prix, ni un droit, ni une TVA.
 */

import { apiGet, apiPost } from "./apiClient";

export type TarifProduct = {
  name: string;
  reference: string;
  brand: string;
  millesime: string;
  color: string;
  appellation: string;
  family: string;
  section: string;
  particularity: string;
  contenance: string;
  degree: string;
  tva: string;
  gencode: string;
  packaging: string;
  price: number | string;
  rights: number | string;
  css: number | string;
  per_liter: number | string;
  univers: string;
  supplier?: string;
  document: string;
  document_path: string;
  corrected?: boolean;
  page?: number;
};

export type TarifType = {
  color: string;
  count: number;
  products: TarifProduct[];
};

export type TarifFamily = {
  family: string;
  count: number;
  types: TarifType[];
};

export type TarifSupplier = {
  supplier: string;
  count: number;
  documents: Array<{ name: string; path: string }>;
  families: TarifFamily[];
};

export type TarifUnivers = {
  univers: string;
  count: number;
  suppliers: TarifSupplier[];
};

export type TarifDocument = {
  name: string;
  path: string;
  supplier: string;
  products?: number;
  read_from?: string;
  reason?: string;
};

export type TarifChoices = {
  universes: string[];
  suppliers: string[];
};

export type TarifCatalog = {
  universes: TarifUnivers[];
  products: number;
  documents: TarifDocument[];
  documents_non_lus: TarifDocument[];
  choices: TarifChoices;
  corrections: { corrections: number; file: string };
  note: string;
};

export async function getTarifs(): Promise<TarifCatalog> {
  return apiGet<TarifCatalog>("/tarifs");
}

export type ClassementRequest = {
  document: string;
  name: string;
  univers?: string;
  supplier?: string;
};

export async function classer(
  payload: ClassementRequest,
): Promise<{ success: boolean; message: string }> {
  return apiPost<{ success: boolean; message: string }>(
    "/tarifs/classer",
    payload,
  );
}

export async function oublier(
  payload: { document: string; name: string },
): Promise<{ success: boolean; message: string }> {
  return apiPost<{ success: boolean; message: string }>(
    "/tarifs/oublier",
    payload,
  );
}
