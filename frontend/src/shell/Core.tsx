import { useEffect, useState } from "react";

import type { NavigationView } from "../types/navigation";

const RING_COUNT = 3;

function Core({
  view,
  documents,
  ready,
}: {
  view: NavigationView;
  documents: number;
  ready: boolean;
}) {
  const [pulse, setPulse] = useState(0);

  useEffect(() => {
    const timer = window.setInterval(() => {
      setPulse((value) => (value + 1) % 360);
    }, 4000);

    return () => {
      window.clearInterval(timer);
    };
  }, []);

  const activity =
    documents > 0 ? Math.min(documents, 60) : 6;

  return (
    <div
      className={
        ready ? "nova-core is-ready" : "nova-core"
      }
      data-view={view}
    >
      <div className="nova-core-glow" />

      {Array.from({ length: RING_COUNT }).map(
        (_, index) => (
          <span
            key={index}
            className="nova-core-ring"
            style={{
              transform: `rotate(${
                pulse * (index % 2 === 0 ? 0.12 : -0.09)
              }deg)`,
              opacity: 0.16 + index * 0.14,
            }}
          />
        ),
      )}

      <span className="nova-core-nucleus" />

      <div className="nova-core-metrics">
        <span className="nova-core-value">
          {documents}
        </span>

        <span className="nova-core-unit">
          {documents > 1 ? "documents" : "document"}
        </span>
      </div>

      <div className="nova-core-bars">
        {Array.from({ length: activity }).map(
          (_, index) => (
            <span
              key={index}
              className="nova-core-bar"
              style={{
                height: `${
                  8 + ((index * 7) % 26)
                }%`,
              }}
            />
          ),
        )}
      </div>
    </div>
  );
}

export default Core;
