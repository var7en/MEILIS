use std::cell::RefCell;
use std::fs::{self, File};
use std::path::{Path, PathBuf};
use std::process::{Child, ChildStdin, Command, Stdio};
use std::sync::{Mutex, atomic::{AtomicU64, Ordering}};
use serde_json::{json, Value};
use super::{message, read_resume_receipt};

static SEQUENCE: AtomicU64 = AtomicU64::new(0);
static INPUTS: Mutex<Vec<(PathBuf, ChildStdin)>> = Mutex::new(Vec::new());
thread_local! { static NEXT_SOURCE: RefCell<Option<PathBuf>> = const { RefCell::new(None) }; }
struct SourceDirectory(PathBuf);
impl SourceDirectory {
    fn new() -> Result<Self, String> {
        NEXT_SOURCE.with(|next| next.borrow_mut().take().map(Self).ok_or_else(|| "Unexpected source allocation".to_owned()))
    }
}
fn managed_directory(data: &Path) -> Result<PathBuf, String> { Ok(data.join("virtual-armv7")) }
struct VirtualMachine;
impl VirtualMachine {
    fn start(source: &SourceDirectory, _: &Path, _: &str, _: &str, _: bool) -> Result<(Child, PathBuf), String> {
        let mut child = Command::new("/bin/cat").stdin(Stdio::piped())
            .stdout(Stdio::null()).stderr(Stdio::null()).spawn().map_err(|e| e.to_string())?;
        let stdin = child.stdin.take().unwrap();
        if let Err(error) = fs::write(source.0.join("owned.pid"), child.id().to_string()) {
            let _ = child.kill();
            let _ = child.wait();
            return Err(error.to_string());
        }
        INPUTS.lock().unwrap().push((source.0.clone(), stdin));
        Ok((child, source.0.join("unused.serial.log")))
    }

    fn open_saved(source:&SourceDirectory,root:&Path,result:&mut Value)->Result<(),String>{
        Self::open_saved_then(source,root,result,|_|Ok(()))
    }

    fn open_saved_then(source:&SourceDirectory,root:&Path,result:&mut Value,after_save:impl FnOnce(&Value)->Result<(),String>)->Result<(),String>{
        use std::io::Write;
        let session=source.0.file_name().and_then(|x|x.to_str()).ok_or("Нет сессии")?;
        result["session"]=session.into();
        fs::write(source.0.join("saved"),result.to_string()).map_err(message("Ошибка записи"))?;
        fs::write(source.0.join("digest"),result["sha256"].as_str().ok_or("Нет SHA-256")?)
            .map_err(message("Нет доступа к сборке"))?;
        let (mut child,_) = Self::start(source,root,session,"project-open",true)?;
        result["pid"]=child.id().into();
        let next=root.join(format!("{session}.json"));
        let saved=File::create_new(&next).and_then(|mut f|f.write_all(result.to_string().as_bytes()))
            .and_then(|_|fs::rename(next,root.join("last-screen.json"))).map_err(message("Ошибка сохранения последней сборки"))
            .and_then(|_|after_save(result));
        if let Err(error)=saved {
            let _=child.kill();
            let _=child.wait();
            return Err(error);
        }
        let _=child.kill();
        let _=child.wait();
        std::thread::spawn(move || { let _=child.wait(); });
        Ok(())
    }

    pub fn resume(data:&Path)->Result<Value,String>{
        let root=managed_directory(data)?;
        let mut last = read_resume_receipt(&root.join("last-screen.json"))?;
        let previous=last["session"].as_str().ok_or("Нет сессии")?.to_string();
        let source=SourceDirectory::new()?;
        Self::open_saved_then(&source,&root,&mut last,|last|{
            let state=crate::storage::AppState::open(data.to_path_buf())?;
            state.connection.lock().map_err(|e|e.to_string())?.execute(
                "UPDATE phone_screens SET session=?1 WHERE session=?2",
                rusqlite::params![last["session"].as_str(),previous]).map_err(|e|e.to_string())?;
            Ok(())
        })?;
        Ok(last)
    }
}

struct Fixture { base: PathBuf, source: PathBuf, root: PathBuf }
impl Fixture {
    fn new() -> Self {
        let base = std::env::temp_dir().join(format!("meilis-resume-db-{}-{}", std::process::id(), SEQUENCE.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&base).unwrap();
        let source = base.join("meilis-builder.resume-test");
        let root = base.join("virtual-armv7");
        fs::create_dir(&source).unwrap();
        fs::create_dir(&root).unwrap();
        fs::write(root.join("last-screen.json"), receipt().to_string()).unwrap();
        NEXT_SOURCE.with(|next| { assert!(next.borrow_mut().replace(source.clone()).is_none()); });
        Self { base, source, root }
    }
    fn pid(&self) -> Option<u32> { fs::read_to_string(self.source.join("owned.pid")).ok().map(|p| p.parse().unwrap()) }
    fn seed(&self) {
        let state = crate::storage::AppState::open(self.base.clone()).unwrap();
        state.connection.lock().unwrap().execute_batch(
            "INSERT INTO phone_screens(id,config,session,snapshot) VALUES
            (1,'first config','meilis-builder.old','first snapshot'),
            (2,'second config','meilis-builder.old','second snapshot'),
            (3,'other config','meilis-builder.other','other snapshot');"
        ).unwrap();
    }
    fn sql(&self, sql: &str) {
        rusqlite::Connection::open(self.base.join("metadata.sqlite3")).unwrap().execute_batch(sql).unwrap();
    }
    fn rows(&self) -> Vec<(i64,String,String,String)> {
        let db = rusqlite::Connection::open(self.base.join("metadata.sqlite3")).unwrap();
        let mut query = db.prepare("SELECT id,config,session,snapshot FROM phone_screens ORDER BY id").unwrap();
        query.query_map([], |r| Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).unwrap().map(Result::unwrap).collect()
    }
    fn assert_error_stops_child(&self, expected: &str) {
        let error = VirtualMachine::resume(&self.base).unwrap_err();
        assert!(error.contains(expected), "unexpected original error: {error}");
        let pid = self.pid().expect("backend did not start owned child");
        let saved: Value = serde_json::from_slice(&fs::read(self.root.join("last-screen.json")).unwrap()).unwrap();
        assert_eq!(saved["pid"].as_u64(), Some(u64::from(pid)));
        assert_eq!(saved["session"], "meilis-builder.resume-test");
        assert!(!alive(pid), "resume database error left owned direct child running");
    }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        NEXT_SOURCE.with(|next| { next.borrow_mut().take(); });
        INPUTS.lock().unwrap().retain(|(p,_)| p != &self.source);
        let _ = fs::remove_dir_all(&self.base);
    }
}
fn alive(pid: u32) -> bool {
    Command::new("/bin/kill").args(["-0", &pid.to_string()]).stdout(Stdio::null()).stderr(Stdio::null()).status().unwrap().success()
}
fn receipt() -> Value {
    json!({"sha256":"a".repeat(64),"tag":format!("MEILUI01{}", "b".repeat(64)),"session":"meilis-builder.old","bank":"meilis-builder.bank","opaque":{"keep":42}})
}
#[test]
fn adapter_methods_match_production() {
    fn method<'a>(text: &'a str, name: &str) -> &'a str {
        let signature = format!("    {name}(");
        let rest = &text[text.find(&signature).unwrap()..];
        &rest[..rest.find("\n    }\n").unwrap()+6]
    }
    let production = include_str!("virtual_machine.rs");
    let adapter = include_str!("resume_child_tests.rs");
    for name in ["fn open_saved", "pub fn resume"] {
        assert_eq!(method(production,name),method(adapter,name));
    }
    if production.contains("    fn open_saved_then(") {
        assert_eq!(method(production,"fn open_saved_then"),method(adapter,"fn open_saved_then"));
    }
}
#[test]
fn nonregular_database_stops_child() {
    let f=Fixture::new(); fs::create_dir(f.base.join("metadata.sqlite3")).unwrap();
    f.assert_error_stops_child("Refusing to open a non-regular SQLite database path");
    assert!(f.base.join("metadata.sqlite3").is_dir());
}
#[test]
fn future_database_stops_child() {
    let f=Fixture::new(); f.seed(); f.sql("PRAGMA user_version=3");
    let old=f.rows(); f.assert_error_stops_child("Unsupported local database schema version 3");
    assert_eq!(f.rows(),old);
}
#[test]
fn malformed_database_stops_child() {
    let f=Fixture::new(); fs::write(f.base.join("metadata.sqlite3"),b"not a SQLite database").unwrap();
    f.assert_error_stops_child("file is not a database");
    assert_eq!(fs::read(f.base.join("metadata.sqlite3")).unwrap(),b"not a SQLite database");
}
#[test]
fn update_abort_stops_child() {
    let f=Fixture::new(); f.seed(); f.sql("CREATE TRIGGER refuse_resume BEFORE UPDATE ON phone_screens BEGIN SELECT RAISE(ABORT,'resume update abort'); END;");
    let old=f.rows(); f.assert_error_stops_child("resume update abort"); assert_eq!(f.rows(),old);
}
#[test]
fn update_fail_stops_child() {
    let f=Fixture::new(); f.seed(); f.sql("CREATE TRIGGER refuse_resume BEFORE UPDATE ON phone_screens BEGIN SELECT RAISE(FAIL,'resume update fail'); END;");
    let old=f.rows(); f.assert_error_stops_child("resume update fail"); assert_eq!(f.rows(),old);
}
#[test]
fn successful_resume_updates_matching_rows_and_hands_off_live_child() {
    let f=Fixture::new(); f.seed(); let old=f.rows();
    let result=VirtualMachine::resume(&f.base).unwrap(); let pid=f.pid().unwrap();
    assert!(alive(pid), "successful resume killed its child");
    assert_eq!(result["pid"].as_u64(),Some(u64::from(pid)));
    assert_eq!(result["session"],"meilis-builder.resume-test");
    assert_eq!(result["bank"],"meilis-builder.bank"); assert_eq!(result["opaque"]["keep"],42);
    assert_eq!(result["sha256"],receipt()["sha256"]); assert_eq!(result["tag"],receipt()["tag"]);
    let mut expected=old; expected[0].2="meilis-builder.resume-test".into(); expected[1].2="meilis-builder.resume-test".into();
    assert_eq!(f.rows(),expected);
    assert_eq!(fs::read(f.root.join("last-screen.json")).unwrap(),result.to_string().as_bytes());
    assert!(!f.root.join("meilis-builder.resume-test.json").exists());
}
#[test]
fn zero_matching_rows_remains_success() {
    let f=Fixture::new(); f.seed(); f.sql("UPDATE phone_screens SET session='meilis-builder.unmatched'"); let old=f.rows();
    VirtualMachine::resume(&f.base).unwrap(); assert!(alive(f.pid().unwrap())); assert_eq!(f.rows(),old);
}
#[test]
fn invalid_receipt_does_not_start_or_open_database() {
    let f=Fixture::new(); fs::write(f.root.join("last-screen.json"),b"{}").unwrap();
    assert!(VirtualMachine::resume(&f.base).is_err()); assert!(f.pid().is_none());
    assert!(!f.base.join("metadata.sqlite3").exists());
}
#[test]
fn prestart_write_failure_does_not_open_database_or_change_receipt() {
    let f=Fixture::new(); fs::create_dir(f.source.join("saved")).unwrap();
    let old=fs::read(f.root.join("last-screen.json")).unwrap();
    let error=VirtualMachine::resume(&f.base).unwrap_err();
    assert!(error.contains("Ошибка записи")); assert!(f.pid().is_none());
    assert!(!f.base.join("metadata.sqlite3").exists());
    assert_eq!(fs::read(f.root.join("last-screen.json")).unwrap(),old);
}
