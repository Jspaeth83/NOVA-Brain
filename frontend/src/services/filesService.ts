/*
 * Ouverture d'un dossier ou d'un fichier dans l'explorateur.
 *
 * TROIS NIVEAUX, du plus riche au plus modeste :
 *
 *   1. Tauri : l'explorateur Windows s'ouvre sur le dossier
 *      demande, avec l'element selectionne. C'est le seul moyen
 *      d'y parvenir ; un onglet de navigateur en est incapable,
 *      c'est le bac a sable qui l'impose.
 *   2. Le presse-papiers : le chemin est copie, l'utilisateur le
 *      colle dans sa barre d'adresse.
 *   3. L'affichage seul : l'interface montre le chemin, sans
 *      promettre une action qu'elle ne peut pas tenir.
 *
 * Aucun de ces niveaux ne ment : si Tauri n'est pas la, NOVA ne
 * fait pas semblant d'ouvrir une fenetre.
 */

export type OpenResult = {
  opened: boolean;
  method: "tauri" | "clipboard" | "none";
  path: string;
  message: string;
};

export function tauriAvailable(): boolean {
  return (
    typeof window !== "undefined" &&
    "__TAURI_INTERNALS__" in window
  );
}

export async function openPath(
  path: string,
): Promise<OpenResult> {
  if (!path) {
    return {
      opened: false,
      method: "none",
      path: "",
      message: "Aucun chemin connu pour cet element.",
    };
  }

  if (tauriAvailable()) {
    try {
      const shell = await import(
        "@tauri-apps/plugin-opener"
      );

      await shell.revealItemInDir(path);

      return {
        opened: true,
        method: "tauri",
        path,
        message: "Ouvert dans l'explorateur.",
      };
    } catch (cause) {
      return {
        opened: false,
        method: "none",
        path,
        message:
          cause instanceof Error
            ? cause.message
            : "Ouverture impossible.",
      };
    }
  }

  try {
    await navigator.clipboard.writeText(path);

    return {
      opened: false,
      method: "clipboard",
      path,
      message:
        "Chemin copie. Collez-le dans votre " +
        "explorateur pour l'ouvrir.",
    };
  } catch {
    return {
      opened: false,
      method: "none",
      path,
      message: path,
    };
  }
}
