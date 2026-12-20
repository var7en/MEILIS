from pathlib import Path
import subprocess,os
root=Path.cwd()
app=root/'OS-BUILDER'
td=app/'src-tauri'
paths=[td/'src/lib.rs',td/'src/builders/preview.m',td/'build.rs',td/'tauri.conf.json',app/'dist/index.html']
lib,helper,build,conf,index=paths
saved={p:p.read_text() for p in paths}
try:
 lib.write_text(saved[lib].replace('pub fn run()', '''#[tauri::command]
fn ui_test(msg:String) {
    eprintln!("{}",msg);
    if msg=="DONE" {std::process::exit(0);}
    if msg.starts_with("FAIL") {std::process::exit(3);}
    let nums:Vec<i32>=msg.split(' ').filter_map(|n|n.parse().ok()).collect();
    if nums.len()==3 {
        extern "C" { fn drive(kind:i32,x:i32,y:i32); }
        unsafe {drive(nums[0],nums[1],nums[2]);}
    }
}
pub fn run()''').replace('            desktop::commands::get_dashboard,','            ui_test,desktop::commands::get_dashboard,')
.replace('let app_data_dir = app.path().app_data_dir()?;', 'let app_data_dir=std::path::PathBuf::from(std::env::var("MEILIS_TEST_ROOT").unwrap());'))
 helper.write_text(saved[helper].replace('        started=true;', '''        started=true;
        int pts[][2]={{400,30},{180,441},{60,104},{400,30}};
        for(int i=0;i<4;i++){
            NSRect area=[self screenArea];
            NSPoint pt=NSMakePoint(area.origin.x+area.size.width*pts[i][0]/480,
                NSMaxY(area)-area.size.height*pts[i][1]/800);
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (i+2)*150000000),dispatch_get_main_queue(),^{[self tap:pt];});
        }
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW,1100000000),dispatch_get_main_queue(),^{[window close];});'''))
 build.write_text(saved[build].replace('    tauri_build::build();','    println!("cargo:rustc-link-arg='+str(root/'ui-driver.o')+'");\n    tauri_build::build();'))
 conf.write_text(saved[conf].replace('org.meilis.osbuilder','org.meilis.editor-test'))
 index.write_text(saved[index].replace('</body>','<script type="module" src="/test.js"></script></body>'))
 (app/'dist/test.js').write_bytes((root/'test.js').read_bytes())
 subprocess.run([Path.home()/'.cargo/bin/cargo','build','--offline','--features','tauri/custom-protocol'],cwd=td,check=True)
finally:
 for p in paths:p.write_text(saved[p])
 (app/'dist/test.js').unlink(missing_ok=True)
