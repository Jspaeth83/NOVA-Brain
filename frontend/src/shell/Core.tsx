import type { NavigationView } from "../types/navigation";

type Props = {
  view: NavigationView;
  documents: number;
  ready: boolean;
  busy?: boolean;
  message?: string;
};

/** Reserved for compatibility; the visible status is now rendered by Rail. */
export default function Core(_props: Props) {
  return null;
}
