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
  note: string;
};

export type SectorSelection = {
  success: boolean;
  selected: string[];
  ignored: string[];
  source_count: number;
  message: string;
};
