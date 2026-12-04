export interface BriefingPriority {
  title: string;
  due: string;
  potential: number;
}

export interface BriefingSegment {
  revenue: number;
  commission: number;
  settled: number;
  pending: number;
  priorities: BriefingPriority[];
  meetings: { title?: string; time?: string; summary?: string }[];
  urgent_mails: { subject?: string; from?: string; date?: string }[];
}

export interface Briefing {
  date: string;
  spoken: string;
  segments: BriefingSegment;
  sources: {
    documents: boolean;
    calendar: boolean;
    mail: boolean;
  };
}
