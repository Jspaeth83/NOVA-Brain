export interface AccountProvider {
  id: string;
  name: string;
  kind: string;
  configured: boolean;
  connected: boolean;
  state: string;
  how_to: string;
}

export interface MailboxStatus {
  files: number;
  names?: string[];
  usable: boolean;
  message: string;
}

export interface AccountState {
  providers: AccountProvider[];
  mailbox: MailboxStatus;
  note: string;
}

export interface MailMessage {
  from: string;
  to?: string;
  subject: string;
  date: string;
  body?: string;
  scope: string;
  urgent: boolean;
  source?: string;
}

export interface MessagesResult {
  total: number;
  professional: number;
  personal: number;
  unknown: number;
  urgent: MailMessage[];
  messages: MailMessage[];
  errors: string[];
  note: string;
}

export interface Rules {
  domains_pro: string[];
  domains_perso: string[];
  known_pro: string[];
  known_perso: string[];
  urgent_words: string[];
}
