use super::{create, decode_project_manifest, delete, open, update, ProjectInput};
use crate::storage::initialize_schema;
use rusqlite::{types::Value, Connection};
use serde_json::json;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

const LIMIT: usize = 65_536;
static SEQUENCE: AtomicU64 = AtomicU64::new(0);

struct Fixture {
    root: PathBuf,
    connection: Connection,
    id: i64,
}

impl Fixture {
    fn new() -> Self {
        let root = std::env::temp_dir().join(format!(
            "meilis-manifest-test-{}-{}",
            std::process::id(),
            SEQUENCE.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("projects")).unwrap();
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        let project = create(&mut connection, &root.join("projects"), input("Проект")).unwrap();
        connection.execute("INSERT INTO phone_screens(id, config) VALUES (?1, 'keep')", [project.id]).unwrap();
        connection.execute("INSERT INTO build_runs(project_id, status, created_at) VALUES (?1, 'keep', 1)", [project.id]).unwrap();
        fs::write(PathBuf::from(&project.project_dir).join("keep.bin"), [0, 255, 13, 10]).unwrap();
        Self { root, connection, id: project.id }
    }

    fn manifest(&self) -> PathBuf {
        self.root.join("projects").join(self.id.to_string()).join("project.json")
    }

    fn change(&self, key: &str, value: serde_json::Value) {
        let mut manifest: serde_json::Value = serde_json::from_slice(&fs::read(self.manifest()).unwrap()).unwrap();
        manifest[key] = value;
        fs::write(self.manifest(), serde_json::to_vec(&manifest).unwrap()).unwrap();
    }

    fn action(&mut self, operation: &str) -> Result<(), String> {
        let projects = self.root.join("projects");
        match operation {
            "open" => open(&mut self.connection, &projects, self.id).map(|_| ()),
            "update" => update(&mut self.connection, &projects, self.id, input("Renamed")).map(|_| ()),
            "delete" => delete(&mut self.connection, &projects, self.id, true),
            _ => panic!("unknown test operation"),
        }
    }

    fn refuses_without_changes(&mut self, operation: &str, expected: Option<&str>) {
        let disk = tree(&self.root);
        let before_database = database(&self.connection);
        let changes = self.connection.total_changes();
        let error = self.action(operation).expect_err("invalid manifest must be rejected before mutation");
        if let Some(expected) = expected {
            assert!(error.contains(expected), "unexpected refusal: {error}");
        }
        assert_eq!(tree(&self.root), disk, "{operation} changed a rejected project on disk");
        assert_eq!(self.connection.total_changes(), changes, "{operation} attempted database changes");
        assert_eq!(database(&self.connection), before_database, "{operation} changed database rows/schema");
        let integrity: String = self.connection.query_row("PRAGMA integrity_check", [], |r| r.get(0)).unwrap();
        assert_eq!(integrity, "ok");
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.root).unwrap();
    }
}

fn input(name: &str) -> ProjectInput {
    ProjectInput { name: name.into(), description: "Local prototype project".into(), target_kind: "desktop".into() }
}

fn tree(root: &Path) -> Vec<(PathBuf, String, Vec<u8>)> {
    fn visit(root: &Path, base: &Path, result: &mut Vec<(PathBuf, String, Vec<u8>)>) {
        let mut paths: Vec<_> = fs::read_dir(base).unwrap().map(|p| p.unwrap().path()).collect();
        paths.sort();
        for path in paths {
            let metadata = fs::symlink_metadata(&path).unwrap();
            let (kind, data) = if metadata.file_type().is_symlink() {
                ("link", fs::read_link(&path).unwrap().to_string_lossy().as_bytes().to_vec())
            } else if metadata.is_dir() {
                ("dir", vec![])
            } else {
                ("file", fs::read(&path).unwrap())
            };
            result.push((path.strip_prefix(root).unwrap().to_path_buf(), kind.into(), data));
            if kind == "dir" { visit(root, &path, result); }
        }
    }
    let mut result = vec![];
    visit(root, root, &mut result);
    result
}

fn database(connection: &Connection) -> Vec<(String, Vec<Vec<Value>>)> {
    let mut result: Vec<_> = ["sqlite_schema", "sqlite_sequence", "projects", "operations", "phone_screens", "build_runs", "settings", "repositories"]
        .into_iter().map(|table| {
            let mut query = connection.prepare(&format!("SELECT * FROM {table} ORDER BY rowid")).unwrap();
            let count = query.column_count();
            let rows = query.query_map([], |r| (0..count).map(|i| r.get(i)).collect::<Result<Vec<Value>, _>>()).unwrap();
            (table.into(), rows.collect::<Result<Vec<_>, _>>().unwrap())
        }).collect();
    let version: i64 = connection.query_row("PRAGMA user_version", [], |r| r.get(0)).unwrap();
    result.push(("user_version".into(), vec![vec![Value::Integer(version)]]));
    result
}

fn unsupported(operation: &str) {
    for version in [0, 2, 3, u32::MAX] {
        let mut f = Fixture::new();
        f.change("schemaVersion", json!(version));
        f.refuses_without_changes(operation, Some("Unsupported project manifest schema version"));
    }
}

#[test]
fn unsupported_version_open_is_no_write() { unsupported("open"); }
#[test]
fn unsupported_version_update_is_no_write() { unsupported("update"); }
#[test]
fn unsupported_version_delete_is_no_write() { unsupported("delete"); }

fn oversized(operation: &str) {
    for size in [LIMIT + 1, LIMIT * 16] {
        let mut f = Fixture::new();
        let mut bytes = fs::read(f.manifest()).unwrap();
        bytes.resize(size, b' ');
        fs::write(f.manifest(), bytes).unwrap();
        f.refuses_without_changes(operation, Some("65536-byte limit"));
    }
}

#[test]
fn oversized_open_is_no_write() { oversized("open"); }
#[test]
fn oversized_update_is_no_write() { oversized("update"); }
#[test]
fn oversized_delete_is_no_write() { oversized("delete"); }

#[test]
fn exact_limit_and_one_below_remain_accepted() {
    for operation in ["open", "update", "delete"] {
        for size in [LIMIT - 1, LIMIT] {
            let mut f = Fixture::new();
            let mut bytes = fs::read(f.manifest()).unwrap();
            bytes.resize(size, b' ');
            fs::write(f.manifest(), bytes).unwrap();
            f.action(operation).unwrap();
        }
    }
}

#[test]
fn malformed_versions_and_documents_are_no_write() {
    for operation in ["open", "update", "delete"] {
        for value in [json!(-1), json!(1.5), json!("1"), json!(null), json!(4294967296u64)] {
            let mut f = Fixture::new();
            f.change("schemaVersion", value);
            f.refuses_without_changes(operation, None);
        }
        for bytes in [b"".as_slice(), b"{}", b"{", b"null", b"[]", b"\xff\xfe"] {
            let mut f = Fixture::new();
            fs::write(f.manifest(), bytes).unwrap();
            f.refuses_without_changes(operation, None);
        }
    }
}

#[test]
fn wrong_id_and_missing_manifest_are_no_write() {
    for operation in ["open", "update", "delete"] {
        for id in [-1, 0, 2, i64::MAX] {
            let mut f = Fixture::new();
            f.change("id", json!(id));
            f.refuses_without_changes(operation, Some("identifier does not match"));
        }
        let mut f = Fixture::new();
        fs::remove_file(f.manifest()).unwrap();
        f.refuses_without_changes(operation, None);
    }
}

#[test]
fn open_name_mismatch_stays_no_write() {
    let mut f = Fixture::new();
    f.change("name", json!("Another project"));
    f.refuses_without_changes("open", Some("metadata does not match"));
}

#[cfg(unix)]
#[test]
fn nonregular_manifest_and_symlink_paths_are_no_write() {
    use std::os::unix::fs::symlink;
    for operation in ["open", "update", "delete"] {
        for kind in ["directory", "symlink", "dangling"] {
            let mut f = Fixture::new();
            let path = f.manifest();
            let outside = f.root.join("outside.json");
            fs::copy(&path, &outside).unwrap();
            fs::remove_file(&path).unwrap();
            match kind {
                "directory" => fs::create_dir(&path).unwrap(),
                "symlink" => symlink(&outside, &path).unwrap(),
                _ => symlink(f.root.join("missing"), &path).unwrap(),
            }
            f.refuses_without_changes(operation, Some("unexpected project file"));
        }
    }
}

#[test]
fn version_one_unknown_fields_and_unicode_stay_compatible() {
    for operation in ["open", "update", "delete"] {
        let mut f = Fixture::new();
        f.change("optionalLegacyData", json!({"note":"ЙЦУКЕН 🦉", "enabled":true}));
        f.action(operation).unwrap();
    }
}

#[test]
fn maximum_writer_input_fits_limit_and_roundtrips() {
    for character in ['\u{0001}', '🦉', 'Ж', '"', '\\'] {
        let mut f = Fixture::new();
        let maximal = ProjectInput {
            name: character.to_string().repeat(80),
            description: character.to_string().repeat(2000),
            target_kind: "desktop".into(),
        };
        update(&mut f.connection, &f.root.join("projects"), f.id, maximal.clone()).unwrap();
        let bytes = fs::read(f.manifest()).unwrap();
        assert!(bytes.len() < LIMIT / 2, "writer bound lost its safety margin");
        let value: serde_json::Value = serde_json::from_slice(&bytes).unwrap();
        assert_eq!(value["schemaVersion"], 1);
        assert_eq!(value["name"], maximal.name);
        assert_eq!(value["description"], maximal.description);
        f.action("open").unwrap();
        f.action("delete").unwrap();
    }
}

#[test]
fn bounded_decoder_counts_consumed_bytes_and_handles_short_reads() {
    use std::cell::Cell;
    use std::io::{self, Read};
    use std::rc::Rc;

    struct Probe {
        bytes: Vec<u8>,
        read: Rc<Cell<usize>>,
        chunk: usize,
        fail_at: Option<usize>,
    }
    impl Read for Probe {
        fn read(&mut self, out: &mut [u8]) -> io::Result<usize> {
            let position = self.read.get();
            if self.fail_at.is_some_and(|limit| position >= limit) {
                return Err(io::Error::other("injected read error"));
            }
            let count = out.len().min(self.chunk).min(self.bytes.len() - position)
                .min(self.fail_at.map_or(usize::MAX, |limit| limit - position));
            out[..count].copy_from_slice(&self.bytes[position..position + count]);
            self.read.set(position + count);
            Ok(count)
        }
    }

    let f = Fixture::new();
    let original = fs::read(f.manifest()).unwrap();
    for chunk in [1, 7, 4096] {
        for size in [original.len(), LIMIT, LIMIT + 1, LIMIT * 16] {
            let mut bytes = original.clone();
            bytes.resize(size, b' ');
            let read = Rc::new(Cell::new(0));
            let result = decode_project_manifest(Probe { bytes, read: read.clone(), chunk, fail_at: None });
            assert_eq!(read.get(), size.min(LIMIT + 1), "decoder read beyond its observation bound");
            if size <= LIMIT {
                assert_eq!(result.unwrap().id, f.id);
            } else {
                assert!(result.unwrap_err().contains("65536-byte limit"));
            }
        }
        for fail_at in [0, 7, original.len() - 1] {
            let read = Rc::new(Cell::new(0));
            let error = decode_project_manifest(Probe {
                bytes: original.clone(), read: read.clone(), chunk, fail_at: Some(fail_at),
            }).unwrap_err();
            assert!(error.contains("injected read error"));
            assert_eq!(read.get(), fail_at);
        }
    }
}

#[test]
fn decoder_rejects_truncation_duplicate_versions_and_nested_noise() {
    use std::io::Cursor;
    let f = Fixture::new();
    let bytes = fs::read(f.manifest()).unwrap();
    for length in 0..bytes.len() {
        assert!(decode_project_manifest(Cursor::new(&bytes[..length])).is_err());
    }
    let mut duplicate = bytes.clone();
    let end = duplicate.iter().rposition(|b| *b == b'}').unwrap();
    duplicate.splice(end..end, b",\"schemaVersion\":1".iter().copied());
    assert!(decode_project_manifest(Cursor::new(duplicate)).is_err());
    let deep = format!("{}0{}", "[".repeat(200), "]".repeat(200));
    assert!(decode_project_manifest(Cursor::new(deep)).is_err());
}

#[test]
fn unconfirmed_delete_does_not_even_require_manifest() {
    let mut f = Fixture::new();
    fs::remove_file(f.manifest()).unwrap();
    let before = tree(&f.root);
    let rows = database(&f.connection);
    let error = delete(&mut f.connection, &f.root.join("projects"), f.id, false).unwrap_err();
    assert_eq!(error, "ERR_DELETE_CONFIRMATION");
    assert_eq!(tree(&f.root), before);
    assert_eq!(database(&f.connection), rows);
}
