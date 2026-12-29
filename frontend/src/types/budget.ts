export interface BudgetMonth {
  month: number;
  current_revenue: number;
  previous_revenue: number;
  current_commission: number;
  previous_commission: number;
  target_revenue: number | null;
  target_commission: number | null;
}

export interface BudgetEntity {
  name: string;
  revenue: number;
  commission: number;
  orders: number;
  average_order: number;
  share: number;
  previous_revenue: number;
  change: number;
  change_pct: number | null;
  last_order: string;
  suppliers: string[];
  reference_revenue?: number | null;
  target_revenue?: number | null;
  target_commission?: number | null;
}

export interface BudgetSupplierTarget {
  name: string;
  reference_revenue: number | null;
  target_revenue: number | null;
  target_commission: number | null;
}

export interface BudgetDashboard {
  available: boolean;
  message?: string;
  source?: string;
  updated_at?: string;
  as_of?: string;
  period?: {
    actual_year: number;
    comparison_year: number;
    cutoff_month: number;
    target_year: number;
  };
  kpis?: {
    revenue: number;
    commission: number;
    commission_rate: number;
    revenue_change: number;
    revenue_change_pct: number | null;
    commission_change: number;
    commission_change_pct: number | null;
    transaction_count: number;
    target_revenue: number | null;
    target_commission: number | null;
    target_prospecting_revenue: number | null;
    target_prospecting_commission: number | null;
  };
  forecast?: {
    year: number;
    months_elapsed: number;
    linear_revenue: number | null;
    linear_commission: number | null;
    workbook_commission: number | null;
    method: string;
  };
  monthly?: BudgetMonth[];
  suppliers?: BudgetEntity[];
  clients?: BudgetEntity[];
  opportunities?: {
    client: string;
    title: string;
    detail: string;
    revenue_at_risk: number;
    last_order: string;
    source: string;
  }[];
  pipeline?: {
    dated_rows: number;
    revenue: number;
    commission: number;
    has_stages: boolean;
    message: string;
  };
  supplier_targets?: BudgetSupplierTarget[];
  profitability?: {
    cashflow: {
      collected_revenue: number | null;
      social_contributions: number | null;
      training_contribution: number | null;
      professional_expenses: number | null;
      net_income: number | null;
    };
    bank_reconciliation: {
      period: string;
      registered_commissions: number | null;
      bank_transfers: number | null;
      unreconciled: number | null;
    };
  };
  alerts?: {
    title: string;
    detail: string;
    due_date: string;
    level: string;
    source: string;
  }[];
  data_quality?: {
    products_available: boolean;
    opportunity_stages_available: boolean;
    transaction_rows: number;
    message: string;
  };
}
