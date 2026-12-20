use super::{decode_resume_receipt, read_resume_receipt};
use serde_json::{json, Value};
use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};

const LIMIT: usize = 65_536;
static NEXT: AtomicU64 = AtomicU64::new(0);
struct Fixture { root: PathBuf }
impl Fixture {
    fn new() -> Self {
        let root = std::env::temp_dir().join(format!("meilis-resume-{}-{}", std::process::id(), NEXT.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&root).unwrap();
        fs::write(root.join("unchanged.raw"), [0, 1, 2, 255]).unwrap();
        Self { root }
    }
    fn path(&self) -> PathBuf { self.root.join("last-screen.json") }
    fn valid() -> Value {
        json!({"sha256": "a".repeat(64), "session": "meilis-builder.Previous", "bank": "meilis-builder.Original", "tag": format!("MEILUI01{}", "b".repeat(64)), "artifact": "/private/Снимок, path/a.elf", "bundle": "/private/архив.zip", "pid": 123})
    }
    fn snapshot(&self) -> Vec<(String, Vec<u8>)> {
        let mut result: Vec<_> = fs::read_dir(&self.root).unwrap().map(|e| {
            let p=e.unwrap().path();
            let value=if p.is_symlink() { fs::read_link(&p).unwrap().to_string_lossy().as_bytes().to_vec() } else if p.is_dir() { b"directory".to_vec() } else { fs::read(&p).unwrap() };
            (p.file_name().unwrap().to_str().unwrap().to_string(),value)
        }).collect();
        result.sort();result
    }
    fn reject(&self, bytes: impl AsRef<[u8]>) {
        fs::write(self.path(), bytes).unwrap();
        let before=self.snapshot();
        assert!(read_resume_receipt(&self.path()).is_err(), "accepted malformed/oversized receipt");
        assert_eq!(self.snapshot(),before,"rejected receipt changed fixture");
    }
}
impl Drop for Fixture { fn drop(&mut self) { fs::remove_dir_all(&self.root).unwrap(); } }

#[test]
fn emitted_receipt_and_unknown_metadata_remain_compatible() {
    let f=Fixture::new();let mut v=Fixture::valid();
    v["futureMetadata"]=json!({"label":"Мейлис 🦀", "schemaVersion": 999, "nested":[1,true,null]});
    fs::write(f.path(),serde_json::to_vec(&v).unwrap()).unwrap();let before=f.snapshot();
    assert_eq!(read_resume_receipt(&f.path()).unwrap(),v);assert_eq!(f.snapshot(),before);
    assert_ne!(v["session"],v["bank"],"resumed receipts retain original bank");
}

#[test]
fn exact_size_boundary_stays_accepted() {
    let f=Fixture::new();
    for size in [LIMIT-1,LIMIT] {
        let v=Fixture::valid();let mut bytes=serde_json::to_vec(&v).unwrap();bytes.resize(size,b' ');
        fs::write(f.path(),bytes).unwrap();assert_eq!(read_resume_receipt(&f.path()).unwrap(),v);
    }
}

#[test]
fn oversized_receipts_are_rejected_without_writes() {
    let f=Fixture::new();
    for size in [LIMIT+1,LIMIT*16] {
        let mut bytes=serde_json::to_vec(&Fixture::valid()).unwrap();bytes.resize(size,b' ');f.reject(bytes);
    }
}

#[test]
fn non_objects_are_rejected() {
    let f=Fixture::new();for v in [json!(null),json!(false),json!(1),json!("text"),json!([])] { f.reject(serde_json::to_vec(&v).unwrap()); }
}

#[test]
fn consumed_fields_must_exist_and_be_strings() {
    let f=Fixture::new();
    for field in ["sha256","session","bank","tag"] {
        let mut v=Fixture::valid();v.as_object_mut().unwrap().remove(field);f.reject(serde_json::to_vec(&v).unwrap());
        for value in [json!(null),json!(1),json!(true),json!([]),json!({})] {
            let mut v=Fixture::valid();v[field]=value;f.reject(serde_json::to_vec(&v).unwrap());
        }
    }
}

#[test]
fn digest_and_tag_grammar_is_not_coerced() {
    let f=Fixture::new();
    for field in ["sha256","tag"] {
        for value in [String::new(),"a".repeat(63),"a".repeat(65),"A".repeat(64),"g".repeat(64),format!("MEILUI01{}", "B".repeat(64)),format!("MEILUI02{}", "b".repeat(64)),format!("{}\n", Fixture::valid()[field].as_str().unwrap()),"🦀".repeat(64)] {
            let mut v=Fixture::valid();v[field]=value.into();f.reject(serde_json::to_vec(&v).unwrap());
        }
    }
}

#[test]
fn session_and_bank_are_bounded_ascii_names() {
    let f=Fixture::new();
    for field in ["session","bank"] {
        for value in [String::new(),"meilis-builder".into(),"../other".into(),"meilis-builder/x".into(),"meilis-builder\\x".into(),"meilis-builder.🦀".into(),"meilis-builder.x\n".into(),"meilis-builder. x".into(),format!("meilis-builder{}", "x".repeat(81)),"meilis-builder.\0x".into()] {
            let mut v=Fixture::valid();v[field]=value.into();f.reject(serde_json::to_vec(&v).unwrap());
        }
        for suffix in ["x".to_string(),".-_AZaz09".into(),"x".repeat(80)] {
            let mut v=Fixture::valid();v[field]=format!("meilis-builder{suffix}").into();fs::write(f.path(),serde_json::to_vec(&v).unwrap()).unwrap();assert_eq!(read_resume_receipt(&f.path()).unwrap(),v);
        }
    }
}

#[test]
fn malformed_utf8_and_truncated_json_are_no_write() {
    let f=Fixture::new();let bytes=serde_json::to_vec(&Fixture::valid()).unwrap();
    for length in 0..bytes.len() { f.reject(&bytes[..length]); }
    for bytes in [vec![255,254],b"{broken}".to_vec(),b"{} trailing".to_vec()] { f.reject(bytes); }
}

#[test]
fn symlink_receipts_are_rejected() {
    let f=Fixture::new();let target=f.root.join("target.json");fs::write(&target,serde_json::to_vec(&Fixture::valid()).unwrap()).unwrap();
    #[cfg(unix)] {
        std::os::unix::fs::symlink(&target,f.path()).unwrap();let before=f.snapshot();assert!(read_resume_receipt(&f.path()).is_err());assert_eq!(f.snapshot(),before);
    }
}

#[test]
fn missing_directory_and_dangling_paths_fail() {
    let f=Fixture::new();assert!(read_resume_receipt(&f.path()).is_err());
    fs::create_dir(f.path()).unwrap();let before=f.snapshot();assert!(read_resume_receipt(&f.path()).is_err());assert_eq!(f.snapshot(),before);fs::remove_dir(f.path()).unwrap();
    #[cfg(unix)] {std::os::unix::fs::symlink(f.root.join("absent"),f.path()).unwrap();assert!(read_resume_receipt(&f.path()).is_err());}
}

#[test]
fn decoder_observation_bound_short_reads_and_errors() {
    use std::cell::Cell;
    use std::io::{self, Read};
    use std::rc::Rc;
    struct Probe { bytes: Vec<u8>, count: Rc<Cell<usize>>, chunk: usize, fail: Option<usize> }
    impl Read for Probe {
        fn read(&mut self, out: &mut [u8]) -> io::Result<usize> {
            let at=self.count.get();
            if self.fail.is_some_and(|end| at>=end) {return Err(io::Error::other("injected resume read error"));}
            let n=out.len().min(self.chunk).min(self.bytes.len()-at).min(self.fail.map_or(usize::MAX,|end|end-at));
            out[..n].copy_from_slice(&self.bytes[at..at+n]);self.count.set(at+n);Ok(n)
        }
    }
    let value=Fixture::valid();let original=serde_json::to_vec(&value).unwrap();
    for chunk in [1,7,4096] {
        for size in [original.len(),LIMIT,LIMIT+1,LIMIT*16] {
            let mut bytes=original.clone();bytes.resize(size,b' ');let count=Rc::new(Cell::new(0));
            let result=decode_resume_receipt(Probe{bytes,count:count.clone(),chunk,fail:None});
            assert_eq!(count.get(),size.min(LIMIT+1),"unbounded or silently truncated receipt read");
            if size<=LIMIT {assert_eq!(result.unwrap(),value);} else {assert!(result.unwrap_err().contains("65536-byte limit"));}
        }
        for end in [0,7,original.len()-1] {
            let count=Rc::new(Cell::new(0));
            let error=decode_resume_receipt(Probe{bytes:original.clone(),count:count.clone(),chunk,fail:Some(end)}).unwrap_err();
            assert!(error.contains("injected resume read error"));assert_eq!(count.get(),end);
        }
    }
}

#[test]
fn unused_paths_are_preserved_as_data_not_resolved() {
    let f=Fixture::new();let mut v=Fixture::valid();
    v["artifact"]=json!("../../never-open-this.elf");v["bundle"]=json!({"unused":"not a path"});v["pid"]=json!("not consumed");
    fs::write(f.path(),serde_json::to_vec(&v).unwrap()).unwrap();let before=f.snapshot();
    assert_eq!(read_resume_receipt(&f.path()).unwrap(),v);assert_eq!(f.snapshot(),before);
}

#[test]
fn ascii_grammar_matrix_matches_workflow() {
    for byte in 0u8..=127 {
        let c=char::from(byte);
        for field in ["sha256","tag"] {
            let mut v=Fixture::valid();
            let digest=c.to_string().repeat(64);
            v[field]=if field=="tag" {format!("MEILUI01{digest}")} else {digest}.into();
            let result=decode_resume_receipt(serde_json::to_vec(&v).unwrap().as_slice());
            assert_eq!(result.is_ok(),byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte),"{field} byte {byte}");
        }
        for field in ["session","bank"] {
            let mut v=Fixture::valid();v[field]=format!("meilis-builder{c}").into();
            let result=decode_resume_receipt(serde_json::to_vec(&v).unwrap().as_slice());
            assert_eq!(result.is_ok(),byte.is_ascii_alphanumeric() || b".-_".contains(&byte),"{field} byte {byte}");
        }
    }
}

#[test]
fn deeply_nested_metadata_fails_without_writes() {
    let f=Fixture::new();let mut bytes=serde_json::to_vec(&Fixture::valid()).unwrap();bytes.pop();
    bytes.extend_from_slice(b",\"unused\":");bytes.extend(std::iter::repeat_n(b'[',200));
    bytes.extend(std::iter::repeat_n(b']',200));bytes.push(b'}');f.reject(bytes);
}

#[test]
fn resume_source_validates_before_unpack_launch_and_database() {
    let source=include_str!("virtual_machine.rs");
    let body=source.split("    pub fn resume(data:&Path)").nth(1).unwrap().split("    fn start(").next().unwrap();
    let read=body.find("read_resume_receipt(&root.join(\"last-screen.json\"))?").unwrap();
    for effect in ["SourceDirectory::new()", "Self::open_saved_then(", "crate::storage::AppState::open("] {
        assert!(read<body.find(effect).unwrap(),"receipt validation must precede {effect}");
    }
}
