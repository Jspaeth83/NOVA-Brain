/*
 * Retire lors du nettoyage du 2026-12-07.
 *
 * Supplier ne portait que quatre compteurs, sans les montants.
 * SuppliersView utilise SupplierRecord, plus complet (revenu,
 * commission, part du CA). Ce type etait un sous-ensemble
 * jamais importe.
 */
