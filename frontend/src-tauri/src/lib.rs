/*
 * NOVA - application de bureau.
 *
 * VERSION MINIMALE, VOLONTAIREMENT :
 *
 * le lancement automatique du backend a ete retire. Il reposait
 * sur trois appels que je n'ai pas pu compiler (transmission de
 * variable d'environnement a un sidecar, lecture d'etat dans
 * setup, import local de trait). Tant qu'ils ne sont pas valides
 * par une compilation reelle, ils font echouer la construction de
 * l'application entiere.
 *
 * Ce fichier porte donc uniquement ce qui est verifie :
 *
 *   - dialog : la boite de dialogue du systeme, qui donne acces
 *     aux chemins de fichiers et de dossiers ;
 *   - opener : l'ouverture d'un dossier dans l'explorateur, ce
 *     qu'un onglet de navigateur ne sait pas faire ;
 *   - log : la trace des evenements, pour diagnostiquer.
 *
 * LE BACKEND, EN ATTENDANT : il se lance a la main, comme
 * aujourd'hui (npm run dev). Le backend gele est deja fabrique et
 * range dans src-tauri/binaries/ : il sera branche dans un second
 * temps, une fois cette compilation validee.
 */

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .plugin(
            tauri_plugin_log::Builder::default()
                .level(log::LevelFilter::Info)
                .build(),
        )
        .run(tauri::generate_context!())
        .expect("error while building tauri application");
}
