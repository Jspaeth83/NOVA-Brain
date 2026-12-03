export interface ExecutiveSummary {
  clients: number;
  suppliers: number;
  opportunities: number;
  revenue: number;
  commission: number;
}

export interface PriorityAction {
  client: string;
  priority: string;
  title: string;
  reason: string;
  impact: number;
}

export interface MarketSignal {
  title: string;
  impact?: string;
  importance?: string;
  period?: number;
}

export interface MarketOpportunity {
  title: string;
  reason: string;
}

export interface WeatherSignal {
  title: string;
  impact: string;
  importance: string;
}

export interface CompetitiveSignal {
  title: string;
  impact: string;
  importance: string;
}

export interface Recommendation {
  priority: number;
  title: string;
  reason: string;
  confidence: number;
  impact: number;
}

export interface HomeStartupStep {
  step: number;
  title: string;
}

export interface HomeStartup {
  mode: string;
  title: string;
  message: string;
  assistant_message: string;
  steps: HomeStartupStep[];
}

export interface HomeRankRow {
  client?: string;
  supplier?: string;
  revenue: number;
  share: number;
}

export interface HomeDependencyRow {
  supplier: string;
  revenue: number;
  commission: number;
  share: number;
  client_count: number;
  level?: string;
}

export interface HomeOpportunity {
  type: string;
  priority?: number;
  title: string;
  detail: string;
  impact: number;
  revenue: number;
  client?: string;
  supplier?: string;
  growth?: number;
}

export interface HomeRisk {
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

export interface HomeAlert {
  level: string;
  title: string;
  message: string;
}

export interface HomePriority {
  title: string;
  message: string;
  impact: number;
  source: string;
}

export interface HomeSummary {
  title: string;
  message: string;
  metrics: Record<string, number>;
  top_clients?: HomeRankRow[];
  top_suppliers?: HomeRankRow[];
}

export interface HomeForecast {
  revenue: number;
  commission: number;
  by_period: Record<string, number>;
  periods_available: boolean;
  message: string;
}

export interface HomeInsight {
  headline: string;
  transactions: number;
  opportunities: number;
  risks: number;
  revenue: number;
  commission: number;
  insights: string[];
  health_score: number;
}

export interface HomeSales {
  transactions: number;
  total_revenue: number;
  total_commission: number;
  commission_rate: number;
  client_count: number;
  supplier_count: number;
  period_count: number;
  top_clients: HomeRankRow[];
  top_suppliers: HomeRankRow[];
  supplier_dependency: HomeDependencyRow[];
  concentration_client: HomeRankRow[];
  revenue_by_period: Record<string, number>;
  opportunities: HomeOpportunity[];
  risks: HomeRisk[];
  has_dates: boolean;
  reference_period?: string;
}

export interface HomeData {
  startup: HomeStartup;
  greeting: { greeting: string; date: string };
  summary: HomeSummary;
  priority: HomePriority;
  alerts: HomeAlert[];
  opportunities: HomeOpportunity[];
  focus: { title: string; reason: string; impact: number }[];
  forecast: HomeForecast;
  insight: HomeInsight;
  sales: HomeSales;
  message: { title: string; message: string };
}

export interface BrainAnalysis {
  priorite_1: PriorityAction | null;
  actions_semaine: PriorityAction[];
  clients_risque: unknown[];
  clients_potentiel: unknown[];
  market_signals: MarketSignal[];
  market_opportunities: MarketOpportunity[];
  seasonality_signals: MarketSignal[];
  weather_signals: WeatherSignal[];
  competitive_signals: CompetitiveSignal[];
  recommendations: Recommendation[];
  home?: HomeData;
  resume_executif: ExecutiveSummary;
}
