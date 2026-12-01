import type { Supplier } from "../types/supplier";

export async function getSuppliers(): Promise<Supplier[]> {

  const response = await fetch(
    "http://127.0.0.1:8000/suppliers"
  );

  return response.json();

}