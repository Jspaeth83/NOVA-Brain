export type WorkspaceStorage = {
  root: string;
  documents: string;
  mailbox: string;
  config: string;
  exists: boolean;
  migration: string;
  migration_done: boolean;
  documents_count: number;
};

export type WorkspaceStatus = {
  storage: WorkspaceStorage;
  note: string;
};
