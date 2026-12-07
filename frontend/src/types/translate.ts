export type TranslateStatus = {
  available: boolean;
  engine: string;
  base_url: string;
  model: string;
  models: string[];
  message: string;
};

export type TranslateResult = {
  success: boolean;
  translated?: string;
  original?: string;
  source_lang?: string;
  target_lang?: string;
  model?: string;
  message?: string;
  note?: string;
};
