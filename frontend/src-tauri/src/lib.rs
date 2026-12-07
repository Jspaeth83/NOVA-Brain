use std::sync::Mutex;

use tauri::Manager;
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::ShellExt;

/*
 * Lancement du backend avec l'application.
 *
 * PRINCIPE : le backend ne se lance plus a la main dans un
 * terminal. L'application le demarre, en garde la reference, et
 * l'arrete quand on ferme la fenetre. L'utilisateur n'a qu'une
 * chose a faire : ouvrir NOVA.
 *
 * GARDE-FOU : le PID de l'application est transmis au backend
 * (NOVA_PARENT_PID). Le backend le surveille et s'arrete de
 * lui-meme si l'application disparait — y compris en cas de
 * fermeture brutale, ou le processus tue ne serait que le
 * lanceur et non le serveur.
 *
 * EN DEVELOPPEMENT : si le binaire gele n'existe pas encore, on
 * ne fait rien et le backend lance a la main continue de servir.
 * Le mode developpement n'est donc pas casse.
 */

struct BackendState(Mutex<Option<CommandChild>>);

fn start_backend(app: &tauri::AppHandle) {
    let command = match app.shell().sidecar("nova-server") {
        Ok(value) => value,
        Err(error) => {
            println!(
                "[NOVA] Backend non embarque ({}). "
                "Lancez-le a la main en developpement.",
                error
            );
            return;
        }
    };

    let command = command.env(
        "NOVA_PARENT_PID",
        std::process::id().to_string(),
    );

    match command.spawn() {
        Ok((mut events, child)) => {
            let handle = app.clone();

            tauri::async_runtime::spawn(async move {
                use tauri_plugin_shell::process::CommandEvent;

                while let Some(event) = events.recv().await {
                    if let CommandEvent::Stdout(line) = event {
                        let text = String::from_utf8_lossy(&line);

                        print!("{}", text);

                        let _ = handle.emit(
                            "nova-backend",
                            text.trim().to_string(),
                        );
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
        //
        // Ouverture d'un dossier dans l'explorateur du systeme.
        // Un onglet de navigateur en est incapable.
        //
        .plugin(tauri_plugin_opener::init())
        //
        // Lancement du backend embarque.
        //
        .plugin(tauri_plugin_shell::init())
        .plugin(
            tauri_plugin_log::Builder::default()
                .level(log::LevelFilter::Info)
                .build(),
        )
        .manage(BackendState(Mutex::new(None)))
        .setup(|app| {
            use tauri::Emitter;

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
