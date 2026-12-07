export interface ActionSource {
  title: string;
  media: string;
  date: string;
  url: string;
  lang: string;
  translatable: boolean;
  evidence: string;
}

export interface ActionItem {
  rank: number;
  kind: string;
  origin: string;
  target: string;
  target_type: string;
  title: string;
  why: string;
  gesture: string;
  argument: string;
  potential: number;
  priority: string;
  due: string;
  due_label: string;
  score: number;
  sources: ActionSource[];
  has_sources: boolean;
}

export interface ActionWeek {
  label: string;
  actions: ActionItem[];
  count: number;
}

export interface ArbitratedItem {
  type?: string;
  title?: string;
  reason?: string;
}

export interface ActionPlan {
  week: ActionWeek;
  all_actions: ActionItem[];
  total_actions: number;
  priority_count: number;
  estimated_potential: number;
  kind_counts: Record<string, number>;
  origin_counts?: Record<string, number>;
  reference_period?: string;
  has_dates?: boolean;
  timeline_axis?: string;
  arbitrated?: ArbitratedItem[];
  suppliers_without_history?: {
    supplier: string;
    months: number;
  }[];
  signals_used?: number;
  sources_failed?: string[];
  aliases_declared?: number;
  merged?: { alias: string; canonical: string }[];
  pending_merges?: {
    alias: string;
    canonical: string;
    ratio: number;
  }[];
  portfolio_declared?: boolean;
  vault_path?: string;
}
