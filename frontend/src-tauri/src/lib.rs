#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(
            tauri_plugin_dialog::init()
        )
        //
        // Ouverture d'un dossier ou d'un fichier dans
        // l'explorateur du systeme. C'est le seul moyen d'y
        // parvenir depuis l'application : un onglet de navigateur
        // en est incapable, le bac a sable le lui interdit.
        //
        .plugin(
            tauri_plugin_opener::init()
        )
        .plugin(
            tauri_plugin_log::Builder::default()
                .level(log::LevelFilter::Info)
                .build(),
        )
        .run(tauri::generate_context!())
        .expect("error while building tauri application");
}
