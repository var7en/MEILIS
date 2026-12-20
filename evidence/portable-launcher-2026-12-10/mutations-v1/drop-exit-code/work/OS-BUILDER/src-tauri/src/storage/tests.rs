use super::*;

fn schema(connection: &Connection) -> Vec<(String, String, String)> {
    let mut statement = connection.prepare(
        "SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY type, name"
    ).unwrap();
    statement.query_map([], |row| Ok((row.get(0)?, row.get(1)?, row.get(2)?)))
        .unwrap().collect::<rusqlite::Result<Vec<_>>>().unwrap()
}

fn version(connection: &Connection) -> i64 {
    connection.query_row("PRAGMA user_version", [], |row| row.get(0)).unwrap()
}

#[test]
fn migration_preserves_legacy_records_and_is_idempotent() {
    for old_version in 0..=2 {
        let connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        connection.execute_batch(
            "INSERT INTO projects VALUES(7, 'Старый проект', 'keep', 'virtual', '7', 10, 20);
             INSERT INTO settings VALUES('theme', 'dark');
             INSERT INTO operations VALUES(8, 'keep', 'history', 30);
             INSERT INTO repositories VALUES(9, 'source', 'local', 'file:///copy', 0);
             INSERT INTO build_runs VALUES(10, 7, 'success', 40);
             INSERT INTO phone_screens VALUES(7, '{\"keep\":true}', 'session', 'snapshot');"
        ).unwrap();
        if old_version < 2 {
            connection.execute_batch(
                "DROP TRIGGER delete_phone_screen; DROP TABLE phone_screens;"
            ).unwrap();
        }
        connection.pragma_update(None, "user_version", old_version).unwrap();
        initialize_schema(&connection).unwrap();
        assert_eq!(version(&connection), 2);
        assert_eq!(connection.query_row("SELECT name FROM projects WHERE id=7", [], |r| r.get::<_, String>(0)).unwrap(), "Старый проект");
        for table in ["settings", "operations", "repositories", "build_runs"] {
            assert_eq!(connection.query_row(&format!("SELECT count(*) FROM {table}"), [], |r| r.get::<_, i64>(0)).unwrap(), 1);
        }
        let expected_screens = if old_version == 2 { 1 } else { 0 };
        assert_eq!(connection.query_row("SELECT count(*) FROM phone_screens", [], |r| r.get::<_, i64>(0)).unwrap(), expected_screens);
        let migrated = schema(&connection);
        initialize_schema(&connection).unwrap();
        assert_eq!(schema(&connection), migrated);
        connection.execute("DELETE FROM projects WHERE id=7", []).unwrap();
        assert_eq!(connection.query_row("SELECT count(*) FROM build_runs", [], |r| r.get::<_, i64>(0)).unwrap(), 0);
        assert_eq!(connection.query_row("SELECT count(*) FROM phone_screens", [], |r| r.get::<_, i64>(0)).unwrap(), 0);
    }
}

#[test]
fn failed_migration_rolls_back_schema_and_version() {
    let connection = Connection::open_in_memory().unwrap();
    connection.execute_batch(
        "CREATE TABLE operations(id INTEGER PRIMARY KEY, preserved TEXT);
         INSERT INTO operations VALUES(1, 'untouched');
         PRAGMA user_version=1;"
    ).unwrap();
    let before = schema(&connection);
    assert!(initialize_schema(&connection).is_err());
    assert_eq!(schema(&connection), before);
    assert_eq!(version(&connection), 1);
    assert!(connection.is_autocommit());
    assert_eq!(connection.query_row("SELECT preserved FROM operations", [], |r| r.get::<_, String>(0)).unwrap(), "untouched");
}

#[test]
fn future_schema_is_rejected_without_writing_database() {
    let path = std::env::temp_dir().join(format!("meilis-future-schema-{}-{}", std::process::id(), now_unix()));
    fs::create_dir(&path).unwrap();
    let database = path.join("metadata.sqlite3");
    let connection = Connection::open(&database).unwrap();
    connection.execute_batch(
        "CREATE TABLE future_data(value TEXT); INSERT INTO future_data VALUES('preserved'); PRAGMA user_version=3;"
    ).unwrap();
    drop(connection);
    let before = fs::read(&database).unwrap();
    let connection = Connection::open(&database).unwrap();
    let error = initialize_schema(&connection).unwrap_err();
    assert!(error.contains("Unsupported local database schema version 3"));
    assert_eq!(version(&connection), 3);
    drop(connection);
    assert_eq!(fs::read(&database).unwrap(), before);
    assert!(!path.join("metadata.sqlite3-wal").exists());
    assert!(!path.join("metadata.sqlite3-shm").exists());
    fs::remove_dir_all(path).unwrap();
}
