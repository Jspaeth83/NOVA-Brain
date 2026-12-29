export interface OrderLine {
  reference: string;
  name: string;
  ean: string;
  quantity: number;
  unit: string;
  price: number;
  discount: number;
}

export interface Order {
  number: string;
  kind: string;
  supplier: string;
  client: string;
  lines: OrderLine[];
  note: string;
  status: string;
  created: string;
  proforma_number: string;
  total_ht: number;
  total_vat: number;
  total_ttc: number;
  vat_rate: number;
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
  vat_rate: number | null;
}

export interface OrderPlan {
  orders: Order[];
  count: number;
  folder: string;
  company: CompanyDetails;
}
