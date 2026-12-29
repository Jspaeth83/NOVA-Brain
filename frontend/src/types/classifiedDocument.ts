export interface ClassifiedDocument {
  name: string;
  path: string;
  relative_path: string;
  kind: string;
  classification_source: string;
  commercial: boolean;
  tracked: boolean;
  modified_at: number | null;
}

export interface ClassifiedDocumentList {
  documents: ClassifiedDocument[];
  count: number;
}
