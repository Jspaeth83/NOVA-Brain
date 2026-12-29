import { apiGet } from "./apiClient";
import type { ClassifiedDocumentList } from "../types/classifiedDocument";

export function getQuoteDocuments() {
  return apiGet<ClassifiedDocumentList>("/quotes");
}

export function getOrderDocuments() {
  return apiGet<ClassifiedDocumentList>("/orders/documents");
}
