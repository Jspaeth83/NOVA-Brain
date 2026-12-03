export interface NavigationView {
  dashboard: "dashboard";
  knowledge: "knowledge";
  offers: "offers";
  imports: "imports";
  suppliers: "suppliers";
}

export type NavigationViewType =
  | "dashboard"
  | "knowledge"
  | "offers"
  | "imports"
  | "suppliers";

export type View = NavigationViewType;
