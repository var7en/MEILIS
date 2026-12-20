use rusqlite::params;
use serde::Serialize;
use tauri::State;

use crate::configuration::{self, AppSettings};
use crate::core::{capability_catalog, CapabilityStatus};
use crate::project_manager::{self, Project, ProjectInput};
use crate::storage::AppState;

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DashboardData {
    pub project_count: usize,
    pub recent_projects: Vec<Project>,
    pub recent_builds: Vec<BuildSummary>,
    pub build_count: i64,
    pub repository_count: Option<usize>,
    pub repository_status_key: String,
    pub connected_devices: Option<usize>,
    pub device_status_key: String,
    pub build_status_key: String,
    pub notifications: Vec<String>,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BuildSummary {
    pub id: i64,
    pub project_id: i64,
    pub status: String,
    pub created_at: i64,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Operation {
    pub id: i64,
    pub action: String,
    pub details: String,
    pub occurred_at: i64,
}

#[tauri::command]
pub fn get_dashboard(state: State<'_, AppState>) -> Result<DashboardData, String> {
    let connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    let projects = project_manager::list(&connection, &state.projects_dir())?;
    let project_count = projects.len();
    let recent_projects = projects.into_iter().take(5).collect();

    let mut statement = connection
        .prepare(
            "SELECT id, project_id, status, created_at FROM build_runs
             ORDER BY created_at DESC LIMIT 5",
        )
        .map_err(|error| format!("Could not read recent builds: {error}"))?;
    let recent_builds = statement
        .query_map([], |row| {
            Ok(BuildSummary {
                id: row.get(0)?,
                project_id: row.get(1)?,
                status: row.get(2)?,
                created_at: row.get(3)?,
            })
        })
        .map_err(|error| format!("Could not query recent builds: {error}"))?
        .collect::<Result<Vec<_>, _>>()
        .map_err(|error| format!("Could not decode recent build: {error}"))?;
    let build_count = connection
        .query_row("SELECT COUNT(*) FROM build_runs", [], |row| row.get(0))
        .map_err(|error| format!("Could not count local build records: {error}"))?;

    Ok(DashboardData {
        project_count,
        recent_projects,
        recent_builds,
        build_count,
        repository_count: None,
        repository_status_key: "dashboard.stat.repositoriesDetail".to_owned(),
        connected_devices: None,
        device_status_key: "dashboard.stat.devicesDetail".to_owned(),
        build_status_key: "dashboard.stat.buildsDetail".to_owned(),
        notifications: vec![
            "dashboard.localStorageReady".to_owned(),
            "dashboard.virtualBuild".to_owned(),
            "dashboard.noDeviceDiscovery".to_owned(),
        ],
    })
}

#[tauri::command]
pub fn get_capabilities() -> Vec<CapabilityStatus> {
    capability_catalog()
}

#[tauri::command]
pub fn list_projects(state: State<'_, AppState>) -> Result<Vec<Project>, String> {
    let connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    project_manager::list(&connection, &state.projects_dir())
}

#[tauri::command]
pub fn create_project(
    state: State<'_, AppState>,
    input: ProjectInput,
) -> Result<Project, String> {
    let mut connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    project_manager::create(&mut connection, &state.projects_dir(), input)
}

#[tauri::command]
pub fn open_project(state: State<'_, AppState>, id: i64) -> Result<Project, String> {
    let mut connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    project_manager::open(&mut connection, &state.projects_dir(), id)
}

#[tauri::command]
pub fn update_project(
    state: State<'_, AppState>,
    id: i64,
    input: ProjectInput,
) -> Result<Project, String> {
    let mut connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    project_manager::update(&mut connection, &state.projects_dir(), id, input)
}

#[tauri::command]
pub fn delete_project(
    state: State<'_, AppState>,
    id: i64,
    confirmed: bool,
) -> Result<(), String> {
    let mut connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    project_manager::delete(&mut connection, &state.projects_dir(), id, confirmed)
}

#[tauri::command]
pub fn get_settings(state: State<'_, AppState>) -> Result<AppSettings, String> {
    let connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    configuration::load(&connection)
}

#[tauri::command]
pub fn save_settings(
    state: State<'_, AppState>,
    settings: AppSettings,
) -> Result<AppSettings, String> {
    let mut connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    configuration::save(&mut connection, settings)
}

#[tauri::command]
pub fn set_native_menu_language(
    app: tauri::AppHandle,
    labels: super::native_menu::NativeMenuLabels,
) -> Result<(), String> {
    let menu = super::native_menu::build(&app, &labels)
        .map_err(|_| "ERR_NATIVE_MENU".to_owned())?;
    app.set_menu(menu)
        .map(|_| ())
        .map_err(|_| "ERR_NATIVE_MENU".to_owned())
}

#[tauri::command]
pub fn recent_operations(
    state: State<'_, AppState>,
    limit: Option<u32>,
) -> Result<Vec<Operation>, String> {
    let connection = state
        .connection
        .lock()
        .map_err(|_| "Local database lock is unavailable.".to_owned())?;
    let limit = limit.unwrap_or(20).clamp(1, 100) as i64;
    let mut statement = connection
        .prepare(
            "SELECT id, action, details, occurred_at FROM operations
             ORDER BY occurred_at DESC, id DESC LIMIT ?1",
        )
        .map_err(|error| format!("Could not read local operations: {error}"))?;
    let rows = statement
        .query_map(params![limit], |row| {
            Ok(Operation {
                id: row.get(0)?,
                action: row.get(1)?,
                details: row.get(2)?,
                occurred_at: row.get(3)?,
            })
        })
        .map_err(|error| format!("Could not query local operations: {error}"))?;
    rows.collect::<Result<Vec<_>, _>>()
        .map_err(|error| format!("Could not decode local operation: {error}"))
}

#[tauri::command]
pub async fn virtual_system(
    app: tauri::AppHandle,
    machine: State<'_, std::sync::Arc<crate::builders::virtual_machine::VirtualMachine>>,
    action: String,
) -> Result<serde_json::Value, String> {
    use crate::builders::virtual_machine::Viewport;
    use tauri::Manager;
    let directory = app.path().app_data_dir().map_err(|error| error.to_string())?;
    let machine = std::sync::Arc::clone(machine.inner());
    tauri::async_runtime::spawn_blocking(move || match action.as_str() {
        "inspect" => machine.inspect(&directory),
        "prepare" => machine.prepare(&directory),
        "launch" => machine.launch(&directory, Viewport::Desktop),
        "launch-portrait" => machine.launch(&directory, Viewport::Portrait),
        _ => Err("Unknown virtual workflow action.".to_owned()),
    })
    .await
    .map_err(|error| error.to_string())?
}
