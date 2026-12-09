/*
 * Les catalogues fournisseurs.
 *
 * La route rend les produits deja groupes, dans l'ordre
 * demande : univers -> fournisseur -> famille -> type. L'interface
 * n'a donc aucun tri a faire : elle affiche l'ordre qu'elle
 * recoit.
 *
 * L'univers est une des cinq familles du logiciel : Bieres,
 * Vins, Spiritueux, Sans alcool, Soft. Un document qui ne se lit
 * pas est range sous "Univers non precise" : l'utilisateur le
 * corrigera par le menu, plutot que de lire un classement
 * invente.
 */

import { apiGet } from "./apiClient";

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

export type TarifCatalog = {
  universes: TarifUnivers[];
  products: number;
  documents: TarifDocument[];
  documents_non_lus: TarifDocument[];
  note: string;
};

export async function getTarifs(): Promise<TarifCatalog> {
  return apiGet<TarifCatalog>("/tarifs");
}
