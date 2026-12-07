import { request } from "./apiClient";

import type {
  TranslateResult,
  TranslateStatus,
} from "../types/translate";

export function getTranslateStatus() {
  return request<TranslateStatus>("/translate/status");
}

export function translateText(
  text: string,
  sourceLang: string,
  targetLang = "fr",
) {
  return request<TranslateResult>("/translate", {
    method: "POST",
    body: JSON.stringify({
      text,
      source_lang: sourceLang,
      target_lang: targetLang,
    }),
  });
}
