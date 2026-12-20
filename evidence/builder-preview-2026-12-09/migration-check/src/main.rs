#[allow(dead_code)]
#[path = "../../../../OS-BUILDER/src-tauri/src/storage/mod.rs"]
mod current;
#[allow(dead_code)]
#[path = "../../before/OS-BUILDER/src-tauri/src/storage/mod.rs"]
mod previous;

use rusqlite::{types::Value, Connection, OpenFlags};
use std::path::{Path, PathBuf};

fn rows(connection: &Connection) -> Vec<(String, Vec<Vec<Value>>)> {
    let mut statement = connection.prepare(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).unwrap();
    let names = statement.query_map([], |r| r.get::<_, String>(0)).unwrap()
        .collect::<rusqlite::Result<Vec<_>>>().unwrap();
    names.into_iter().map(|name| {
        let mut query = connection.prepare(&format!("SELECT * FROM \"{}\" ORDER BY rowid", name.replace('"', "\"\""))).unwrap();
        let columns = query.column_count();
        let data = query.query_map([], |r| (0..columns).map(|i| r.get::<_, Value>(i)).collect::<rusqlite::Result<Vec<_>>>())
            .unwrap().collect::<rusqlite::Result<Vec<_>>>().unwrap();
        (name, data)
    }).collect()
}

fn open_readonly(path: &Path) -> Connection {
    Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY).unwrap()
}

fn main() {
    let stage = PathBuf::from(env!("CARGO_MANIFEST_DIR")).parent().unwrap().canonicalize().unwrap();
    let private = stage.join("migration-copies");
    assert!(private.is_dir());
    let original = private.join("original/metadata.sqlite3");
    let reference = open_readonly(&original);
    let expected = rows(&reference);
    let old_version: i64 = reference.query_row("PRAGMA user_version", [], |r| r.get(0)).unwrap();
    assert_eq!(old_version, 2, "This return check expects the observed v2 database");
    drop(reference);
    let target = private.join("new-version");
    let state = current::AppState::open(target.clone()).unwrap();
    {
        let connection = state.connection.lock().unwrap();
        assert_eq!(rows(&connection), expected);
        assert_eq!(connection.query_row("PRAGMA integrity_check", [], |r| r.get::<_, String>(0)).unwrap(), "ok");
        assert_eq!(connection.query_row("PRAGMA user_version", [], |r| r.get::<_, i64>(0)).unwrap(), 2);
    }
    drop(state);
    let reopened = current::AppState::open(target.clone()).unwrap();
    assert_eq!(rows(&reopened.connection.lock().unwrap()), expected);
    drop(reopened);
    println!("PASS current AppState opens/reopens an observed v2 data copy; all {} tables/{} rows preserved; integrity_check=ok", expected.len(), expected.iter().map(|(_, r)| r.len()).sum::<usize>());
    let returned = private.join("returned-to-previous");
    assert!(!returned.exists());
    std::fs::create_dir(&returned).unwrap();
    std::fs::copy(target.join("metadata.sqlite3"), returned.join("metadata.sqlite3")).unwrap();
    let old_state = previous::AppState::open(returned).unwrap();
    assert_eq!(rows(&old_state.connection.lock().unwrap()), expected);
    drop(old_state);
    println!("PASS previous storage code reopens returned private copy with identical rows; not old-package GUI qualification");
}
