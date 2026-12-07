/*
 * Ouverture d'un document ou d'un dossier de NOVA.
 *
 * DEUX CHEMINS, ET LE CHOIX EST DELIBERE :
 *
 *   1. le BACKEND, qui tourne sur la machine et sait lancer
 *      Excel, Word ou l'explorateur sur un fichier precis. C'est
 *      le seul moyen d'OUVRIR reellement un document.
 *   2. Tauri, quand il est la, pour reveler un dossier dans
 *      l'explorateur avec l'element selectionne.
 *
 * Le backend est essaye en premier : c'est lui qui tient la
 * promesse "j'ouvre le document". Tauri prend le relais pour le
 * geste different qui consiste a montrer un dossier.
 *
 * Dans un simple onglet de navigateur, sans backend joignable,
 * le chemin est copie et NOVA le dit : il ne fait pas semblant
 * d'ouvrir une fenetre.
 */

export type OpenResult = {
  success: boolean;
  method: "file" | "folder" | "tauri" | "clipboard" | "none";
  path: string;
  message: string;
};

export function tauriAvailable(): boolean {
  return (
    typeof window !== "undefined" &&
    "__TAURI_INTERNALS__" in window
  );
}

async function viaBackend(
  path: string,
  reveal: boolean,
): Promise<OpenResult | null> {
  try {
    const { apiPost } = await import("./apiClient");

    const result = await apiPost<{
      success: boolean;
      method: string;
      path?: string;
      message: string;
    }>("/open", { path, reveal });

    return {
      success: result.success,
      method: result.success
        ? (result.method as OpenResult["method"])
        : "none",
      path: result.path || path,
      message: result.message,
    };
  } catch {
    return null;
  }
}

export async function openPath(
  path: string,
  reveal = false,
): Promise<OpenResult> {
  if (!path) {
    return {
      success: false,
      method: "none",
      path: "",
      message: "Aucun chemin connu pour cet element.",
    };
  }

  const backend = await viaBackend(path, reveal);

  if (backend && backend.success) {
    return backend;
  }

  if (tauriAvailable()) {
    try {
      const shell = await import(
        "@tauri-apps/plugin-opener"
      );

      await shell.revealItemInDir(path);

      return {
        success: true,
        method: "tauri",
        path,
        message: "Ouvert dans l'explorateur.",
      };
    } catch (cause) {
      /*
       * On poursuit vers le presse-papiers : mieux vaut un
       * chemin copie qu'un echec muet.
       */
      void cause;
    }
  }

  if (backend && backend.message) {
    return backend;
  }

  try {
    await navigator.clipboard.writeText(path);

    return {
      success: false,
      method: "clipboard",
      path,
      message:
        "Chemin copie. Collez-le dans votre " +
        "explorateur pour l'ouvrir.",
    };
  } catch {
    return {
      success: false,
      method: "none",
      path,
      message: path,
    };
  }
}
