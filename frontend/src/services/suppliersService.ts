import type { Supplier } from "../types/supplier";

export async function getSuppliers(): Promise<Supplier[]> {

    const response =
        await fetch(
            "/suppliers.json"
        );

    return response.json();
}