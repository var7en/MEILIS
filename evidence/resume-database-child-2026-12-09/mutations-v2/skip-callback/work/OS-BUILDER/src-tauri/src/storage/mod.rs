use std::fs;
use std::path::PathBuf;
use std::sync::Mutex;

use rusqlite::{params, Connection, Transaction};

#[cfg(test)]
mod tests;

pub struct AppState {
    pub connection: Mutex<Connection>,
    pub app_data_dir: PathBuf,
}

impl AppState {
    pub fn open(app_data_dir: PathBuf) -> Result<Self, String> {
        fs::create_dir_all(&app_data_dir)
            .map_err(|error| format!("Could not prepare local app data directory: {error}"))?;
        let app_data_dir = fs::canonicalize(&app_data_dir)
            .map_err(|error| format!("Could not verify local app data directory: {error}"))?;
        ensure_managed_projects_dir(&app_data_dir.join("projects"))?;

        let database_path = app_data_dir.join("metadata.sqlite3");
        match fs::symlink_metadata(&database_path) {
            Ok(metadata) if metadata.file_type().is_symlink() || !metadata.is_file() => {
                return Err("Refusing to open a non-regular SQLite database path.".to_owned());
            }
            Ok(_) => {}
            Err(error) if error.kind() == std::io::ErrorKind::NotFound => {}
            Err(error) => return Err(format!("Could not inspect SQLite database path: {error}")),
        }
        let connection = Connection::open(&database_path)
            .map_err(|error| format!("Could not open local SQLite database: {error}"))?;
        connection
            .busy_timeout(std::time::Duration::from_secs(5))
            .map_err(|error| format!("Could not configure SQLite: {error}"))?;
        initialize_schema(&connection)?;

        Ok(Self {
            connection: Mutex::new(connection),
            app_data_dir,
        })
    }

    pub fn projects_dir(&self) -> PathBuf {
        self.app_data_dir.join("projects")
    }
}

pub fn ensure_managed_projects_dir(path: &std::path::Path) -> Result<PathBuf, String> {
    match fs::symlink_metadata(path) {
        Ok(metadata) if metadata.file_type().is_symlink() || !metadata.is_dir() => {
            return Err("Managed projects path must be a real directory, not a symlink.".to_owned());
        }
        Ok(_) => {}
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            fs::create_dir(path)
                .map_err(|error| format!("Could not create managed projects directory: {error}"))?;
        }
        Err(error) => return Err(format!("Could not inspect managed projects directory: {error}")),
    }
    fs::canonicalize(path)
        .map_err(|error| format!("Could not verify managed projects directory: {error}"))
}

pub fn initialize_schema(connection: &Connection) -> Result<(), String> {
    let version: i64 = connection
        .query_row("PRAGMA user_version", [], |row| row.get(0))
        .map_err(|error| format!("Could not read local database schema version: {error}"))?;
    if !(0..=2).contains(&version) {
        return Err(format!("Unsupported local database schema version {version}; no migration was attempted."));
    }
    connection
        .execute_batch("PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL;")
        .map_err(|error| format!("Could not configure local database: {error}"))?;
    let transaction = connection.unchecked_transaction()
        .map_err(|error| format!("Could not begin local database migration: {error}"))?;
    transaction
        .execute_batch(
            "CREATE TABLE IF NOT EXISTS projects (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 description TEXT NOT NULL DEFAULT '',
                 target_kind TEXT NOT NULL,
                 project_dir TEXT NOT NULL,
                 created_at INTEGER NOT NULL,
                 updated_at INTEGER NOT NULL
             );
             CREATE INDEX IF NOT EXISTS idx_projects_updated
                 ON projects(updated_at DESC);
             CREATE TABLE IF NOT EXISTS settings (
                 key TEXT PRIMARY KEY,
                 value TEXT NOT NULL
             );
             CREATE TABLE IF NOT EXISTS operations (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 action TEXT NOT NULL,
                 details TEXT NOT NULL,
                 occurred_at INTEGER NOT NULL
             );
             CREATE INDEX IF NOT EXISTS idx_operations_time
                 ON operations(occurred_at DESC);
             CREATE TABLE IF NOT EXISTS repositories (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 kind TEXT NOT NULL,
                 url TEXT NOT NULL,
                 enabled INTEGER NOT NULL DEFAULT 1
             );
             CREATE TABLE IF NOT EXISTS build_runs (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 project_id INTEGER NOT NULL,
                 status TEXT NOT NULL,
                 created_at INTEGER NOT NULL,
                 FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
             );
             CREATE TABLE IF NOT EXISTS phone_screens (
                 id INTEGER PRIMARY KEY, config TEXT NOT NULL, session TEXT, snapshot TEXT
             );
             CREATE TRIGGER IF NOT EXISTS delete_phone_screen AFTER DELETE ON projects
             BEGIN DELETE FROM phone_screens WHERE id=OLD.id; END;
             PRAGMA user_version = 2;",
        )
        .map_err(|error| format!("Could not initialize local database schema: {error}"))?;
    transaction.commit()
        .map_err(|error| format!("Could not commit local database migration: {error}"))
}

pub fn record_operation(
    transaction: &Transaction<'_>,
    action: &str,
    details: &str,
) -> Result<(), String> {
    transaction
        .execute(
            "INSERT INTO operations(action, details, occurred_at) VALUES (?1, ?2, ?3)",
            params![action, details, now_unix()],
        )
        .map(|_| ())
        .map_err(|error| format!("Could not record local operation: {error}"))
}

pub fn now_unix() -> i64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs() as i64
}
