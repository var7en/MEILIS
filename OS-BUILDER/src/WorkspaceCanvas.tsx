import {regrid} from "./layout";
import DevicePanel from "./DevicePanel";
import ColorWheel from "./ColorWheel";
import { useEffect, useMemo, useRef, useState } from "react";
import type { CSSProperties, PointerEvent } from "react";
import { invoke } from "@tauri-apps/api/core";
import type { Project } from "./types";
import { useI18n } from "./i18n";

export type Screen = { controls:{style:number;material:number;strength:number;tiles:number[]};grid:number[];device:string;nav:number;notices:number[];photo:string;wall_on:boolean;quick:string;home:string; paper:string; ink:string; lines:boolean; icons:string[]; effects:number[]; folders:{title:string;items:string}[] };
export const initial:Screen = {controls:{style:0,material:0,strength:50,tiles:[1,2,3,4,5,6]},grid:[4,6],device:"",nav:0,notices:[31,31],photo:"",wall_on:false,quick:"2700", home:"04632"+"0".repeat(16)+"5701",paper:"#ffffff",ink:"#000000",lines:true,icons:Array(16).fill(""),effects:[0,0,0,0],folders:[1,2].map(i=>({title:"Папка "+i,items:""})) };
const appNames=["","Тесты","Настройки","Файлы","Калькулятор","Телефон","Часы","Магазин"];
const systemNames=["Пусто","Тема","Уведомления","Wi-Fi","Bluetooth","Звук","Устройство","Оформление","Править шторку"];
const systemSymbols=["+","◐","♧","◔","ᛒ","♪","▯","☷","☰"];
const extra=["Шахматы","Шашки","Календарь","СМС","Браузер","Сокобан","Судоку"];
const code=(id:number)=>id.toString(36).toUpperCase();
const decode=(ch:string)=>parseInt(ch,36);
const folderId=(id:number)=>id===8||id===9;
const essential=(id:number)=>id===7||id===2;

function preview(hex:string) {
  if(!hex) return "";
  const canvas=document.createElement("canvas");
  canvas.height=canvas.width=64;
  const ctx=canvas.getContext("2d")!;
  const rgba=ctx.createImageData(64,64);
  for(let i=0;i<rgba.data.length;i++) rgba.data[i]=parseInt(hex.slice(i*2,i*2+2),16);
  ctx.putImageData(rgba,0,0);
  return canvas.toDataURL();
}

async function iconFrom(file:File) {
  if(!["image/jpeg","image/png"].includes(file.type)||file.size>8*1024*1024)
    throw Error("Выберите PNG или JPEG до 8 МБ.");
  const img=await createImageBitmap(file);
  const canvas=document.createElement("canvas");
  canvas.height=canvas.width=64;
  const ctx=canvas.getContext("2d")!;
  const s=64/Math.max(img.width,img.height), w=img.width*s,h=img.height*s;
  ctx.drawImage(img,(64-w)/2,(64-h)/2,w,h);
  img.close();
  return encode(ctx);
}

function encode(ctx:CanvasRenderingContext2D) {
  return Array.from(ctx.getImageData(0,0,64,64).data,v=>v.toString(16).padStart(2,"0")).join("");
}

function monogram(label:string,bg:string,ink:string,round:boolean) {
  const canvas=document.createElement("canvas");
  canvas.width=canvas.height=64;
  const ctx=canvas.getContext("2d")!;
  ctx.fillStyle=ink;
  ctx.beginPath();ctx.roundRect(0,0,64,64,round?32:16);ctx.fill();
  ctx.fillStyle=bg;
  ctx.font="600 "+(label.length>1?25:35)+"px system-ui";
  ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(label,32,34,52);
  return encode(ctx);
}

type Props={project:Project|null; projects:Project[]; onOpen:(id:number)=>void; onNew:(copy?:Screen)=>void};
type Drag={id:number;x:number;y:number;pointer:number};
type Result={sha256:string;artifact:string};

export default function WorkspaceCanvas({project,projects,onOpen,onNew}:Props) {
  const {language}=useI18n();
  const l=(ru:string,en:string)=>language==="en"?en:ru;
  const id=project?.id??0;
  const [mobile,connect]=useState(false);
  const [screen,set]=useState<Screen>(initial);
  const [loaded,ready]=useState(false);
  const [pending,working]=useState("");
  const [circle,round]=useState(false);
  const [letter,title]=useState("");
  const [selected,select]=useState(0);
  const [error,fail]=useState("");
  const [result,done]=useState<Result>();
  const [incoming,offer]=useState<Screen|null>();
  const [colorFor,paint]=useState(0);
  const [pane,openPane]=useState(-1);
  const [temporary,slide]=useState<number[]>();
  const values=temporary??screen.effects;
  const names=appNames.concat(screen.folders.map(f=>f.title),extra);
  const inside=(app:number)=>screen.folders.findIndex(f=>f.items.includes(code(app)));
  const [undo,remember]=useState<Screen>();
  const [zoom,scale]=useState(0);
  const [fit,resize]=useState(.8);
  const stage=useRef<HTMLDivElement>(null);
  const saved=useRef<Screen|null>(null);
  const drag=useRef<Drag>();
  const [ghost,show]=useState<Drag>();
  const [hover,mark]=useState(-1);
  const images=useMemo(()=>screen.icons.map(preview),[screen.icons]);
  const [hour,tick]=useState(()=>new Date().getHours());
  useEffect(()=>{const timer=setInterval(()=>tick(new Date().getHours()),1000);return ()=>clearInterval(timer)},[]);
  const dark=screen.home[0]==="1"||(screen.home[0]==="2"&&(hour<7||hour>=20));
  const slots=Array.from(screen.home.slice(1),decode);
  const bg=dark?screen.ink:screen.paper,fg=dark?screen.paper:screen.ink;
  const ratio=zoom||fit;
  const [cols,rows]=screen.grid;
  const classic=cols===4&&rows===6;
  const wallpaper=useMemo(()=>{
    if(!screen.wall_on||!screen.photo)return "";
    const c=document.createElement("canvas");c.width=120;c.height=200;
    const ctx=c.getContext("2d")!,art=ctx.createImageData(120,200);
    for(let i=0;i<24000;i++){
      for(let j=0;j<3;j++)art.data[i*4+j]=parseInt(screen.photo.slice(6*i+2*j,6*i+2*j+2),16);
      art.data[i*4+3]=255;
    }
    ctx.putImageData(art,0,0);return c.toDataURL();
  },[screen.photo,screen.wall_on]);
  async function wall(file:File){
    if(!["image/jpeg","image/png"].includes(file.type)||file.size>8*1024*1024)throw Error("Выберите PNG или JPEG до 8 МБ.");
    const im=await createImageBitmap(file);
    const c=document.createElement("canvas");c.width=120;c.height=200;
    const ctx=c.getContext("2d")!,k=Math.max(120/im.width,200/im.height);
    ctx.drawImage(im,60-im.width*k/2,100-im.height*k/2,im.width*k,im.height*k);im.close();
    const photo=Array.from(ctx.getImageData(0,0,120,200).data,(v,i)=>i%4===3?"":v.toString(16).padStart(2,"0")).join("");
    return {...screen,photo,wall_on:true};
  }
  function cell(i:number):CSSProperties{
    if(classic)return {left:120*(i%4),top:i>=20?640:64+112*Math.floor(i/4)};
    const w=480/cols,h=688/rows,k=Math.min(1,w/120,h/112);
    return {left:w*(i%cols+.5)-60,top:64+h*(Math.floor(i/cols)+.5)-56,transform:"scale("+k+")"};
  }
  function reshape(w:number,h:number){
    if(!Number.isInteger(w)||!Number.isInteger(h)||w<1||w>40||h<1||h>40||w*h<16){fail("Сторона от 1 до 40. Нужно хотя бы 16 мест для приложений.");return}
    openPane(-1);select(0);scale(0);void update(regrid(screen,w,h));
  }
  useEffect(()=>{
    const el=stage.current!;
    let start=0;
    const gesture=(e:Event)=>{
      e.preventDefault();
      if(e.type==="gesturestart")start=el.querySelector(".studio-size")!.getBoundingClientRect().width/480;
      else scale(Math.min(12,Math.max(.45,start*(e as Event&{scale:number}).scale)));
    };
    el.addEventListener("gesturestart",gesture);el.addEventListener("gesturechange",gesture);
    return ()=>{el.removeEventListener("gesturestart",gesture);el.removeEventListener("gesturechange",gesture)};
  },[]);
  const blocked=!loaded||!!pending;
  useEffect(()=>title(names[selected]?.[0]||""),[selected]);
  const descriptions=language==="ru" ?
    ["","Проверки ядра hello и longcalc.","Цвета, расположение и состояние памяти.","Встроенные документы и просмотр файлов Mac.","Четыре действия с округлением до четырёх знаков.","Можно набрать номер. В виртуальном устройстве нет модема.","Местное время, секундомер до миллисекунд и будильник.","Встроенные приложения. Без загрузки из сети.","","","Два уровня бота, выбор стороны, подсказки и игра вдвоём.","Бот или два игрока. Русские шашки, поддавки и свободная игра.","Одно напоминание до закрытия окна.","Можно ввести номер и текст. В QEMU нет мобильной сети.","Открывает адрес HTTPS в браузере Mac. Встроенного сетевого браузера в ядре пока нет.","Толкайте ящики на отмеченные клетки. 12 уровней.","88 задач, заметки и подсказки."] :
    ["","Kernel checks hello and longcalc.","Colors, layout and memory.","Two read-only files.","Four decimal places.","Dial pad only. Calls unavailable.","Start, pause and reset.","Built-in apps only. Offline.","","","Local chess.","Local draughts.","One reminder per session.","Draft only.","Mac browser.","12 warehouses.","88 Sudoku puzzles."];

  useEffect(()=>{
    invoke<Screen|null>("load_screen",{id}).then(v=>{saved.current=v;set(v||initial);ready(true);}).catch(e=>fail(String(e)));
    const observer=new ResizeObserver(([entry])=>{
      resize(Math.max(.45,Math.min(1.3,(entry.contentRect.width-22)/480,(entry.contentRect.height-20)/800)));
    });
    observer.observe(stage.current!);
    return ()=>observer.disconnect();
  },[id]);

  useEffect(()=>{
    if(blocked)return;
    let alive=true;
    const check=()=>invoke<Screen|null>("preview_changes",{id}).then(v=>{if(alive)offer(v)}).catch(e=>{if(alive)fail(String(e))});
    void check(); window.addEventListener("focus",check);
    return ()=>{alive=false;window.removeEventListener("focus",check)};
  },[id,blocked,screen]);

  async function save(next:Screen) {
    await invoke("save_screen",{id,screen:next,previous:saved.current});
    saved.current=next;
  }
  async function update(change:Screen|Promise<Screen>, imported=false) {
    if(blocked)return;
    working("save");fail("");
    try {
      const next=await change;
      if(imported) {
        await invoke("import_screen",{id,screen:next,previous:saved.current});
        saved.current=next;
      } else await save(next);
      remember(screen);set(next);offer(null);done(undefined);
    } catch(e){fail(String(e))}
    finally {working("");slide(undefined)}
  }
  async function build() {
    working("build");fail("");done(undefined);
    try {
      await save(screen);
      done(await invoke<Result>("build_screen",{id,screen}));
    } catch(e){fail(String(e))}
    finally{working("")}
  }
  function place(app:number,index:number) {
    const from=slots.indexOf(app);
    if(index>=0&&from===index)return;
    if(index<0 && essential(app))return;
    const next=slots.slice(), folders=screen.folders.map(f=>({...f}));
    const group=inside(app);
    if(group>=0) folders[group].items=folders[group].items.replace(code(app),"");
    const other=next[index];
    const canGroup=(v:number)=>v>0&&!folderId(v)&&!essential(v);
    if(index>=0&&canGroup(other)&&canGroup(app)&&(!next.includes(8)||!next.includes(9))) {
      const folder=next.includes(8)?9:8;
      folders[folder-8].items=code(other)+code(app);
      if(from>=0)next[from]=0;
      next[index]=folder;
    } else if(index>=0&&folderId(other)&&canGroup(app)) {
      if(folders[other-8].items.length===5){fail(l("В папке уже пять значков.","Folder is full."));return}
      folders[next[index]-8].items+=code(app);
      if(from>=0)next[from]=0;
    } else {
      if(from>=0) next[from]=index<0?0:next[index];
      else if(index>=0&&next[index]) next[next.indexOf(0)]=next[index];
      if(index>=0) next[index]=app;
    }
    void update({...screen,quick:index<0?screen.quick.replace(code(app),"0"):screen.quick,folders,home:screen.home[0]+next.map(code).join("")});
    select(0);
  }
  function newFolder(){
    const folder=slots.includes(8)?9:8;
    const next=slots.slice();
    const group=selected>0&&!folderId(selected)&&!essential(selected)&&slots.includes(selected)?selected:0;
    next[next.indexOf(group)]=folder;
    const folders=screen.folders.map((f,i)=>i===folder-8?{...f,items:group?code(group):""}:f);
    void update({...screen,home:screen.home[0]+next.map(code).join(""),folders});
    select(folder);openPane(-1);
  }
  function unpack(){
    const next=slots.slice(),i=slots.indexOf(selected);
    next[i]=0;
    const folders=screen.folders.map((f,n)=>{
      if(n!==selected-8)return f;
      Array.from(f.items,decode).forEach((id,j)=>{next[j?next.indexOf(0):i]=id});
      return {...f,items:""};
    });
    void update({...screen,folders,home:screen.home[0]+next.map(code).join("")});select(0);
  }
  function slideAt(e:PointerEvent<HTMLSpanElement>,index:number,commit:boolean) {
    if(!e.currentTarget.hasPointerCapture(e.pointerId))return;
    const r=e.currentTarget.getBoundingClientRect();
    effects(index,Math.max(0,Math.min(100,Math.round((e.clientX-r.left)*100/r.width))),commit);
  }
  function effects(i:number,n:number,commit:boolean){
    const next=values.slice();next[i]=n;
    if(commit)void update({...screen,effects:next});
    else slide(next);
  }
  function click(app:number,index:number) {
    if(index>=0 && selected && app!==selected) place(selected,index);
    else select(app===selected?0:app);
  }
  function finish(){drag.current=undefined;show(undefined);mark(-1)}
  function target(e:PointerEvent){
    const cell=document.elementFromPoint(e.clientX,e.clientY)?.closest("[data-slot]");
    return cell ? Number(cell.getAttribute("data-slot")) : -1;
  }
  function handlers(app:number,index=-1){
    return {
      onPointerDown:(e:PointerEvent<HTMLButtonElement>)=>{
        if(pane!==-1)openPane(-1);
        if(blocked||!e.isPrimary||e.button!==0)return;
        drag.current={id:app,pointer:e.pointerId,x:e.clientX,y:e.clientY};
        e.currentTarget.setPointerCapture(e.pointerId);
      },
      onPointerMove:(e:PointerEvent)=>{
        const d=drag.current;
        if(d?.pointer!==e.pointerId||!app||Math.hypot(e.clientX-d.x,e.clientY-d.y)<6)return;
        show({...d,x:e.clientX,y:e.clientY});mark(target(e));
      },
      onPointerUp:(e:PointerEvent)=>{
        const d=drag.current;
        if(d?.pointer!==e.pointerId)return;
        if(Math.hypot(e.clientX-d.x,e.clientY-d.y)<6)click(app,index);
        else if(app&&target(e)>=0)place(app,target(e));
        finish();
      },
      onLostPointerCapture:finish,
      onClick:(e:React.MouseEvent)=>{if(e.detail===0)click(app,index)}
    };
  }
  function symbol(app:number) {
    if(folderId(app)&&!screen.lines)return <span className="studio-symbol folder-art"/>;
    return images[app-1] ? <img draggable={false} className="studio-art" alt="" src={images[app-1]} /> :
      <span className="studio-symbol"><i style={{WebkitMaskImage:"url(/symbols/"+app+".png)"}} /></span>;
  }
  function setIcon(pixels:string) {
    const icons=screen.icons.slice();
    icons[selected-1]=pixels;
    return {...screen,icons};
  }

  return <section className={"studio"+(screen.lines?" lines":"")} onPaste={e=>{
    const file=e.clipboardData.files[0];
    if(file&&selected>0&&!folderId(selected)&&!blocked) {e.preventDefault();void update(iconFrom(file).then(setIcon))}
  }} style={{"--paper":bg,"--ink":fg} as CSSProperties}>
    <header>
      <select aria-label={l("Проект","Project")} disabled={blocked} value={id} onChange={e=>onOpen(Number(e.target.value))}>
        <option value="0">{l("Мой экран · черновик","My screen · draft")}</option>
        {projects.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}
      </select>
      <button disabled={blocked} onClick={()=>onNew(project?undefined:screen)}>{project?l("+ Новый проект","+ New project"):l("Назвать и сохранить","Name and save")}</button>
      <span className="studio-gap" />
      <button className="studio-run" disabled={blocked} onClick={build}>
        {pending==="build"?l("Собираем и проверяем ОС…","Checking in QEMU…"):l("▶ Запустить MEILIS OS","▶  Build and open")}
      </button>
      <button disabled={blocked} onClick={()=>connect(true)}>Проверить телефон</button>
    </header>
    <div className="workflow-hint">
      {result?<><b>MEILIS OS запущена в отдельном окне.</b> <button onClick={()=>invoke("mobile",{action:"os-file",id,token:result.sha256}).catch(e=>fail(String(e)))}>Показать сборку в Finder</button></>
        :<>Расставьте значки. «Запустить MEILIS OS» соберёт и откроет вашу систему на виртуальном телефоне.</>}
    </div>
    {mobile&&<DevicePanel id={id} screen={screen} close={()=>connect(false)}
       apply={async next=>{await save(next);if(next!==screen){remember(screen);done(undefined);offer(null);set(next)}}}/>}
    {error&&<div className="studio-alert" role="alert">{error}<button onClick={()=>fail("")}>×</button></div>}
    {incoming&&<button className="studio-import" disabled={blocked} onClick={()=>{select(0);void update(incoming,true)}}>
      {l("Применить изменения из предпросмотра","Apply preview changes")}
    </button>}
    <div className="studio-columns">
      <section className="studio-stage">
        <div ref={stage} className="studio-scroll">
          <div className="studio-size" style={{width:480*ratio,height:800*ratio}}>
            <div className="studio-phone" style={{transform:"scale("+ratio+")"}}>
              {wallpaper&&<img className="wallpaper" src={wallpaper} alt=""/>}
              <button className="shade-open" onClick={()=>openPane(0)}>{l("Шторка","Shade")}</button>
              <span>MEILIS</span><span>{l("Редактор","Editor")}</span>
              {slots.map((app,i)=><button type="button" key={i} data-slot={i}
                aria-label={(names[app]||l("Пустое место","Empty slot"))+" "+(i+1)}
                className={"studio-cell"+((selected&&app===selected)||hover===i?" picked":"")}
                disabled={blocked} style={cell(i)} {...handlers(app,i)}>
                {app?<>{symbol(app)}<b>{names[app]}</b></>:<i className="point"/>}
              </button>)}
              {pane!==-1&&<div aria-hidden className="frost-clip" style={{top:pane===0?12:210,height:pane===0?744:548}}>
                <div style={{top:pane===0?-12:-210,filter:"blur("+values[pane+1]*0.14+"px)"}}>
                  {slots.map((app,i)=>app>0&&<span key={i} className="studio-cell" style={cell(i)}>
                    {symbol(app)}<b>{names[app]}</b>
                  </span>)}
                </div>
              </div>}
              {pane!==-1&&<div className="studio-glass" style={{
                top:pane===0?12:210,height:pane===0?744:548,
                background:bg+Math.round(255*(100-values[pane])/100).toString(16).padStart(2,"0"),

              }}>
                <div><b>{pane===0?"Шторка":"Оформление"}</b>
                  <button onClick={()=>openPane(-1)}>Закрыть</button></div>
                <div><button onClick={()=>pane===0?(openPane(-1),select(2)):update({...screen,home:(dark?"0":"1")+screen.home.slice(1)})}>
                  {pane===0?"Настройки":"Сменить фон"}</button>
                <button onClick={()=>pane===0?openPane(2):update({...screen,effects:[0,0,0,0],controls:{...screen.controls,material:0}})}>
                  {pane===0?"Оформление":"Без эффектов"}</button></div>
                {[0,1].map((j)=><label key={pane+j}>
                  {j?"Размытие":"Прозрачность"} <span>{values[pane+j]} %</span>
                  <span role="slider" className="effect-slider" tabIndex={0}
                    aria-label={j?"Размытие":"Прозрачность"} aria-valuenow={values[pane+j]}
                    aria-valuemin={0} aria-valuemax={100} aria-disabled={blocked}
                    onPointerDown={e=>{if(!blocked){e.currentTarget.setPointerCapture(e.pointerId);slideAt(e,pane+j,false)}}}
                    onPointerMove={e=>slideAt(e,pane+j,false)}
                    onPointerUp={e=>slideAt(e,pane+j,true)}
                    onPointerCancel={()=>slide(undefined)}
                    onKeyDown={e=>{
                      const key:Record<string,number>={ArrowRight:1,ArrowUp:1,ArrowDown:-1,ArrowLeft:-1,Home:-100,End:100};
                      if(e.key in key){e.preventDefault();effects(pane+j,Math.max(0,Math.min(100,values[pane+j]+key[e.key])),true)}
                    }}>
                    <i style={{width:values[pane+j]+"%"}} />
                  </span>
                </label>)}
                {pane===0&&<div className="quick-row">{Array.from(screen.quick,decode).map((k,i)=><button key={i}
                  onClick={()=>{openPane(-1);select(k||2)}}>{k?symbol(k):"+"}</button>)}</div>}
                {pane===0&&<div className="system-row">{screen.controls.tiles.map((tile,i)=><button key={i}
                  style={{borderRadius:screen.controls.style===2?8:22}} disabled={blocked||tile===0}
                  onClick={()=>{
                    if(tile===1)void update({...screen,home:(dark?"0":"1")+screen.home.slice(1)});
                    else if(tile===2){const on=screen.notices.some(v=>v&1);void update({...screen,notices:screen.notices.map(v=>on?v&~1:v|1)})}
                    else {openPane(-1);select(2);const controls=document.getElementById("system-controls") as HTMLDetailsElement|null;if(controls){controls.open=true;controls.scrollIntoView({block:"nearest"})}}
                  }}>
                  <span>{systemSymbols[tile]}</span><span>{systemNames[tile]}</span>
                  <small>{tile===1?(dark?"Ночь":"День"):tile===2?(screen.notices.some(v=>v&1)?"Включены":"Выключены"):[3,4,5].includes(tile)?"Недоступно":"Редактировать"}</small>
                </button>)}</div>}
                <button className="system-edit" onClick={()=>{openPane(-1);select(2);const controls=document.getElementById("system-controls") as HTMLDetailsElement|null;if(controls){controls.open=true;controls.scrollIntoView({block:"nearest"})}}}>
                  {pane===0?"Править системные плитки":"Стиль настроек и материал"}
                </button>
              </div>}
              {classic&&<div className="studio-dock"/>}
              {!!screen.nav&&<div className="nav-preview" style={{flexDirection:screen.nav===2?"row-reverse":"row"}}><span>Назад</span><span>Закрыть</span></div>}<div className="studio-bar"/>
            </div>
          </div>
        </div>
        <div className="studio-zoom">
          <button onClick={()=>scale(Math.max(.45,ratio/1.35))}>−</button>
          <span>{Math.round(ratio*100)}%</span><button onClick={()=>scale(Math.min(12,ratio*1.35))}>+</button>
          <button onClick={()=>scale(0)}>{l("Вписать","Fit")}</button>
          <button disabled={blocked||!undo} onClick={()=>{select(0);if(undo)void update(undo)}}>{l("↶ Отменить","↶ Undo")}</button>
        </div>
      </section>
      <fieldset disabled={blocked} className="studio-controls">
        <h2>{l("Главный экран","Home screen")}</h2>
        <p>{l("Перетащите значок на свободное место. Для папки положите одно приложение на другое.","Drag an app to any slot, or select it and tap a destination.")}</p>
        <div className="studio-catalog">
          {[4,6,12,5,13,3,14,1,10,11,15,16,2,7].map(app=><button key={app} className={selected===app?"chosen":""} {...handlers(app)}>
            {symbol(app)}<span>{names[app]}</span>{!slots.includes(app)&&inside(app)<0&&<strong>+</strong>}
          </button>)}
          <button disabled={slots.includes(8)&&slots.includes(9)} onClick={newFolder}>
            <span className="studio-symbol folder-art" /><span>{l("+ Папка","+ Folder")}</span>
          </button>
        </div>
        {folderId(selected) ? <div className="studio-detail">
          <button className="studio-x" onClick={()=>select(0)}>×</button>
          <input className="folder-name" key={names[selected]} aria-label={l("Имя папки","Folder name")}
            maxLength={8} defaultValue={names[selected]} onKeyDown={e=>{if(e.key==="Enter")e.currentTarget.blur()}}
            onBlur={e=>{
              const title=e.target.value.trim();
              e.target.value=names[selected];
              if(title===names[selected])return;
              const folders=screen.folders.map((f,n)=>n===selected-8?{...f,title}:f);
              void update({...screen,folders});
            }}/>
          <p>{l("Перетащите приложение на папку. Чтобы вынуть, нажмите его в строке ниже.","Drop an app onto the folder. Tap an item below to take it out.")}</p>
          <div className="studio-tools">
            {Array.from(screen.folders[selected-8].items,decode).map(app=><button key={app} onClick={()=>place(app,slots.indexOf(0))}>↑ {names[app]}</button>)}
            <button onClick={unpack}>{l("Разобрать папку","Unpack")}</button>
          </div>
        </div> : selected ? <div className="studio-detail">
          <button className="studio-x" onClick={()=>select(0)}>×</button>
          <h3>{names[selected]}</h3><p>{descriptions[selected]}</p>
          <div className="studio-tools">
            <label>{l("Свой значок…","Choose icon…")}
              <input type="file" hidden accept="image/png,image/jpeg" onChange={e=>{
                const file=e.target.files?.[0];e.target.value="";
                if(file)void update(iconFrom(file).then(setIcon));
              }}/>
            </label>
            {images[selected-1]&&<button onClick={()=>update(setIcon(""))}>{l("Стандартный","Default")}</button>}
            {essential(selected)?<span>{l("Удалить нельзя","Required")}</span>:
              <button onClick={()=>place(selected,(slots.includes(selected)||inside(selected)>=0)?-1:slots.indexOf(0))}>
                {(slots.includes(selected)||inside(selected)>=0)?l("Удалить","Remove"):l("Добавить","Add")}
              </button>}
          </div>
          <details key={selected}>
            <summary>{l("Создать значок или найти в сети","Create or find an icon")}</summary>
            <div className="studio-tools">
              <input className="folder-name" style={{width:62}} aria-label={l("Буквы","Letters")}
                maxLength={2} value={letter} onChange={e=>title(e.target.value)} />
              <select aria-label={l("Форма","Shape")} value={circle?"1":"0"} onChange={e=>round(e.target.value==="1")}>
                <option value="0">{l("Квадрат","Square")}</option><option value="1">{l("Круг","Circle")}</option>
              </select>
              <button disabled={!letter.trim()} onClick={()=>update(setIcon(monogram(letter,bg,fg,circle)))}>
                {l("Создать","Create")}</button>
            </div>
            <p>{l("Используются текущие цвета. Картинку из сети сохраните как PNG или JPEG и откройте через «Свой значок».","Uses current colors. Save a PNG or JPEG and choose it above.")}</p>
            <button onClick={()=>invoke("icon_gallery").catch(e=>fail(String(e)))}>{l("Значки Google в браузере ↗","Google icons in browser ↗")}</button>
          </details>
        </div>:<p>{l("Нажмите значок, чтобы заменить рисунок или удалить приложение. Настройки и Магазин остаются всегда.","Select an app to replace its icon or remove it. Settings and Store are always available.")}</p>}
        <h3>{l("Оформление","Appearance")}</h3>
        <div className="studio-tools">
          {["0","1","2"].map(v=><button key={v} aria-pressed={screen.home[0]===v} onClick={()=>update({...screen,home:v+screen.home.slice(1),ink:"#000000",paper:"#ffffff"})}>
            {v==="0"?l("◯ Белый","◯ White"):v==="1"?l("● Чёрный","● Black"):l("По времени","Automatic")}</button>)}
        </div>
        {screen.home[0]==="2"&&<small>{l("Светлый с 07:00 до 20:00 по местному времени","Light from 07:00 to 20:00 local time")}</small>}
        <div className="studio-tools" style={{marginTop:8}}>
          {[true,false].map(lines=><button key={String(lines)} aria-pressed={screen.lines===lines}
            onClick={()=>update({...screen,lines})}>{lines?l("Линии","Lines"):l("Плитки","Tiles")}</button>)}
          <button title={l("Сбросить оформление и оставить Настройки и Магазин","Restore monochrome core only")} onClick={()=>{select(0);openPane(-1);void update({...initial,grid:screen.grid,device:screen.device,nav:screen.nav,home:screen.home[0]+"0".repeat(slots.length-4)+"2007"})}}>
            {l("Только база","Core only")}</button>
        </div>
        <details><summary>{l("Свои цвета","Custom colors")}</summary>
          <div className="studio-tools">{[bg,fg].map((v,i)=><button key={i} aria-pressed={colorFor===i} onClick={()=>paint(i)}>
            <span className="paint-dot" style={{background:v}}/>{i?l("Текст и значки","Text and icons"):l("Фон","Background")}
          </button>)}</div>
          <ColorWheel key={colorFor+"-"+bg+fg} color={colorFor?fg:bg}
            onApply={color=>update({...screen,[Number(dark)===colorFor?"paper":"ink"]:color})}/>
        </details>
        <div className="studio-tools">
          {[0,2].map(i=><button key={i} aria-pressed={pane===i} onClick={()=>{select(0);openPane(pane===i?-1:i);stage.current?.scrollTo(0,i===0?0:200*ratio)}}>
            {i===0?l("Шторка","Shade"):l("Всплывающие окна","Popups")}</button>)}
        </div>
        {pane!==-1&&<p>{l("Двигайте ползунки на экране слева. Размытие видно, когда фон панели прозрачен.","Adjust the sliders on the left. Blur is visible through a transparent panel.")}</p>}
        <details id="system-controls" className="screen-options"><summary>Стиль настроек и материалы панелей</summary>
          <label>Компоновка настроек <select value={screen.controls.style} onChange={e=>update({...screen,controls:{...screen.controls,style:Number(e.target.value)}})}>
            <option value="0">MEILIS · список</option><option value="1">Apple-подобная · округлые строки</option><option value="2">Android-подобная · категории</option>
          </select></label>
          <label>Материал <select value={screen.controls.material} onChange={e=>update({...screen,controls:{...screen.controls,material:Number(e.target.value)}})}>
            {["Обычное стекло","Матовое стекло","Влажное стекло","Запотевшее стекло"].map((name,i)=><option key={i} value={i}>{name}</option>)}
          </select></label>
          <form key={screen.controls.strength} onSubmit={e=>{e.preventDefault();void update({...screen,controls:{...screen.controls,strength:Number(new FormData(e.currentTarget).get('strength'))}})}}>
            <label>Интенсивность · сохранено {screen.controls.strength} % <input name="strength" type="range" min="0" max="100" defaultValue={screen.controls.strength}/></label>
            <button type="submit">Применить интенсивность</button>
          </form>
          <p>Это компоновка собственной MEILIS OS, не установка iOS или Android. Цвета, значки и сетка не сбрасываются. Материал рисуется в гостевой ОС; точный вид проверяйте в QEMU.</p>
          <h3>Шесть системных плиток</h3>
          {screen.controls.tiles.map((v,i)=><label key={i}>Место {i+1}<select value={v} onChange={e=>{
            const tiles=screen.controls.tiles.slice(),next=Number(e.target.value),prev=tiles[i],other=tiles.indexOf(next);
            if(next&&other>=0)tiles[other]=prev;tiles[i]=next;void update({...screen,controls:{...screen.controls,tiles}});
          }}>
            {["Пусто","Тема","Уведомления","Wi-Fi","Bluetooth","Звук","Устройство","Оформление","Править шторку"].map((name,id)=><option key={id} value={id}>{name}</option>)}
          </select></label>)}
          <p>В шторке плитки можно переставлять перетаскиванием. Отсутствующие драйверы показываются как недоступные — включение Wi-Fi или Bluetooth не имитируется.</p>
        </details>
        <details className="screen-options"><summary>Сетка {cols} × {rows}, обои и управление</summary>
          <form key={cols+"x"+rows} onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget);reshape(Number(f.get("x")),Number(f.get("y")))}}>
            <label>Столбцы <input type="number" min="1" max="40" name="x" defaultValue={cols}/></label>
            <label>Ряды <input type="number" min="1" max="40" name="y" defaultValue={rows}/></label>
            <button type="submit">Применить сетку</button>
          </form>
          <p>При смене сетки значки займут ближайшие места. Для увеличения используйте + или разведите два пальца.</p>
          <select value={screen.nav} onChange={e=>update({...screen,nav:Number(e.target.value)})}>
            <option value="0">Жесты и полоска «Домой»</option><option value="1">Кнопки · Назад слева</option><option value="2">Кнопки · Назад справа</option>
          </select>
          <div className="studio-tools"><label>Фото для обоев<input hidden type="file" accept="image/png,image/jpeg" onChange={e=>{const file=e.target.files?.[0];if(file)void update(wall(file));e.target.value=""}}/></label>
            {screen.photo&&<button onClick={()=>update({...screen,photo:"",wall_on:false})}>Убрать фото</button>}</div>
          <h3>Четыре кнопки шторки</h3>
          {Array.from(screen.quick).map((v,i)=><select key={i} value={v} aria-label={"Кнопка "+(i+1)} onChange={e=>{
            const q=screen.quick.split(""),c=e.target.value,j=q.indexOf(c);
            if(c!=="0"&&j>=0)q[j]=v;q[i]=c;void update({...screen,quick:q.join("")});
          }}>
            <option value="0">Пусто</option>{names.map((name,k)=>k>0&&!folderId(k)&&(slots.includes(k)||inside(k)>=0)&&<option value={code(k)} key={k}>{name}</option>)}
          </select>)}
        </details>
        <div className="studio-note" role="status">
          <b>{result?l("Образ проверен в QEMU","Verified in QEMU"):pending==="save"?l("Сохраняем…","Saving…"):l("Виртуальный телефон · ARMv7","Virtual phone · ARMv7")}</b>
          <p>{l("В окне проверки нажимайте значки. Полоска внизу возвращает домой. После «Готово» вернитесь сюда и примените правки.","Tap icons in the preview. Tap the bottom bar to go home. Finish editing and return here to apply changes.")}</p>
          <p>{l("Ярлык «Запустить MEILIS OS» продолжит последнюю сборку с сохранёнными настройками. Повторная сборка здесь начинает с экрана редактора.","Offline store. Calls and physical installation are unavailable.")}</p>
          {result&&<details><summary>{l("Где лежит образ","Image location")}</summary><code>{result.artifact}</code></details>}
        </div>
      </fieldset>
    </div>
    {ghost&&<div className="studio-ghost" style={{left:ghost.x,top:ghost.y}}>{symbol(ghost.id)}</div>}
  </section>;
}
