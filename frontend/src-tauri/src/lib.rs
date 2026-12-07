use std::sync::Mutex;

use tauri::{Emitter, Manager};
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::process::CommandEvent;
use tauri_plugin_shell::ShellExt;

/*
 * NOVA - application de bureau.
 *
 * LE BACKEND DEMARRE ET S'ARRETE AVEC L'APPLICATION.
 *
 * Trois corrections par rapport a la premiere version, validees
 * sur la documentation officielle Tauri 2 :
 *
 *   1. manage() est appele DANS setup(), et non dans la chaine du
 *      builder. L'etat doit exister quand on le lit, sinon
 *      try_state renvoie None.
 *
 *   2. L'import de Emitter est en tete de fichier. Rust n'accepte
 *      pas un use de trait a l'interieur d'une fonction quand
 *      celle-ci est passee comme fermeture.
 *
 *   3. process_group est active sur la commande : Windows cree un
 *      groupe de processus et tue tout le groupe d'un coup. C'est
 *      plus fiable que de compter sur la disparition du parent.
 *
 * Le garde-fou de PID cote Python reste en filet de securite,
 * pour le cas d'un arret brutal qui ne laisserait pas Tauri
 * fermer proprement.
 */

struct BackendState(Mutex<Option<CommandChild>>);

fn start_backend(app: &tauri::AppHandle) {
    let command = match app.shell().sidecar("nova-server") {
        Ok(value) => value,
        Err(error) => {
            println!(
                "[NOVA] Backend non embarque : {}",
                error
            );
            println!(
                "[NOVA] En developpement, lancez-le a la main."
            );
            return;
        }
    };

    let command = command
        .env(
            "NOVA_PARENT_PID",
            std::process::id().to_string(),
        )
        .set_process_group(true);

    match command.spawn() {
        Ok((mut events, child)) => {
            let handle = app.clone();

            tauri::async_runtime::spawn(async move {
                while let Some(event) = events.recv().await {
                    match event {
                        CommandEvent::Stdout(line) => {
                            let text = String::from_utf8_lossy(
                                &line,
                            );

                            print!("{}", text);

                            let _ = handle.emit(
                                "nova-backend",
                                text.trim().to_string(),
                            );
                        }

                        CommandEvent::Stderr(line) => {
                            let text = String::from_utf8_lossy(
                                &line,
                            );

                            eprint!("{}", text);
                        }

                        _ => {}
                    }
                }
            });

            if let Some(state) =
                app.try_state::<BackendState>()
            {
                if let Ok(mut slot) = state.0.lock() {
                    *slot = Some(child);
                }
            }

            println!("[NOVA] Backend demarre.");
        }

        Err(error) => {
            println!(
                "[NOVA] Demarrage du backend impossible : {}",
                error
            );
        }
    }
}

fn stop_backend(app: &tauri::AppHandle) {
    if let Some(state) = app.try_state::<BackendState>() {
        if let Ok(mut slot) = state.0.lock() {
            if let Some(child) = slot.take() {
                let _ = child.kill();

                println!("[NOVA] Backend arrete.");
            }
        }
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_shell::init())
        .plugin(
            tauri_plugin_log::Builder::default()
                .level(log::LevelFilter::Info)
                .build(),
        )
        .setup(|app| {
            app.manage(BackendState(Mutex::new(None)));

            start_backend(&app.handle());

            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                stop_backend(&window.app_handle());
            }
        })
        .run(tauri::generate_context!())
        .expect("error while building tauri application");
}
