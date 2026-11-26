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

    period?: string;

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

export interface BossSupplier {

    supplier_name: string;

    score: number;

    strategy: string;

    target_score: number;

    gap_to_target: number;

    potential_revenue: number;

    potential_commission: number;

    growth_actions: string[];

    action_plan: string[];

}

export interface BossDashboard {

    top_suppliers: BossSupplier[];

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

export interface HomeData {

    startup: HomeStartup;

    greeting: any;

    summary: any;

    priority: any;

    alerts: any[];

    opportunities: any[];

    focus: any[];

    forecast: any;

    insight: any;

    message: any;

}

export interface BrainAnalysis {

    priorite_1: PriorityAction;

    actions_semaine: PriorityAction[];

    clients_risque: any[];

    clients_potentiel: any[];

    market_signals: MarketSignal[];

    market_opportunities:
        MarketOpportunity[];

    seasonality_signals:
        MarketSignal[];

    weather_signals:
        WeatherSignal[];

    competitive_signals:
        CompetitiveSignal[];

    recommendations:
        Recommendation[];

    home?: HomeData;

    boss?: BossDashboard;

    resume_executif:
        ExecutiveSummary;

}