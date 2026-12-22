import { useSyncExternalStore } from "react";
import { getLoadingSnapshot, subscribeLoading } from "../services/loadingTracker";
import "./loading-indicator.css";

export default function LoadingIndicator() {
  const { count, message } = useSyncExternalStore(subscribeLoading, getLoadingSnapshot);
  if (count === 0) return null;
  return (
    <div className="nova-activity" role="status" aria-live="polite" aria-atomic="true">
      <span className="nova-activity-orbit" aria-hidden="true" />
      <span className="nova-activity-text">{message || "Traitement en cours"}</span>
      {count > 1 && <span className="nova-activity-count">{count}</span>}
    </div>
  );
}