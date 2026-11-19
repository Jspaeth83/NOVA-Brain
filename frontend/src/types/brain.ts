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
  impact: string;
  importance?: string;
}

export interface BrainAnalysis {
  priorite_1: PriorityAction;
  actions_semaine: PriorityAction[];
  clients_risque: any[];
  clients_potentiel: any[];

  market_signals: MarketSignal[];

  market_opportunities: {
    title: string;
    reason: string;
  }[];

  resume_executif: ExecutiveSummary;
}