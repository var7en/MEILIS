use std::fs::{self, File};
use std::path::{Path, PathBuf};
use std::process::{Child, ChildStdin, Command, Stdio};
use std::sync::{Mutex, atomic::{AtomicU64, Ordering}};
use serde_json::{json, Value};
use super::message;

static SEQUENCE: AtomicU64 = AtomicU64::new(0);
static INPUTS: Mutex<Vec<(PathBuf, ChildStdin)>> = Mutex::new(Vec::new());
struct SourceDirectory(PathBuf);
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
}

struct Fixture { base: PathBuf, source: SourceDirectory, root: PathBuf }
impl Fixture {
    fn new() -> Self {
        let base = std::env::temp_dir().join(format!("meilis-receipt-child-{}-{}", std::process::id(), SEQUENCE.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&base).unwrap();
        let source = SourceDirectory(base.join("meilis-builder.test"));
        let root = base.join("virtual-armv7");
        fs::create_dir(&source.0).unwrap();
        fs::create_dir(&root).unwrap();
        Self { base, source, root }
    }
    fn pid(&self) -> Option<u32> {
        fs::read_to_string(self.source.0.join("owned.pid")).ok().map(|s| s.parse().unwrap())
    }
    fn next(&self) -> PathBuf { self.root.join("meilis-builder.test.json") }
    fn last(&self) -> PathBuf { self.root.join("last-screen.json") }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        INPUTS.lock().unwrap().retain(|(path, _)| path != &self.source.0);
        let _ = fs::remove_dir_all(&self.base);
    }
}
fn alive(pid: u32) -> bool {
    Command::new("/bin/kill").args(["-0", &pid.to_string()])
        .stdout(Stdio::null()).stderr(Stdio::null()).status().unwrap().success()
}
fn receipt() -> Value { json!({"sha256":"a".repeat(64),"tag":format!("MEILUI01{}", "b".repeat(64)),"bank":"meilis-builder.old","session":"meilis-builder.old","opaque":{"keep":42}}) }
fn assert_failed_child(f: &Fixture, result: Result<(), String>) {
    let error = result.unwrap_err();
    assert!(error.starts_with("Ошибка сохранения последней сборки"), "{error}");
    let pid = f.pid().expect("test backend did not start its owned child");
    assert!(!alive(pid), "receipt failure left owned preview child running");
}
#[test]
fn adapter_body_matches_actual_open_saved() {
    fn body<'a>(text: &'a str, name: &str) -> &'a str {
        let start = text.find(&format!("    fn {name}(")).unwrap();
        let rest = &text[start..];
        &rest[..rest.find("\n    }\n").unwrap()+6]
    }
    for name in ["open_saved", "open_saved_then"] {
        assert_eq!(body(include_str!("virtual_machine.rs"),name), body(include_str!("receipt_child_tests.rs"),name), "test adapter must retain exact production body");
    }
}
#[test]
fn occupied_receipt_file_stops_child() {
    let f = Fixture::new();
    fs::write(f.next(), b"occupied staging receipt").unwrap();
    fs::write(f.last(), b"old last receipt").unwrap();
    let result = VirtualMachine::open_saved(&f.source, &f.root, &mut receipt());
    assert_eq!(fs::read(f.next()).unwrap(), b"occupied staging receipt");
    assert_eq!(fs::read(f.last()).unwrap(), b"old last receipt");
    assert_failed_child(&f, result);
}
#[test]
fn occupied_receipt_directory_stops_child() {
    let f = Fixture::new();
    fs::create_dir(f.next()).unwrap();
    fs::write(f.next().join("keep"), b"sentinel").unwrap();
    let result = VirtualMachine::open_saved(&f.source, &f.root, &mut receipt());
    assert_eq!(fs::read(f.next().join("keep")).unwrap(), b"sentinel");
    assert_failed_child(&f, result);
}
#[test]
fn occupied_receipt_link_stops_child_without_following() {
    let f = Fixture::new();
    let outside = f.base.join("sentinel");
    fs::write(&outside, b"not a receipt").unwrap();
    std::os::unix::fs::symlink(&outside, f.next()).unwrap();
    let result = VirtualMachine::open_saved(&f.source, &f.root, &mut receipt());
    assert_eq!(fs::read(&outside).unwrap(), b"not a receipt");
    assert!(fs::symlink_metadata(f.next()).unwrap().file_type().is_symlink());
    assert_failed_child(&f, result);
}
#[test]
fn missing_receipt_parent_stops_child() {
    let f = Fixture::new();
    fs::remove_dir(&f.root).unwrap();
    let result = VirtualMachine::open_saved(&f.source, &f.root, &mut receipt());
    assert!(!f.root.exists());
    assert_failed_child(&f, result);
}
#[test]
fn failed_receipt_rename_stops_child() {
    let f = Fixture::new();
    fs::create_dir(f.last()).unwrap();
    fs::write(f.last().join("keep"), b"old directory").unwrap();
    let mut value = receipt();
    let result = VirtualMachine::open_saved(&f.source, &f.root, &mut value);
    assert_eq!(fs::read(f.next()).unwrap(), value.to_string().as_bytes());
    assert_eq!(fs::read(f.last().join("keep")).unwrap(), b"old directory");
    assert_failed_child(&f, result);
}
#[test]
fn successful_receipt_hands_off_live_child() {
    for replace in [false, true] {
        let f = Fixture::new();
        if replace { fs::write(f.last(), b"previous receipt").unwrap(); }
        let mut value = receipt();
        VirtualMachine::open_saved(&f.source, &f.root, &mut value).unwrap();
        let pid = f.pid().unwrap();
        assert!(alive(pid), "successful handoff killed its owned child");
        assert_eq!(value["pid"].as_u64(), Some(u64::from(pid)));
        assert_eq!(value["session"], "meilis-builder.test");
        assert_eq!(value["opaque"]["keep"], 42);
        assert_eq!(fs::read(f.last()).unwrap(), value.to_string().as_bytes());
        assert!(!f.next().exists());
    }
}
#[test]
fn prestart_errors_do_not_create_child_or_receipt() {
    for kind in 0..3 {
        let f = Fixture::new();
        fs::write(f.last(), b"previous receipt").unwrap();
        let mut value = receipt();
        if kind == 0 { value.as_object_mut().unwrap().remove("sha256"); }
        if kind == 1 { fs::create_dir(f.source.0.join("saved")).unwrap(); }
        if kind == 2 { fs::create_dir(f.source.0.join("digest")).unwrap(); }
        assert!(VirtualMachine::open_saved(&f.source, &f.root, &mut value).is_err());
        assert!(f.pid().is_none());
        assert!(!f.next().exists());
        assert_eq!(fs::read(f.last()).unwrap(), b"previous receipt");
    }
}
