use std::fs::{self, File};
use std::io::{self, Read};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::{Mutex, TryLockError};
use std::time::{Duration, Instant};

use serde_json::Value;

include!(concat!(env!("OUT_DIR"), "/virtual_sources.rs"));

const WORKFLOW: &[u8] = include_bytes!("virtual_workflow.py");

#[derive(Default)]
pub struct VirtualMachine {
    busy: Mutex<()>,
    guests: Mutex<[Option<Child>; 3]>,
}

#[derive(Clone, Copy)]
pub enum Viewport {
    Desktop,
    Portrait,
    Headless,
}

impl Viewport {
    fn configuration(self) -> (usize, &'static str, &'static str) {
        match self {
            Self::Desktop => (0, "launch", "desktop"),
            Self::Portrait => (1, "launch-portrait", "portrait"),
            Self::Headless => (2, "launch-headless", "verification"),
        }
    }
}

struct SourceDirectory(PathBuf);

impl SourceDirectory {
    fn new() -> Result<Self, String> {
        #[cfg(not(target_os = "macos"))]
        {
            Err("This bundled profile runs on an Apple Silicon Mac.".to_owned())
        }
        #[cfg(target_os = "macos")]
        {
            // mktemp creates a private directory without a check-then-create race.
            let result = Command::new("/usr/bin/mktemp")
                .args(["-d", "-t", "meilis-builder"])
                .output()
                .map_err(message("Could not create a build directory"))?;
            if !result.status.success() {
                return Err(diagnostic(&result.stderr, "Could not create a build directory."));
            }
            let path = String::from_utf8(result.stdout)
                .map_err(message("Could not read the build directory path"))?;
            let directory = Self(PathBuf::from(path.trim_end_matches('\n')));
            for (name, bytes) in VIRTUAL_SOURCES {
                let path = directory.0.join(name);
                if let Some(parent) = path.parent() {
                    fs::create_dir_all(parent).map_err(message("Could not unpack build inputs"))?;
                }
                fs::write(path, bytes).map_err(message("Could not unpack build inputs"))?;
            }
            fs::write(directory.0.join("virtual_workflow.py"), WORKFLOW)
                .map_err(message("Could not unpack the virtual workflow"))?;
            for (name,bytes) in [("start_os.py",include_bytes!("start_os.py").as_slice()),("android_pack.py",include_bytes!("android_pack.py").as_slice()),
("Main.java",include_bytes!("Main.java").as_slice()),
("Vault.java",include_bytes!("Vault.java").as_slice()),
("android.c",include_bytes!("android.c").as_slice()),
("AndroidManifest.xml",include_bytes!("AndroidManifest.xml").as_slice()),
("mind.swift",include_bytes!("mind.swift").as_slice()),
("preview.m", include_bytes!("preview.m").as_slice()),("phone_project.py",include_bytes!("phone_project.py").as_slice())] {
                fs::write(directory.0.join(name),bytes).map_err(message("Ошибка распаковки"))?;
            }
            Ok(directory)
        }
    }
}

impl Drop for SourceDirectory {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn message<E: std::fmt::Display>(context: &'static str) -> impl FnOnce(E) -> String {
    move |error| format!("{context}: {error}")
}

fn diagnostic(bytes: &[u8], default: &str) -> String {
    let text = String::from_utf8_lossy(bytes);
    if text.trim().is_empty() {
        default.to_owned()
    } else {
        text.trim().chars().take(4000).collect()
    }
}

fn managed_directory(data_dir: &Path) -> Result<PathBuf, String> {
    fs::create_dir_all(data_dir).map_err(message("Could not prepare Builder storage"))?;
    let directory = fs::canonicalize(data_dir).map_err(message("Could not resolve Builder storage"))?;
    let root = directory.join("virtual-armv7");
    match fs::create_dir(&root) {
        Ok(()) => {}
        Err(error) if error.kind() == io::ErrorKind::AlreadyExists => {}
        Err(error) => return Err(format!("Could not prepare the virtual installation: {error}")),
    }
    let metadata = fs::symlink_metadata(&root).map_err(message("Could not inspect the installation"))?;
    if !metadata.is_dir() || metadata.file_type().is_symlink() {
        return Err("The virtual installation directory must be a normal directory.".to_owned());
    }
    Ok(root)
}

fn command(source: &SourceDirectory, action: &str, root: &Path) -> Result<Command, String> {
    let python = ["/opt/homebrew/bin/python3", "/usr/local/bin/python3", "/usr/bin/python3"]
        .into_iter()
        .find(|candidate| Path::new(candidate).is_file())
        .ok_or("Python 3.9 or newer is required for the virtual profile.")?;
    let mut command = Command::new(python);
    command
        .args(["-E", "-s", "-B"])
        .arg(source.0.join("virtual_workflow.py"))
        .arg(action)
        .arg(root);
    Ok(command)
}

fn replace_log(path: &Path) -> Result<File, String> {
    match fs::symlink_metadata(path) {
        Ok(metadata) if metadata.is_file() || metadata.file_type().is_symlink() => {
            fs::remove_file(path).map_err(message("Could not rotate the launch log"))?;
        }
        Ok(_) => return Err("The launch log path is not a regular file.".to_owned()),
        Err(error) if error.kind() == io::ErrorKind::NotFound => {}
        Err(error) => return Err(format!("Could not inspect the launch log: {error}")),
    }
    File::create_new(path).map_err(message("Could not create the launch log"))
}

const STARTUP_LOG_LIMIT: usize = 2_000_000;

fn read_startup_log(path: &Path) -> Result<Vec<u8>, String> {
    let metadata = match fs::symlink_metadata(path) {
        Ok(metadata) => metadata,
        Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(Vec::new()),
        Err(error) => return Err(format!("Could not inspect the startup log: {error}")),
    };
    if !metadata.is_file() || metadata.file_type().is_symlink() {
        return Err("The startup log must be a normal file, not a link.".to_owned());
    }
    let file = File::open(path).map_err(message("Could not open the startup log"))?;
    if !file.metadata().map_err(message("Could not inspect the startup log"))?.is_file() {
        return Err("The startup log must be a normal file.".to_owned());
    }
    read_startup_bytes(file)
}

fn read_startup_bytes(reader: impl Read) -> Result<Vec<u8>, String> {
    let mut bytes = Vec::new();
    reader.take((STARTUP_LOG_LIMIT + 1) as u64)
        .read_to_end(&mut bytes).map_err(message("Could not read the startup log"))?;
    if bytes.len() > STARTUP_LOG_LIMIT {
        return Err("Startup log exceeds the 2000000-byte limit.".to_owned());
    }
    Ok(bytes)
}

fn startup_logs_ready(serial_log: &Path, launch_log: &Path, portrait: bool) -> Result<bool, String> {
    let serial = read_startup_log(serial_log)?;
    let serial = std::str::from_utf8(&serial).unwrap_or("");
    let frame = if portrait {
        let launch = read_startup_log(launch_log)?;
        std::str::from_utf8(&launch).unwrap_or("").contains("MEILIS FRAME")
    } else { true };
    Ok(frame && serial.contains("MEILIS VIRTUAL BOOT OK") && serial.contains("meilis> "))
}

#[cfg(test)]
#[path = "startup_tests.rs"]
mod startup_tests;

const RESUME_RECEIPT_LIMIT: usize = 65_536;

fn read_resume_receipt(path: &Path) -> Result<Value, String> {
    let metadata = fs::symlink_metadata(path)
        .map_err(|_| "Сначала соберите экран в конструкторе MEILIS.".to_string())?;
    if !metadata.is_file() || metadata.file_type().is_symlink() {
        return Err("Снимок должен быть обычным файлом, не ссылкой.".to_owned());
    }
    let file = File::open(path).map_err(message("Не удалось прочитать снимок"))?;
    if !file.metadata().map_err(message("Не удалось проверить снимок"))?.is_file() {
        return Err("Снимок должен быть обычным файлом.".to_owned());
    }
    decode_resume_receipt(file)
}

fn decode_resume_receipt(reader: impl Read) -> Result<Value, String> {
    let mut bytes = Vec::new();
    reader.take((RESUME_RECEIPT_LIMIT + 1) as u64)
        .read_to_end(&mut bytes).map_err(message("Не удалось прочитать снимок"))?;
    if bytes.len() > RESUME_RECEIPT_LIMIT {
        return Err("Resume receipt exceeds the 65536-byte limit.".to_owned());
    }
    let value: Value = serde_json::from_slice(&bytes).map_err(message("Ошибка снимка"))?;
    for key in ["sha256", "session", "bank", "tag"] {
        let text = value.get(key).and_then(Value::as_str)
            .ok_or_else(|| format!("Некорректное поле снимка: {key}"))?;
        let valid = match key {
            "sha256" => resume_digest(text),
            "session" | "bank" => text.strip_prefix("meilis-builder").is_some_and(|suffix| {
                !suffix.is_empty() && suffix.len() <= 80 && suffix.bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b".-_".contains(&b))
            }),
            "tag" => text.strip_prefix("MEILUI01").is_some_and(resume_digest),
            _ => false,
        };
        if !valid { return Err(format!("Некорректное поле снимка: {key}")); }
    }
    Ok(value)
}

fn resume_digest(text: &str) -> bool {
    text.len() == 64 && text.bytes().all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

#[cfg(all(test, unix))]
#[path = "receipt_child_tests.rs"]
mod receipt_child_tests;

#[cfg(all(test, unix))]
#[path = "resume_child_tests.rs"]
mod resume_child_tests;

#[cfg(test)]
#[path = "resume_tests.rs"]
mod resume_tests;

impl VirtualMachine {
    pub fn inspect(&self, data_dir: &Path) -> Result<Value, String> {
        self.workflow(data_dir, "inspect")
    }

    pub fn prepare(&self, data_dir: &Path) -> Result<Value, String> {
        let _guard = self.busy.try_lock().map_err(|error| match error {
            TryLockError::WouldBlock => "A virtual operation is already running.".to_owned(),
            TryLockError::Poisoned(_) => "The virtual workflow is unavailable.".to_owned(),
        })?;
        self.workflow(data_dir, "prepare")
    }

    fn workflow(&self, data_dir: &Path, action: &str) -> Result<Value, String> {
        let root = managed_directory(data_dir)?;
        let source = SourceDirectory::new()?;
        let output = command(&source, action, &root)?
            .output()
            .map_err(message("Could not start the virtual workflow"))?;
        if !output.status.success() {
            return Err(diagnostic(&output.stderr, "The virtual workflow failed."));
        }
        serde_json::from_slice(&output.stdout).map_err(message("Could not read the workflow result"))
    }

    pub fn launch(&self, data_dir: &Path, viewport: Viewport) -> Result<Value, String> {
        let _guard = self.busy.try_lock().map_err(|_| "A virtual operation is already running.")?;
        let (index, action, label) = viewport.configuration();
        let mut guests = self.guests.lock().map_err(|_| "The guest process state is unavailable.")?;
        let guest = &mut guests[index];
        if let Some(child) = guest.as_mut() {
            if child.try_wait().map_err(message("Could not check QEMU"))?.is_none() {
                return Err("This MEILIS view is already running. Close its QEMU window to restart it.".to_owned());
            }
            *guest = None;
        }

        let root = managed_directory(data_dir)?;
        let source = SourceDirectory::new()?;
        let (mut child, serial_log) = Self::start(&source,&root,label,action,matches!(viewport,Viewport::Portrait))?;
        if matches!(viewport,Viewport::Headless) {
            let _ = child.kill();
            let _ = child.wait();
        } else { *guest = Some(child); }
        Ok(serde_json::json!({ "serialLog": serial_log }))
    }

    pub fn project(&self,data_dir:&Path, config:&str, open:bool) -> Result<Value,String> {
        let _guard=self.busy.try_lock().map_err(|_| "Дождитесь окончания сборки.")?;
        let root=managed_directory(data_dir)?;
        let source=SourceDirectory::new()?;
        fs::write(source.0.join("project.json"),config).map_err(message("Не удалось сохранить снимок проекта"))?;
        let output=command(&source,"project",&root)?.output().map_err(message("Ошибка сборки"))?;
        if !output.status.success() {
            return Err(diagnostic(&output.stderr,"Проверка образа не пройдена"));
        }
        let mut result:Value=serde_json::from_slice(&output.stdout).map_err(message("Ошибка ответа"))?;
        if open {
            Self::open_saved(&source,&root,&mut result)?;
        }
        Ok(result)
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

    fn start(source:&SourceDirectory,root:&Path,label:&str,action:&str,portrait:bool) -> Result<(Child,PathBuf),String> {
        let launch_log = root.join(format!("{label}.launch.log"));
        let serial_log = root.join(format!("{label}.serial.log"));
        drop(replace_log(&serial_log)?);
        let stderr = replace_log(&launch_log)?;
        let stdout = stderr.try_clone().map_err(message("Could not open the launch log"))?;
        let mut child = command(source, action, root)?
            .stdin(Stdio::null())
            .stdout(stdout)
            .stderr(stderr)
            .spawn()
            .map_err(message("Could not start QEMU"))?;
        let deadline = Instant::now() + Duration::from_secs(25);
        let verified = loop {
            match child.try_wait() {
                Ok(Some(status)) => {
                    let detail = match read_startup_log(&launch_log) {
                        Ok(log) => diagnostic(&log, "See the launch log."),
                        Err(error) => error,
                    };
                    break Err(format!("QEMU exited ({status}). {detail}"));
                }
                Err(error) => break Err(format!("Could not check QEMU: {error}")),
                Ok(None) => {}
            }
            match startup_logs_ready(&serial_log, &launch_log, portrait) {
                Ok(true) => break Ok(()),
                Ok(false) => {},
                Err(error) => break Err(error),
            }
            if Instant::now() >= deadline {
                break Err(format!("MEILIS did not reach its console. See {}.", launch_log.display()));
            }
            std::thread::sleep(Duration::from_millis(100));
        };
        if let Err(error)=verified {
            let _=child.kill();
            let _=child.wait();
            return Err(error);
        }
        Ok((child,serial_log))
    }
}
fn cli_data_directory(home: &Path, identifier: &str) -> Result<PathBuf, String> {
    if !home.is_absolute() || identifier.len() > 255 || !identifier.contains('.') ||
        identifier.split('.').any(|part| part.is_empty() ||
            !part.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'-' || c == b'_')) {
        return Err("Invalid application data location.".to_owned());
    }
    Ok(home.join("Library/Application Support").join(identifier))
}

pub fn cli(action: &str, identifier: &str) -> Result<Value, String> {
    if !cfg!(target_os = "macos") {
        return Err("This bundled profile runs on an Apple Silicon Mac.".to_owned());
    }
    let home = std::env::var_os("HOME").ok_or("No user home directory was found.")?;
    let root = cli_data_directory(Path::new(&home), identifier)?;
    let machine = VirtualMachine::default();
    match action {
        "--run-meilis" => VirtualMachine::resume(&root),
        "--example-virtual" => super::phone::example(&root),
        "--prepare-virtual" => machine.prepare(&root),
        "--check-virtual" => machine.launch(&root, Viewport::Headless),
        "--open-virtual" => machine.launch(&root, Viewport::Desktop),
        "--open-portrait" => machine.launch(&root, Viewport::Portrait),
        _ => Err("Unknown virtual workflow argument.".to_owned()),
    }
}

#[cfg(test)]
mod tests {
    use super::cli_data_directory;
    use std::path::Path;

    #[test]
    fn cli_respects_bundle_identifier() {
        let home = Path::new("/private/test home, space");
        let production = cli_data_directory(home, "org.meilis.osbuilder").unwrap();
        let preview = cli_data_directory(home, "org.meilis.osbuilder.preview20261208").unwrap();
        assert_eq!(production, home.join("Library/Application Support/org.meilis.osbuilder"));
        assert_eq!(preview, home.join("Library/Application Support/org.meilis.osbuilder.preview20261208"));
        assert_ne!(production, preview);
        assert!(!preview.starts_with(&production));
    }

    #[test]
    fn cli_rejects_unsafe_data_locations() {
        for identifier in ["", "..", "org", ".org.foo", "org..foo", "org.foo.", "org/foo", "org\\foo", "org.foo/..", "org. foo", "org.\nfoo"] {
            assert!(cli_data_directory(Path::new("/private/test"), identifier).is_err());
        }
        assert!(cli_data_directory(Path::new("relative/home"), "org.meilis.osbuilder").is_err());
        assert!(cli_data_directory(Path::new("/private/test"), &format!("org.{}", "a".repeat(256))).is_err());
    }
}

pub fn mobile(data:&Path,action:&str,token:&str,json:&str)->Result<Value,String>{
    let source=SourceDirectory::new()?;
    let root=managed_directory(data)?;
    if action=="mind" {
        use std::io::Write;
        let out=Command::new("/usr/bin/swiftc").current_dir(&source.0)
            .args(["-parse-as-library","mind.swift","-o","mind"]).output().map_err(message("Нет Swift"))?;
        if !out.status.success(){return Err("Для локальных советов обновите инструменты Apple.".into())}
        let mut child=Command::new(source.0.join("mind")).stdin(Stdio::piped()).stdout(Stdio::piped())
            .spawn().map_err(message("Не удалось открыть помощника"))?;
        let _=child.stdin.take().unwrap().write_all(token.as_bytes());
        let text=child.wait_with_output().map_err(message("Нет ответа"))?;
        return Ok(serde_json::json!({"advice":diagnostic(&text.stdout,"Модель недоступна.")}))
    }
    if action=="reveal"||action=="os-file"{
        if token.len()!=64||!token.bytes().all(|c|c.is_ascii_hexdigit()){return Err("Неверный адрес сборки".into());}
        let file=root.join(if action=="os-file"{format!("MEILIS-OS-{}.zip",&token[..16])}else{format!("MEILIS-{}.apk",&token[..16])});
        if !file.is_file(){return Err("Соберите приложение повторно.".into());}
        Command::new("/usr/bin/open").arg("-R").arg(file).status().map_err(message("Не удалось открыть Finder"))?;
        return Ok(Value::Null)
    }
    fs::write(source.0.join("config.json"),json).map_err(message("Ошибка сохранения"))?;
    let result=Command::new("/usr/bin/python3").args(["-E","-s","-B"])
        .arg(source.0.join("android_pack.py")).arg(action).arg(root).arg(token)
        .output().map_err(message("Не удалось проверить Android"))?;
    if !result.status.success(){return Err(diagnostic(&result.stderr,"Ошибка сборки Android"))}
    serde_json::from_slice(&result.stdout).map_err(message("Нет ответа"))
}
