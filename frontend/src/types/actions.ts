export interface ActionItem {
  rank: number;
  kind: string;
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
}

export interface ActionWeek {
  label: string;
  actions: ActionItem[];
  count: number;
}

export interface ActionPlan {
  week: ActionWeek;
  all_actions: ActionItem[];
  total_actions: number;
  priority_count: number;
  estimated_potential: number;
  kind_counts: Record<string, number>;
  reference_period?: string;
  has_dates?: boolean;
  aliases_declared?: number;
  merged?: { alias: string; canonical: string }[];
  pending_merges?: {
    alias: string;
    canonical: string;
    ratio: number;
  }[];
  portfolio_declared?: boolean;
}
