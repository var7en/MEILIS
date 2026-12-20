use super::{create, get, open, update, ProjectInput};
use crate::storage::initialize_schema;
use rusqlite::{types::Value, Connection};
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT: AtomicU64 = AtomicU64::new(0);
struct Fixture { root: PathBuf, db: Connection, id: i64 }
impl Fixture {
    fn new() -> Self {
        let root = std::env::temp_dir().join(format!("meilis-update-order-{}-{}", std::process::id(), NEXT.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("projects")).unwrap();
        let mut db = Connection::open_in_memory().unwrap();
        initialize_schema(&db).unwrap();
        let project = create(&mut db, &root.join("projects"), input("Original")).unwrap();
        create(&mut db, &root.join("projects"), input("Other")).unwrap();
        db.execute("INSERT INTO phone_screens(id, config) VALUES (?1, 'keep-screen')", [project.id]).unwrap();
        db.execute("INSERT INTO build_runs(project_id, status, created_at) VALUES (?1, 'keep-build', 1)", [project.id]).unwrap();
        fs::write(PathBuf::from(&project.project_dir).join("keep.bin"), [0, 255, 10, 13]).unwrap();
        Self { root, db, id: project.id }
    }
    fn dir(&self) -> PathBuf { self.root.join("projects").join(self.id.to_string()) }
    fn update(&mut self) -> Result<super::Project, String> { update(&mut self.db, &self.root.join("projects"), self.id, input("Renamed")) }
    fn refuses(&mut self, message: &str) {
        let disk = tree(&self.root); let rows = database(&self.db);
        let error = self.update().expect_err("SQLite rejection must be returned");
        assert!(error.contains(message), "unexpected error: {error}");
        assert_eq!(tree(&self.root), disk, "rejected update changed project files");
        assert_eq!(database(&self.db), rows, "rejected update changed logical database");
        assert_eq!(self.db.query_row("PRAGMA integrity_check", [], |r| r.get::<_, String>(0)).unwrap(), "ok");
    }
}
impl Drop for Fixture { fn drop(&mut self) { fs::remove_dir_all(&self.root).unwrap(); } }
fn input(name: &str) -> ProjectInput { ProjectInput { name: name.into(), description: "line\nРусский \\\" text".into(), target_kind: "mobile".into() } }
fn tree(root: &Path) -> Vec<(PathBuf, String, Vec<u8>)> {
    fn visit(root: &Path, dir: &Path, output: &mut Vec<(PathBuf, String, Vec<u8>)>) {
        let mut paths: Vec<_> = fs::read_dir(dir).unwrap().map(|e| e.unwrap().path()).collect(); paths.sort();
        for path in paths {
            let meta = fs::symlink_metadata(&path).unwrap();
            let (kind, bytes) = if meta.file_type().is_symlink() { ("link", fs::read_link(&path).unwrap().to_string_lossy().as_bytes().to_vec()) }
                else if meta.is_dir() { ("dir", vec![]) } else { ("file", fs::read(&path).unwrap()) };
            output.push((path.strip_prefix(root).unwrap().into(), kind.into(), bytes));
            if kind == "dir" { visit(root, &path, output); }
        }
    }
    let mut result = vec![]; visit(root, root, &mut result); result
}
fn database(db: &Connection) -> Vec<(String, Vec<Vec<Value>>)> {
    let mut output: Vec<_> = ["sqlite_schema", "sqlite_sequence", "projects", "operations", "phone_screens", "build_runs", "settings", "repositories"].into_iter().map(|table| {
        let mut query = db.prepare(&format!("SELECT * FROM {table} ORDER BY rowid")).unwrap();
        let count = query.column_count();
        let rows = query.query_map([], |row| (0..count).map(|i| row.get(i)).collect::<Result<Vec<Value>, _>>()).unwrap().collect::<Result<Vec<_>, _>>().unwrap();
        (table.into(), rows)
    }).collect();
    output.push(("user_version".into(), vec![vec![Value::Integer(db.query_row("PRAGMA user_version", [], |r| r.get(0)).unwrap())]])); output
}

#[test]
fn active_transaction_preserves_files() {
    let mut f = Fixture::new(); f.db.execute_batch("BEGIN").unwrap();
    f.refuses("Could not start project-update transaction");
    assert!(!f.db.is_autocommit()); f.db.execute_batch("ROLLBACK").unwrap();
}
#[test]
fn query_only_preserves_files() {
    let mut f = Fixture::new(); f.db.execute_batch("PRAGMA query_only=ON").unwrap();
    f.refuses("Could not update project metadata");
    assert!(f.db.is_autocommit());
}
fn trigger_rejection(action: &str) {
    let mut f = Fixture::new();
    f.db.execute_batch(&format!("CREATE TRIGGER reject_update BEFORE UPDATE ON projects WHEN OLD.id={} BEGIN SELECT RAISE({action}, 'test reject update'); END;", f.id)).unwrap();
    f.refuses("test reject update"); assert!(f.db.is_autocommit());
}
#[test]
fn update_abort_preserves_files() { trigger_rejection("ABORT"); }
#[test]
fn update_fail_preserves_files() { trigger_rejection("FAIL"); }
#[test]
fn update_ignore_preserves_files() {
    let mut f = Fixture::new();
    f.db.execute_batch("CREATE TRIGGER ignore_update BEFORE UPDATE ON projects BEGIN SELECT RAISE(IGNORE); END;").unwrap();
    f.refuses("Project no longer exists"); assert!(f.db.is_autocommit());
}
#[test]
fn log_rejection_preserves_files_and_rolls_back_row() {
    let mut f = Fixture::new();
    f.db.execute_batch("CREATE TRIGGER reject_log BEFORE INSERT ON operations WHEN NEW.action='project.update' BEGIN SELECT RAISE(ABORT, 'test reject operation'); END;").unwrap();
    f.refuses("test reject operation"); assert!(f.db.is_autocommit());
    f.db.execute_batch("DROP TRIGGER reject_log").unwrap();
    assert_eq!(f.update().unwrap().name, "Renamed");
}
#[test]
fn trigger_side_effects_roll_back_on_log_failure() {
    let mut f = Fixture::new();
    f.db.execute_batch("CREATE TRIGGER update_effect AFTER UPDATE ON projects BEGIN INSERT INTO settings(key,value) VALUES ('test-effect','changed'); END; CREATE TRIGGER reject_log BEFORE INSERT ON operations WHEN NEW.action='project.update' BEGIN SELECT RAISE(FAIL, 'test reject effect'); END;").unwrap();
    f.refuses("test reject effect");
}
#[test]
fn success_commits_row_files_and_one_log() {
    let mut f = Fixture::new(); let projects = f.root.join("projects");
    let old = get(&f.db, &projects, f.id).unwrap();
    let other = tree(&projects.join("2"));
    let count: i64 = f.db.query_row("SELECT count(*) FROM operations", [], |r| r.get(0)).unwrap();
    let result = f.update().unwrap();
    assert_eq!(result.created_at, old.created_at); assert_eq!(result.id, old.id);
    assert_eq!(result.name, "Renamed"); assert_eq!(result.description, input("").description); assert_eq!(result.target_kind, "mobile");
    assert_eq!(get(&f.db, &projects, f.id).unwrap().name, result.name);
    assert_eq!(open(&mut f.db, &projects, f.id).unwrap().name, result.name);
    assert_eq!(f.db.query_row("SELECT count(*) FROM operations WHERE action='project.update'", [], |r| r.get::<_, i64>(0)).unwrap(), 1);
    assert_eq!(f.db.query_row("SELECT count(*) FROM operations", [], |r| r.get::<_, i64>(0)).unwrap(), count + 2);
    let manifest: serde_json::Value = serde_json::from_slice(&fs::read(f.dir().join("project.json")).unwrap()).unwrap();
    assert_eq!(manifest["name"], result.name); assert_eq!(manifest["description"], result.description); assert_eq!(manifest["targetKind"], result.target_kind);
    assert_eq!(manifest["createdAt"], old.created_at); assert_eq!(manifest["updatedAt"], result.updated_at); assert_eq!(manifest["schemaVersion"], 1);
    assert_eq!(fs::read_to_string(f.dir().join("config.toml")).unwrap(), format!("schema_version = 1\nproject_id = {}\nname = {}\ndescription = {}\ntarget_kind = {}\n", f.id, super::toml_string(&result.name), super::toml_string(&result.description), super::toml_string(&result.target_kind)));
    assert_eq!(tree(&projects.join("2")), other); assert_eq!(fs::read(f.dir().join("keep.bin")).unwrap(), [0,255,10,13]);
}
#[test]
fn file_guard_failure_rolls_back_staged_database() {
    let mut f = Fixture::new(); let config = f.dir().join("config.toml");
    fs::remove_file(&config).unwrap(); fs::create_dir(&config).unwrap();
    f.refuses("Refusing to access unexpected project file"); assert!(f.db.is_autocommit());
    fs::remove_dir(&config).unwrap(); f.update().unwrap();
}
#[cfg(unix)]
#[test]
fn symlink_file_guard_does_not_mutate_target_or_database() {
    let mut f = Fixture::new(); let config = f.dir().join("config.toml"); let target = f.root.join("target");
    fs::write(&target, b"keep target").unwrap(); fs::remove_file(&config).unwrap();
    std::os::unix::fs::symlink(&target, &config).unwrap(); f.refuses("Refusing to access unexpected project file");
}
#[test]
fn validation_still_precedes_sqlite_transaction() {
    let mut f = Fixture::new(); let disk = tree(&f.root); let db = database(&f.db);
    f.db.execute_batch("BEGIN").unwrap();
    let error = update(&mut f.db, &f.root.join("projects"), f.id, input(" ")).unwrap_err(); assert_eq!(error, "ERR_PROJECT_NAME_REQUIRED");
    f.db.execute_batch("ROLLBACK").unwrap(); assert_eq!(tree(&f.root), disk); assert_eq!(database(&f.db), db);
}
#[test]
fn manifest_guard_still_precedes_sqlite_transaction() {
    let mut f = Fixture::new(); let p = f.dir().join("project.json");
    let mut v: serde_json::Value = serde_json::from_slice(&fs::read(&p).unwrap()).unwrap(); v["schemaVersion"] = 2.into();
    fs::write(p, serde_json::to_vec(&v).unwrap()).unwrap(); f.db.execute_batch("BEGIN").unwrap();
    f.refuses("Unsupported project manifest schema version"); f.db.execute_batch("ROLLBACK").unwrap();
}
