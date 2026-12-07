import type { OrderPlan } from "../types/orders";
import { apiGet, apiPost } from "./apiClient";

export function getOrders() {
  return apiGet<OrderPlan>("/orders");
}

export function createOrder(payload: {
  supplier: string;
  client: string;
  note: string;
  lines: OrderLinePayload[];
}) {
  return apiPost<{ success: boolean; message: string }>(
    "/orders",
    payload,
  );
}

export function makeProforma(number: string) {
  return apiPost<{ success: boolean; message: string }>(
    `/orders/${number}/proforma`,
    {},
  );
}

export function exportOrder(
  number: string,
  folder = "",
  filename = "",
) {
  return apiPost<{
    success: boolean;
    path: string;
    folder: string;
    message: string;
  }>(`/orders/${number}/export`, {
    folder,
    filename,
  });
}

export function getTemplate(
  kind: string,
  folder = "",
) {
  return apiPost<{
    success: boolean;
    path: string;
    message: string;
  }>("/orders/template", { kind, folder });
}

export function getCompany() {
  return apiGet<CompanyDetails>("/orders/company");
}

export function saveCompany(values: CompanyDetails) {
  return apiPost<{
    success: boolean;
    company: CompanyDetails;
    message: string;
  }>("/orders/company", values);
}

export interface OrderLinePayload {
  reference: string;
  name: string;
  ean: string;
  quantity: number;
  unit: string;
  price: number;
  discount: number;
}

export interface CompanyDetails {
  name: string;
  address: string;
  postal: string;
  city: string;
  email: string;
  phone: string;
  siret: string;
  vat: string;
}
