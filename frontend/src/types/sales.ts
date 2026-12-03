export interface SalesRank {
  client?: string;
  supplier?: string;
  revenue: number;
  share: number;
}

export interface SupplierDependency {
  supplier: string;
  revenue: number;
  commission: number;
  share: number;
  client_count: number;
  level?: string;
}

export interface SalesOpportunity {
  type: string;
  priority: number;
  title: string;
  detail: string;
  client: string;
  supplier: string;
  revenue: number;
  impact: number;
  growth?: number;
}

export interface SalesRisk {
  type: string;
  severity: string;
  title: string;
  detail: string;
  client?: string;
  supplier?: string;
  revenue: number;
  share: number;
  months_inactive?: number;
}

export interface SalesData {
  transactions: number;
  total_revenue: number;
  total_commission: number;
  commission_rate: number;
  client_count: number;
  supplier_count: number;
  period_count: number;
  top_clients: SalesRank[];
  top_suppliers: SalesRank[];
  supplier_dependency: SupplierDependency[];
  concentration_client: SalesRank[];
  revenue_by_period: Record<string, number>;
  opportunities: SalesOpportunity[];
  risks: SalesRisk[];
  has_dates: boolean;
  reference_period?: string;
}
