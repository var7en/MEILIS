use super::decode_resume_receipt;
use std::cell::Cell;
use std::io::{self, Read};
use std::rc::Rc;

#[test]
fn decoder_observation_bound_short_reads_and_errors() {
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
