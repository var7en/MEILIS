use crate::storage::AppState;
use super::virtual_machine::VirtualMachine;
use rusqlite::{Connection,OptionalExtension,params};
use serde::{Serialize,Deserialize};
use serde_json::Value;
use std::sync::Arc;
use tauri::{State,Manager};

#[derive(Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Folder { title:String, items:String }

fn folders()->[Folder;2] {
    [1,2].map(|i|Folder{title:format!("Папка {i}"),items:String::new()})
}

#[derive(Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Controls {style:u8,material:u8,strength:u8,tiles:[u8;6]}
impl Default for Controls {
    fn default()->Self{Self{style:0,material:0,strength:50,tiles:[1,2,3,4,5,6]}}
}
impl Controls {
    fn valid(&self)->bool{
        self.style<=2&&self.material<=3&&self.strength<=100&&self.tiles.iter().all(|id|*id<=8&&(*id==0||self.tiles.iter().filter(|v|*v==id).count()==1))
    }
}

#[derive(Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Screen {
    #[serde(default)] controls:Controls,
    #[serde(default)]
    effects:[u8;4],
    #[serde(default="folders")]
    folders:[Folder;2],
    #[serde(default="quick")] quick:String,
    #[serde(default="notices")] notices:[u8;2],
    #[serde(default)] photo:String,
    #[serde(default)] wall_on:bool,
    #[serde(default="grid")] grid:[u8;2],
    #[serde(default)] nav:u8,
    #[serde(default)] device:String,
    home: String,
    ink: String,
    paper: String,
    #[serde(default)]
    lines:bool,
    #[serde(deserialize_with="read_icons")]
    icons:[String;16],
}

fn grid()->[u8;2]{[4,6]}
fn quick()->String{"2700".into()}
fn notices()->[u8;2]{[31;2]}
fn read_icons<'de,D:serde::Deserializer<'de>>(d:D)->Result<[String;16],D::Error> {
    let mut values=Vec::<String>::deserialize(d)?;
    if values.len()==7||values.len()==14 {values.resize(16,String::new());}
    values.try_into().map_err(|_|serde::de::Error::custom("wrong number of icons"))
}
fn id(c:u8)->usize {
    if c>=b'A' {(c-b'A'+10) as usize} else {(c-b'0') as usize}
}
fn hex(s:&str) -> bool {
    s.bytes().all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}

fn luminance(c:&str) -> Result<f64,String> {
    if c.len()!=7 || !c.starts_with('#') || !hex(&c[1..]) { return Err("Некорректный цвет".into()); }
    let mut total=0.05;
    for (i,w) in [0.2126,0.7152,0.0722].iter().enumerate() {
        let x=u8::from_str_radix(&c[1+i*2..3+i*2],16).unwrap() as f64/255.;
        total+=w * if x<=0.04045 { x/12.92 } else { ((x+0.055)/1.055).powf(2.4) };
    }
    Ok(total)
}

impl Screen {
    fn validate(&self) -> Result<(),String> {
        if !self.controls.valid(){return Err("Проверьте стиль, материал и системные плитки".into());}
        if self.quick.len()!=4 || self.quick.bytes().any(|c|!b"01234567ABCDEFG".contains(&c) || (c!=48&&self.quick.bytes().filter(|q|*q==c).count()>1)) ||
           self.notices.iter().any(|n|*n>=128) || (!self.photo.is_empty()&&(self.photo.len()!=144000||!hex(&self.photo))) {
            return Err("Проверьте обои, уведомления и кнопки шторки".into());
        }
        let h=self.home.as_bytes();
        if self.device.len()>256||self.nav>2||self.grid.iter().any(|n|*n==0||*n>40)||h.len()<17||h.len()!=1+self.grid[0] as usize*self.grid[1] as usize || !matches!(h[0],b'0'|b'1'|b'2') {return Err("Неверный размер экрана".into());}
        let mut seen=[false;17];
        for c in &h[1..] {
            if *c==b'0' {continue;}
            if !b"123456789ABCDEFG".contains(c) || seen[id(*c)] {
                return Err("Повтор или неизвестный значок".into());
            }
            seen[id(*c)]=true;
        }
        if !seen[2] || !seen[7] {return Err("Нельзя удалить Настройки или Магазин".into());}
        if self.effects.iter().any(|v| *v>100) {return Err("Значение вне диапазона".into());}
        for (k,folder) in self.folders.iter().enumerate() {
            if folder.title.trim().is_empty() || folder.title.chars().count()>8 ||
               !folder.title.chars().all(|c| c.is_ascii_alphanumeric() || matches!(c,'А'..='я'|'ё'|'Ё'|' '|'-')) {
                return Err("Имя папки до 8 знаков. Используйте буквы, цифры, пробел или дефис.".into())
            }
            if folder.items.len()>5 {return Err("В папке помещается пять приложений".into());}
            for app in folder.items.bytes() {
                if !seen[k+8] || !b"13456ABCDEFG".contains(&app) || seen[id(app)] {
                    return Err("Проверьте состав папки.".into());
                }
                seen[id(app)]=true;
            }
        }
        let a=luminance(&self.ink)?;
        let b=luminance(&self.paper)?;
        if a.max(b)/a.min(b)<4.5 {return Err("Текст сливается с фоном. Выберите более контрастные цвета.".into());}
        for icon in &self.icons {
            if !icon.is_empty() && (icon.len()!=32768 || !hex(icon)) {
                return Err("Значок должен содержать 64 × 64 пикселя".into());
            }
        }
        Ok(())
    }
}

fn err(e:impl std::fmt::Display)->String {e.to_string()}

fn read(db:&Connection,id:i64)->Result<Option<Screen>,String> {
    let exists:bool=db.query_row("SELECT ?1=0 OR EXISTS(SELECT 1 FROM projects WHERE id=?1)",[id],|r|r.get(0)).map_err(err)?;
    if !exists {return Err("Проект удалён".into());}
    let json:Option<String>=db.query_row("SELECT config FROM phone_screens WHERE id=?1",[id],|r|r.get(0)).optional().map_err(err)?;
    json.map(|s| {
        let screen:Screen=serde_json::from_str(&s).map_err(err)?;
        screen.validate()?;
        Ok(screen)
    }).transpose()
}

fn save(db:&mut Connection,id:i64,screen:&Screen,expected:Option<&Screen>)->Result<(),String> {
    screen.validate()?;
    let tx=db.transaction().map_err(err)?;
    let old=read(&tx,id)?;
    if old.as_ref()!=expected && old.as_ref()!=Some(screen) {
        return Err("Экран изменён в другом окне. Откройте проект заново.".into());
    }
    tx.execute("INSERT INTO phone_screens(id,config) VALUES (?1,?2)
        ON CONFLICT(id) DO UPDATE SET config=excluded.config",params![id,serde_json::to_string(screen).map_err(err)?]).map_err(err)?;
    tx.commit().map_err(err)
}

#[tauri::command]
pub fn load_screen(state:State<'_,AppState>,id:i64)->Result<Option<Screen>,String> {
    read(&*state.connection.lock().map_err(err)?,id)
}

#[tauri::command]
pub fn save_screen(state:State<'_,AppState>,id:i64,screen:Screen,previous:Option<Screen>)->Result<(),String> {
    save(&mut *state.connection.lock().map_err(err)?,id,&screen,previous.as_ref())
}

#[tauri::command]
pub async fn build_screen(app:tauri::AppHandle,id:i64,screen:Screen)->Result<Value,String> {
    tauri::async_runtime::spawn_blocking(move|| {
        let state=app.state::<AppState>();
        if read(&*state.connection.lock().map_err(err)?,id)?.as_ref()!=Some(&screen) {
            return Err("Сначала сохраните экран в проекте".into());
        }
        let json=serde_json::to_string(&screen).map_err(err)?;
        let result=app.state::<Arc<VirtualMachine>>().project(&state.app_data_dir,&json,true)?;
        let mut db=state.connection.lock().map_err(err)?;
        let tx=db.transaction().map_err(err)?;
        if read(&tx,id)?.as_ref()!=Some(&screen) {
            return Err("Открыт снимок до последних изменений. Соберите экран ещё раз.".into());
        }
        tx.execute("UPDATE phone_screens SET session=?1, snapshot=?2 WHERE id=?3",
           params![result["session"].as_str(),json,id]).map_err(err)?;
        if id!=0 {
            tx.execute("INSERT INTO build_runs(project_id,status,created_at) VALUES (?1,'verified-virtual',?2)",
                params![id,crate::storage::now_unix()]).map_err(err)?;
        }
        tx.commit().map_err(err)?;
        Ok(result)
    }).await.map_err(err)?
}

#[tauri::command]
pub fn preview_changes(state:State<'_,AppState>,id:i64)->Result<Option<Screen>,String> {
    let db=state.connection.lock().map_err(err)?;
    incoming(&db,&state.app_data_dir,id)
}

fn incoming(db:&Connection,dir:&std::path::Path,id:i64)->Result<Option<Screen>,String> {
    let row:Option<(String,String)>=db.query_row("SELECT session,snapshot FROM phone_screens
        WHERE id=?1 AND session IS NOT NULL AND config=snapshot",[id],|r|Ok((r.get(0)?,r.get(1)?))).optional().map_err(err)?;
    let Some((session,json))=row else{return Ok(None)};
    if !session.bytes().all(|b| b.is_ascii_alphanumeric() || b".-_".contains(&b)) {return Err("Ошибка имени сессии".into());}
    let path=dir.join("virtual-armv7").join(format!("{session}.serial.log"));
    let meta=std::fs::symlink_metadata(&path).map_err(err)?;
    if !meta.is_file() || meta.len()>2_000_000 {return Err("Ошибка журнала предпросмотра".into());}
    let file=std::fs::File::open(path).map_err(err)?;
    if !file.metadata().map_err(err)?.is_file() {return Err("Ошибка журнала предпросмотра".into());}
    let text=read_preview_text(file)?;
    parse_layout(&text,serde_json::from_str(&json).map_err(err)?)
}

fn read_preview_text(reader:impl std::io::Read)->Result<String,String> {
    use std::io::Read;
    let mut bytes=Vec::new();
    reader.take(2_000_001).read_to_end(&mut bytes).map_err(err)?;
    if bytes.len()>2_000_000 {return Err("Ошибка журнала предпросмотра".into());}
    String::from_utf8(bytes).map_err(err)
}

fn layout_bool(token:&str)->Result<bool,String> {
    match token {"0"=>Ok(false),"1"=>Ok(true),_=>Err("Неверный флаг предпросмотра".into())}
}

fn parse_layout(text:&str,mut screen:Screen)->Result<Option<Screen>,String> {
    for line in text.lines().rev() {
        let line=line.strip_prefix("meilis> ").unwrap_or(line);
        let mut words=line.split_whitespace();
        let Some(tag)=words.next() else {continue};
        let Some(version)=tag.strip_prefix("HOME").filter(|s|!s.is_empty()&&s.bytes().all(|b|b.is_ascii_digit())) else {continue};
        if !matches!(version,"2"|"3"|"4") {return Err("Неизвестная версия предпросмотра".into());}
        if words.clone().next().is_none() {continue;}
        let old=screen.clone();
        let mut fields:Vec<_>=words.take(20).collect();
        if version=="4" {
            if fields.len()!=19||fields[18].len()!=6||!fields[18].bytes().all(|v|v.is_ascii_digit()) {return Err("Неполная запись управления".into());}
            screen.controls=Controls{style:fields[15].parse().map_err(err)?,material:fields[16].parse().map_err(err)?,strength:fields[17].parse().map_err(err)?,tiles:fields[18].bytes().map(|v|v-b'0').collect::<Vec<_>>().try_into().map_err(|_|"Ошибка плиток")?};
            fields.truncate(15);
        }
        if fields.len()==15 {
            screen.grid=[fields[13].parse().map_err(err)?,fields[14].parse().map_err(err)?];
        }
        if fields.len()==15||fields.len()==13 {screen.nav=fields[12].parse().map_err(err)?;}
        if fields.len()==15||fields.len()==13||fields.len()==12 {
            screen.quick=fields[8].into();screen.wall_on=layout_bool(fields[9])?;
            for i in 0..2{screen.notices[i]=fields[10+i].parse().map_err(err)?;}
        }
        if fields.len()==15||fields.len()==13||fields.len()==12||fields.len()==8 {screen.lines=layout_bool(fields[7])?;}
        else if fields.len()!=7 {return Err("Неполная запись предпросмотра".into());}
        screen.home=fields[0].into();
        for i in 0..4 {screen.effects[i]=fields[i+1].parse().map_err(err)?;}
        for i in 0..2 {
            screen.folders[i].items=if fields[5+i]=="-" {String::new()} else {fields[5+i].into()};
        }
        screen.validate()?;
        if screen==old {return Ok(None);}
        return Ok(Some(screen));
    }
    Ok(None)
}

#[tauri::command]
pub fn import_screen(state:State<'_,AppState>,id:i64,screen:Screen,previous:Screen)->Result<(),String> {
    import_preview(&mut *state.connection.lock().map_err(err)?,&state.app_data_dir,id,screen,previous)
}

fn import_preview(db:&mut Connection,dir:&std::path::Path,id:i64,screen:Screen,previous:Screen)->Result<(),String> {
    let tx=db.transaction().map_err(err)?;
    if read(&tx,id)?!=Some(previous) || incoming(&tx,dir,id)?.as_ref()!=Some(&screen) {
        return Err("Предпросмотр изменился. Проверьте последние правки.".into())
    }
    tx.execute("UPDATE phone_screens SET config=?1,snapshot=?1 WHERE id=?2",
               params![serde_json::to_string(&screen).map_err(err)?,id]).map_err(err)?;
    tx.commit().map_err(err)
}

#[tauri::command]
pub fn icon_gallery()->Result<(),String> {
    // Deliberately no URL or command supplied by web content.
    let status=std::process::Command::new("/usr/bin/open").arg("https://fonts.google.com/icons").status().map_err(err)?;
    if status.success(){ Ok(()) } else { Err("Не удалось открыть каталог значков".into()) }
}

pub fn example(dir:&std::path::Path)->Result<Value,String> {
    use crate::project_manager::{self,ProjectInput};
    let name="MEILIS · Судоку 88";
    let state=AppState::open(dir.to_path_buf())?;
    let mut db=state.connection.lock().map_err(err)?;
    if project_manager::list(&db,&state.projects_dir())?.iter().any(|p|p.name==name) {
        return Err("Проект с таким именем уже есть. Данные оставлены без изменений.".into());
    }
    let mut screen=Screen{controls:Controls::default(),home:format!("246C8ABE3FG{}5D27","0".repeat(10)),ink:"#000000".into(),
        paper:"#ffffff".into(),lines:true,grid:grid(),nav:0,device:String::new(),quick:quick(),notices:notices(),photo:String::new(),wall_on:false,icons:Default::default(),folders:folders(),effects:[0;4]};
    screen.folders[0]=Folder{title:"Сервис".into(),items:"1".into()};
    screen.validate()?;
    let json=serde_json::to_string(&screen).map_err(err)?;
    let mut result=VirtualMachine::default().project(dir,&json,true)?;
    let project=project_manager::create(&mut db,&state.projects_dir(),ProjectInput {
        name:name.into(),description:"День и ночь. Игры, часы и календарь. Тесты находятся в папке «Сервис».".into(),
        target_kind:"mobile".into()
    })?;
    save(&mut db,project.id,&screen,None)?;
    db.execute("UPDATE phone_screens SET session=?1,snapshot=config WHERE id=?2",
               params![result["session"].as_str(),project.id]).map_err(err)?;
    db.execute("INSERT INTO build_runs(project_id,status,created_at) VALUES (?1,'verified-virtual',?2)",
               params![project.id,crate::storage::now_unix()]).map_err(err)?;
    result["id"]=project.id.into();
    Ok(result)
}

#[cfg(test)]
#[path = "phone_import_tests.rs"]
mod import_tests;

#[cfg(test)]
mod tests {
    use super::*;
    fn config()->Screen {
        Screen {controls:Controls::default(),folders:folders(),effects:[0;4],home:format!("04632{}5701","0".repeat(16)),ink:"#000000".into(),paper:"#ffffff".into(),lines:false,grid:grid(),nav:0,device:String::new(),quick:quick(),notices:notices(),photo:String::new(),wall_on:false,icons:Default::default()}
    }
    #[test]
    fn isolate_projects_and_reject_stale_saves() {
        let mut db=Connection::open_in_memory().unwrap();
        crate::storage::initialize_schema(&db).unwrap();
        db.execute_batch("INSERT INTO projects VALUES (1,'A','','mobile','a',1,1),(2,'B','','mobile','b',1,1)").unwrap();
        let a=config();
        let mut b=a.clone();
        b.home=format!("127{}","0".repeat(22));
        save(&mut db,1,&a,None).unwrap();
        save(&mut db,2,&b,None).unwrap();
        assert!(save(&mut db,1,&b,None).is_err());
        assert!(read(&db,1).unwrap()==Some(a));
        assert!(read(&db,2).unwrap()==Some(b));
        db.execute("DELETE FROM projects WHERE id=1",[]).unwrap();
        assert!(read(&db,1).is_err());
        assert_eq!(db.query_row("SELECT COUNT(*) FROM phone_screens",[],|r|r.get::<_,i64>(0)).unwrap(),1);
    }
    #[test]
    fn protect_core_and_validate_art() {
        let mut s=config();
        for c in ['2','7'] {
            s.home=config().home.replace(c,"0");
            assert!(s.validate().is_err());
        }
        s=config(); s.icons[0]="fa".into();
        assert!(s.validate().is_err());
        s=config(); s.ink=s.paper.clone();
        assert!(s.validate().is_err());
    }
    #[test]
    fn controls_defaults_validation_and_legacy_import() {
        let mut s=config();
        let mut json=serde_json::to_value(&s).unwrap();
        json.as_object_mut().unwrap().remove("controls");
        assert!(serde_json::from_value::<Screen>(json).unwrap().controls==Controls::default());
        for controls in [
            Controls{style:3,..Controls::default()},Controls{material:4,..Controls::default()},
            Controls{strength:101,..Controls::default()},Controls{tiles:[1,1,3,4,5,6],..Controls::default()},
            Controls{tiles:[0,2,3,4,5,9],..Controls::default()}
        ] {s.controls=controls;assert!(s.validate().is_err());}
        s.controls=Controls{style:2,material:3,strength:100,tiles:[0,0,3,4,5,6]};
        s.validate().unwrap();
        let root=std::env::temp_dir().join(format!("meilis-controls-{}-{}",std::process::id(),crate::storage::now_unix()));
        std::fs::create_dir_all(root.join("virtual-armv7")).unwrap();
        let db=Connection::open_in_memory().unwrap();
        crate::storage::initialize_schema(&db).unwrap();
        db.execute_batch("INSERT INTO projects VALUES (1,'A','','mobile','a',1,1)").unwrap();
        let json=serde_json::to_string(&s).unwrap();
        db.execute("INSERT INTO phone_screens(id,config,session,snapshot) VALUES (1,?1,'controls',?1)",[json]).unwrap();
        let path=root.join("virtual-armv7/controls.serial.log");
        let base=format!("{} 0 0 0 0 - -",s.home);
        std::fs::write(&path,format!("HOME2 {base}\n")).unwrap();
        assert!(incoming(&db,&root,1).unwrap().is_none());
        std::fs::write(&path,format!("HOME3 {base} 1 2700 0 31 31 0 4 6\n")).unwrap();
        let imported=incoming(&db,&root,1).unwrap().unwrap();
        assert!(imported.lines&&imported.controls==s.controls);
        std::fs::write(&path,format!("meilis> HOME4 {base} 0 2700 0 31 31 0 4 6 1 2 75 123456\n")).unwrap();
        let imported=incoming(&db,&root,1).unwrap().unwrap();
        assert!(imported.controls==Controls{style:1,material:2,strength:75,tiles:[1,2,3,4,5,6]});
        for tail in ["3 0 50 123456","0 4 50 123456","0 0 101 123456","0 0 50 113456","0 0 50 123459","0 0 50 12345"] {
            std::fs::write(&path,format!("HOME4 {base} 0 2700 0 31 31 0 4 6 {tail}\n")).unwrap();
            assert!(incoming(&db,&root,1).is_err());
        }
        std::fs::remove_dir_all(root).unwrap();
    }
    #[test]
    #[ignore = "runs the bundled local ARMv7 workflow and QEMU"]
    fn real_projects() {
        let root=std::env::temp_dir().join(format!("meilis-{}",std::process::id()));
        let vm=VirtualMachine::default();
        let run=|s:&Screen| {
            s.validate().unwrap();
            vm.project(&root,&serde_json::to_string(s).unwrap(),false).unwrap()["sha256"].clone()
        };
        let a=config();
        let mut b=a.clone();
        b.home=format!("17{}2","0".repeat(22));
        b.ink="#153752".into();
        b.icons[1]="19ede580".repeat(4096);
        let first=run(&a);
        assert_ne!(first,run(&b));
        b.home=format!("1789{}2","0".repeat(20));
        b.folders[0].items="456".into();
        b.folders[1].items="13".into();
        b.effects=[60,90,100,50];
        assert_ne!(first,run(&b));
        b.lines=true;b.photo="1254ea".repeat(24000);b.wall_on=true;b.quick="AC72".into();
        b.home=format!("2789ABCDE{}2","0".repeat(15));
        assert_ne!(first,run(&b));
        b.folders[1].items="13ACD".into();
        b.home=b.home.replace("A","0").replace("C","0").replace("D","0");
        assert_ne!(first,run(&b));
        b.controls=Controls{style:2,material:3,strength:75,tiles:[8,7,6,5,2,1]};
        assert_ne!(first,run(&b));
        b.grid=[40,40];b.nav=1;b.home.push_str(&"0".repeat(1576));
        assert_ne!(first,run(&b));
        b=config();b.grid=[4,4];b.home="0123456789ABCDEFG".into();
        assert_ne!(first,run(&b));
        assert_eq!(first,run(&a));
        std::fs::remove_dir_all(root).unwrap();
    }
}

#[tauri::command]
pub async fn mobile(app:tauri::AppHandle,id:i64,action:String,token:String,screen:Option<Screen>)->Result<Value,String>{
    tauri::async_runtime::spawn_blocking(move||{
        let state=app.state::<AppState>();
        if token.len()>3000{return Err("Слишком длинный запрос".into());}
        let build=matches!(action.as_str(),"apk"|"install");
        if build && (screen.is_none()||read(&*state.connection.lock().map_err(err)?,id)?!=screen) {
            return Err("Проект изменился. Откройте его заново.".into());
        }
        let result=super::virtual_machine::mobile(&state.app_data_dir,&action,&token,&serde_json::to_string(&screen).map_err(err)?)?;
        if build&&id!=0{
            let status=if result["installed"].is_string(){"android-installed"}else{"android-signed"};
            state.connection.lock().map_err(err)?.execute("INSERT INTO build_runs(project_id,status,created_at) VALUES (?1,?2,?3)",
              params![id,status,crate::storage::now_unix()]).map_err(err)?;
        }
        Ok(result)
    }).await.map_err(err)?
}
