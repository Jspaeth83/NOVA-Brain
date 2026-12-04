export interface WatchSignal {
  rank: number;
  title: string;
  link: string;
  date: string;
  summary: string;
  source: string;
  category: string;
  keywords: string[];
  suppliers: string[];
  houses: string[];
  clients: string[];
  our_business: boolean;
}

export interface WatchResult {
  signals: WatchSignal[];
  total: number;
  our_business: number;
  sources_tested: string[];
  sources_failed: string[];
  errors: string[];
  keywords: string[];
  note: string;
  suppliers_checked?: number;
  houses_checked?: number;
  clients_checked?: number;
}
