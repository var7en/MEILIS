mod builders;
mod compatibility;
mod configuration;
mod core;
mod dependency_resolver;
mod desktop;
mod devices;
mod installer;
mod platforms;
mod plugins;
mod project_manager;
mod repositories;
mod security;
mod storage;

use tauri::Manager;

pub fn run() {
    let context = tauri::generate_context!();
    if let Some(action) = std::env::args().nth(1) {
        if matches!(action.as_str(), "--run-meilis" | "--example-virtual" | "--prepare-virtual" | "--check-virtual" | "--open-virtual" | "--open-portrait") {
            match builders::virtual_machine::cli(&action, &context.config().identifier) {
                Ok(result) => println!("{result}"),
                Err(error) => {
                    eprintln!("{error}");
                    std::process::exit(1);
                }
            }
            return;
        }
    }
    tauri::Builder::default()
        .manage(std::sync::Arc::new(builders::virtual_machine::VirtualMachine::default()))
        .setup(|app| {
            let native_menu =
                desktop::native_menu::build(app, &desktop::native_menu::default_labels())?;
            app.set_menu(native_menu)?;
            let app_data_dir = app.path().app_data_dir()?;
            let state = storage::AppState::open(app_data_dir)
                .map_err(std::io::Error::other)?;
            app.manage(state);
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            desktop::commands::get_dashboard,
            desktop::commands::get_capabilities,
            desktop::commands::list_projects,
            desktop::commands::create_project,
            desktop::commands::open_project,
            desktop::commands::update_project,
            desktop::commands::delete_project,
            desktop::commands::get_settings,
            desktop::commands::save_settings,
            desktop::commands::set_native_menu_language,
            desktop::commands::recent_operations,
            desktop::commands::virtual_system,
            builders::phone::mobile,
            builders::phone::load_screen,
            builders::phone::save_screen,
            builders::phone::build_screen,
            builders::phone::preview_changes,
            builders::phone::import_screen,
            builders::phone::icon_gallery,
        ])
        .run(context)
        .expect("ERR_APP_START");
}
