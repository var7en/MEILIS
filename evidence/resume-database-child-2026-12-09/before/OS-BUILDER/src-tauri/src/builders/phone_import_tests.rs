use super::*;
use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT:AtomicU64=AtomicU64::new(0);
struct Fixture { db:Connection, root:PathBuf, screen:Screen }
impl Fixture {
    fn new()->Self {
        let root=std::env::temp_dir().join(format!("meilis-import-{}-{}",std::process::id(),NEXT.fetch_add(1,Ordering::Relaxed)));
        std::fs::create_dir(&root).unwrap();
        std::fs::create_dir(root.join("virtual-armv7")).unwrap();
        let db=Connection::open_in_memory().unwrap();
        crate::storage::initialize_schema(&db).unwrap();
        db.execute_batch("INSERT INTO projects VALUES (1,'A','','mobile','a',1,1),(2,'B','','mobile','b',1,1)").unwrap();
        let screen=Screen{controls:Controls::default(),folders:folders(),effects:[0;4],home:format!("027{}","0".repeat(22)),ink:"#000000".into(),paper:"#ffffff".into(),lines:false,grid:grid(),nav:0,device:"private-device-label".into(),quick:quick(),notices:notices(),photo:"123456".repeat(24000),wall_on:false,icons:std::array::from_fn(|i|if i==0{"123456ff".repeat(4096)}else{String::new()})};
        screen.validate().unwrap();
        let json=serde_json::to_string(&screen).unwrap();
        db.execute("INSERT INTO phone_screens(id,config,session,snapshot) VALUES (1,?1,'test',?1),(2,?1,NULL,NULL)",[json]).unwrap();
        Self{db,root,screen}
    }
    fn fields(&self)->Vec<String> {
        format!("{} 0 0 0 0 - - 1 2700 1 31 31 0 4 6 1 2 75 123456",self.screen.home).split_whitespace().map(str::to_owned).collect()
    }
    fn line(&self)->String {format!("HOME4 {}",self.fields().join(" "))}
    fn write(&self,text:impl AsRef<[u8]>) {std::fs::write(self.root.join("virtual-armv7/test.serial.log"),text).unwrap();}
    fn incoming(&self)->Result<Option<Screen>,String> {incoming(&self.db,&self.root,1)}
    fn snapshot(&self)->String {
        self.db.query_row("SELECT group_concat(id||':'||config||':'||ifnull(session,'NULL')||':'||ifnull(snapshot,'NULL'),'|') FROM (SELECT * FROM phone_screens ORDER BY id)",[],|r|r.get(0)).unwrap()
    }
    fn reject(&self,text:&str) {
        let before=self.snapshot();let changes=self.db.total_changes();
        self.write(text);
        assert!(self.incoming().is_err(),"accepted malformed record: {text:?}");
        assert_eq!(self.snapshot(),before);assert_eq!(self.db.total_changes(),changes);
    }
}
impl Drop for Fixture {fn drop(&mut self){std::fs::remove_dir_all(&self.root).unwrap();}}

#[test]
fn strict_boolean_tokens() {
    let f=Fixture::new();
    for index in [7,9] {
        for token in ["2","true","false","-1","00","01","+1","١","🦀"] {
            let mut fields=f.fields();fields[index]=token.into();
            f.reject(&format!("HOME4 {}",fields.join(" ")));
        }
    }
    for outline in ["0","1"] {for wall in ["0","1"] {
        let mut fields=f.fields();fields[7]=outline.into();fields[9]=wall.into();
        f.write(format!("HOME4 {}",fields.join(" ")));
        let s=f.incoming().unwrap().unwrap();assert_eq!(s.lines,outline=="1");assert_eq!(s.wall_on,wall=="1");
    }}
}

#[test]
fn unknown_numeric_version_never_falls_back() {
    let f=Fixture::new();
    for tag in ["HOME0","HOME1","HOME5","HOME42","HOME04","HOME999999999999999999999"] {
        f.reject(&format!("{}\n{tag} {}\n",f.line(),f.fields().join(" ")));
    }
}

#[test]
fn truncated_newest_record_never_falls_back() {
    let f=Fixture::new();
    for tag in ["HOME2","HOME3","HOME4"] {for tail in [""," "," incomplete"] {
        f.reject(&format!("{}\n{tag}{tail}\n",f.line()));
    }}
}

#[test]
fn current_field_count_and_semantic_validation() {
    let f=Fixture::new();let fields=f.fields();
    for len in 0..19 {f.reject(&format!("HOME4 {}",fields[..len].join(" ")));}
    f.reject(&format!("{} extra",f.line()));
    for (index,token) in [(0,"027"),(1,"101"),(5,"2"),(6,"7"),(8,"2222"),(10,"128"),(11,"-1"),(12,"3"),(13,"0"),(14,"41"),(15,"3"),(16,"4"),(17,"101"),(18,"113456"),(18,"123459"),(18,"12345"),(18,"１２３４５６")] {
        let mut fields=f.fields();fields[index]=token.into();f.reject(&format!("HOME4 {}",fields.join(" ")));
    }
}

#[test]
fn legacy_counts_preserve_unspecified_fields() {
    let f=Fixture::new();
    for tag in ["HOME2","HOME3"] {for len in [7,8,12,13,15] {
        f.write(format!("{tag} {}",f.fields()[..len].join(" ")));
        let s=f.incoming().unwrap().unwrap_or_else(||f.screen.clone());
        assert!(s.controls==f.screen.controls);assert_eq!(s.lines,len>=8);assert_eq!(s.wall_on,len>=12);
        assert_eq!(s.icons,f.screen.icons);assert_eq!(s.photo,f.screen.photo);assert_eq!(s.device,f.screen.device);
    }}
    for tag in ["HOME2","HOME3"] {for len in [0,1,6,9,10,11,14,16,19] {
        f.reject(&format!("{tag} {}",f.fields()[..len].join(" ")));
    }}
}

#[test]
fn newest_record_and_prompt_crlf_no_change_precedence() {
    let f=Fixture::new();let before=f.snapshot();let changes=f.db.total_changes();
    f.write(format!("HOME4 bad\r\nmeilis> {}\r\nnoise\r\n",f.line()));
    let s=f.incoming().unwrap().unwrap();
    assert!(s.lines&&s.wall_on);assert_eq!(s.icons,f.screen.icons);assert_eq!(s.photo,f.screen.photo);
    assert_eq!(s.ink,f.screen.ink);assert_eq!(s.paper,f.screen.paper);assert_eq!(s.device,f.screen.device);
    assert_eq!(s.folders[0].title,f.screen.folders[0].title);
    let json=serde_json::to_string(&s).unwrap();
    f.db.execute("UPDATE phone_screens SET config=?1,snapshot=?1 WHERE id=1",[json]).unwrap();
    f.write(format!("{}\n{}\n",f.line().replace(" 75 "," 76 "),f.line()));
    assert!(f.incoming().unwrap().is_none());
    assert_ne!(f.snapshot(),before);assert_eq!(f.db.total_changes(),changes+1);
}

#[test]
fn ordinary_noise_and_empty_logs_are_not_records() {
    let f=Fixture::new();
    for text in ["","noise\n","HOMEWORK test\n","prefix HOME4 bad\n","HOME🦀 text\n"] {
        f.write(text);assert!(f.incoming().unwrap().is_none());
    }
}

#[test]
fn log_limits_utf8_and_eligibility() {
    let f=Fixture::new();
    let mut bytes=vec![b'x';2_000_000];
    f.write(&bytes);assert!(f.incoming().unwrap().is_none());
    bytes.push(b'x');f.write(&bytes);assert!(f.incoming().is_err());
    f.write([0xff,0xfe]);assert!(f.incoming().is_err());
    f.db.execute("UPDATE phone_screens SET session=NULL WHERE id=1",[]).unwrap();
    assert!(f.incoming().unwrap().is_none());
    f.db.execute("UPDATE phone_screens SET session='bad/session' WHERE id=1",[]).unwrap();
    assert!(f.incoming().is_err());
    f.db.execute("UPDATE phone_screens SET session='test',snapshot='{}' WHERE id=1",[]).unwrap();
    assert!(f.incoming().unwrap().is_none());
    assert!(incoming(&f.db,&f.root,2).unwrap().is_none());
}

#[test]
fn nonregular_and_symlink_logs_rejected() {
    let f=Fixture::new();let path=f.root.join("virtual-armv7/test.serial.log");
    std::fs::create_dir(&path).unwrap();assert!(f.incoming().is_err());std::fs::remove_dir(&path).unwrap();
    let target=f.root.join("target.log");std::fs::write(&target,f.line()).unwrap();
    #[cfg(unix)] {std::os::unix::fs::symlink(&target,&path).unwrap();assert!(f.incoming().is_err());}
}

#[test]
fn bounded_reader_handles_growth_short_reads_and_errors() {
    use std::io::{self,Read};
    struct Growth { read:usize }
    impl Read for Growth {
        fn read(&mut self,buf:&mut [u8])->io::Result<usize> {
            let n=buf.len().min(137);buf[..n].fill(b'x');self.read+=n;Ok(n)
        }
    }
    let mut growth=Growth{read:0};
    assert!(read_preview_text(&mut growth).is_err());
    assert_eq!(growth.read,2_000_001);
    assert_eq!(read_preview_text(&b"valid\n"[..]).unwrap(),"valid\n");
    assert_eq!(read_preview_text(&vec![b'x';2_000_000][..]).unwrap().len(),2_000_000);
    assert!(read_preview_text(&[0xff][..]).is_err());
    struct Failed;
    impl Read for Failed {fn read(&mut self,_:&mut [u8])->io::Result<usize>{Err(io::Error::other("read failed"))}}
    assert!(read_preview_text(Failed).unwrap_err().contains("read failed"));
}

#[test]
fn legacy_boolean_tokens_are_strict_too() {
    let f=Fixture::new();
    for tag in ["HOME2","HOME3"] {for len in [8,12,13,15] {for index in [7,9] {
        if index>=len {continue;}
        let mut fields=f.fields()[..len].to_vec();fields[index]="false".into();
        f.reject(&format!("{tag} {}",fields.join(" ")));
    }}}
}

#[test]
fn pure_parser_bounded_deterministic_corpus() {
    let f=Fixture::new();let mut base=f.screen.clone();base.icons=Default::default();base.photo.clear();
    let mut seed=0x0a71_2f93_55bd_0901u64;
    for i in 0..50_000 {
        let mut next=||{seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;seed};
        let mut text=if i%3==0 {f.line()} else {format!("HOME{} ",next()%8)};
        for _ in 0..next()%64 {text.push(char::from_u32((next()%0x110000) as u32).unwrap_or('�'));}
        if i%4==0 {text.push_str("\nmeilis> HOME4\n");}
        let result=parse_layout(&text,base.clone());
        if let Ok(Some(s))=result {
            s.validate().unwrap();assert_eq!(s.icons,base.icons);assert_eq!(s.photo,base.photo);
            assert_eq!(s.device,base.device);assert_eq!(s.ink,base.ink);assert_eq!(s.paper,base.paper);
        }
    }
    for i in 0..19 {
        for token in ["", "-", "256", "🦀", "0\0", "1e3", "9999999999999999999999999"] {
            let mut fields=f.fields();fields[i]=token.into();
            let _=parse_layout(&format!("HOME4 {}",fields.join(" ")),base.clone());
        }
    }
}

#[test]
fn explicit_import_rechecks_previous_and_log_transactionally() {
    let mut f=Fixture::new();f.write(f.line());
    let candidate=f.incoming().unwrap().unwrap();
    let before=f.snapshot();let changes=f.db.total_changes();
    f.write(format!("{}\nHOME5 bad\n",f.line()));
    assert!(import_preview(&mut f.db,&f.root,1,candidate.clone(),f.screen.clone()).is_err());
    assert_eq!(f.snapshot(),before);assert_eq!(f.db.total_changes(),changes);
    f.write(f.line().replace(" 75 "," 76 "));
    assert!(import_preview(&mut f.db,&f.root,1,candidate.clone(),f.screen.clone()).is_err());
    assert_eq!(f.snapshot(),before);assert_eq!(f.db.total_changes(),changes);
    f.write(f.line());let mut stale=f.screen.clone();stale.lines=true;
    assert!(import_preview(&mut f.db,&f.root,1,candidate.clone(),stale).is_err());
    assert_eq!(f.snapshot(),before);assert_eq!(f.db.total_changes(),changes);
    let other=read(&f.db,2).unwrap();
    import_preview(&mut f.db,&f.root,1,candidate.clone(),f.screen.clone()).unwrap();
    assert!(read(&f.db,1).unwrap()==Some(candidate.clone()));assert!(read(&f.db,2).unwrap()==other);
    assert_eq!(f.db.total_changes(),changes+1);
    assert!(f.incoming().unwrap().is_none());
    assert!(import_preview(&mut f.db,&f.root,1,candidate,f.screen.clone()).is_err());
    assert_eq!(f.db.total_changes(),changes+1);
}
