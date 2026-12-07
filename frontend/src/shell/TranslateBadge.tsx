import { useEffect, useState } from "react";

import { getTranslateStatus } from "../services/translateService";

import type { TranslateStatus } from "../types/translate";

function TranslateBadge() {
  const [status, setStatus] =
    useState<TranslateStatus | null>(null);

  useEffect(() => {
    let active = true;

    getTranslateStatus()
      .then((value) => {
        if (active) {
          setStatus(value);
        }
      })
      .catch(() => {
        if (active) {
          setStatus(null);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  if (!status) {
    return null;
  }

  return (
    <span
      className={
        status.available
          ? "nova-state is-live"
          : "nova-state"
      }
      title={
        status.available
          ? `Traduction locale via ${status.model}`
          : status.message
      }
    >
      <span className="nova-state-dot" />

      {status.available
        ? "traduction locale"
        : "traduction indisponible"}
    </span>
  );
}

export default TranslateBadge;
