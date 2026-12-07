export type SectorSource = {
  name: string;
  url: string;
  lang: string;
  status: string;
  filtered: boolean;
};

export type Sector = {
  key: string;
  label: string;
  description: string;
  source_count: number;
  sources: SectorSource[];
};

export type SectorCatalog = {
  catalog: Sector[];
  selected: string[];
  show_all: boolean;
  note: string;
};

export type SectorSelection = {
  success: boolean;
  selected: string[];
  ignored: string[];
  source_count: number;
  message: string;
};

export type WatchModeOption = {
  key: string;
  label: string;
  description: string;
};

export type WatchMode = {
  show_all: boolean;
  modes: WatchModeOption[];
};

export type ModeResult = {
  success: boolean;
  show_all: boolean;
  message: string;
};
