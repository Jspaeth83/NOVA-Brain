import { apiGet, apiPost } from "./apiClient";

import type {
  TranslateResult,
  TranslateStatus,
} from "../types/translate";

export function getTranslateStatus() {
  return apiGet<TranslateStatus>("/translate/status");
}

export function translateText(
  text: string,
  sourceLang: string,
  targetLang = "fr",
) {
  return apiPost<TranslateResult>("/translate", {
    text,
    source_lang: sourceLang,
    target_lang: targetLang,
  });
}
