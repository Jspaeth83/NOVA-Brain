/*
 * Les catalogues fournisseurs.
 *
 * La route rend les vins deja groupes : fournisseur ->
 * appellation -> mention (AOC, IGP, Vin de France) -> couleur.
 * L'interface n'a donc aucun tri a faire : elle affiche
 * l'ordre qu'elle recoit.
 */

import { apiGet } from "./apiClient";

export type TarifWine = {
  name: string;
  reference: string;
  millesime: string;
  color: string;
  appellation: string;
  particularity: string;
  contenance: string;
  gencode: string;
  price: number | string;
  supplier?: string;
  document: string;
  document_path: string;
  page?: number;
};

export type TarifColor = {
  color: string;
  count: number;
  wines: TarifWine[];
};

export type TarifMention = {
  mention: string;
  count: number;
  colors: TarifColor[];
};

export type TarifAppellation = {
  appellation: string;
  count: number;
  mentions: TarifMention[];
};

export type TarifSupplier = {
  supplier: string;
  count: number;
  documents: Array<{ name: string; path: string }>;
  appellations: TarifAppellation[];
};

export type TarifDocument = {
  name: string;
  path: string;
  supplier: string;
  wines?: number;
  reason?: string;
};

export type TarifCatalog = {
  suppliers: TarifSupplier[];
  wines: number;
  documents: TarifDocument[];
  documents_non_lus: TarifDocument[];
  note: string;
};

export async function getTarifs(): Promise<TarifCatalog> {
  return apiGet<TarifCatalog>("/tarifs");
}
