import {regrid} from "./layout";
import {useState,useEffect} from "react";
import {invoke} from "@tauri-apps/api/core";
import type {Screen} from "./WorkspaceCanvas";

type Device={name:string;ok:boolean;status:string;token:string;virtual?:boolean};
function suggestion(d?:Device){
  const size=d?.status.match(/([0-9]+)x([0-9]+)/);
  if(!size)return 0;
  const w=Number(size[1]),h=Number(size[2]);
  return Math.max(4,Math.min(10,Math.round(3.6*Math.max(w,h)/Math.min(w,h))));
}
type Info={devices:Device[];adb:boolean};
type Build={artifact:string;sha256:string;installed?:string;launched?:boolean};
function request<T>(action:string,token="",id=0,screen?:Screen){
  return invoke<T>("mobile",{action,token,id,screen});
}
function useDevices(pause=false){
  const [info,set]=useState<Info>(),[error,fail]=useState("");
  useEffect(()=>{
    if(pause)return;
    let alive=true,clock:number;
    async function scan(){
      try{const result=await request<Info>("inspect");if(alive){set(result);fail("")}}
      catch{if(alive){set(undefined);fail("Не удалось проверить USB. Переподключите телефон.")}}
      if(alive)clock=window.setTimeout(scan,4000);
    }
    void scan();return()=>{alive=false;clearTimeout(clock)};
  },[pause]);
  return {info,error};
}
export function DeviceChoice({value,change}:{value:string;change:(s:string,rows:number)=>void}){
  const {info}=useDevices();
  const [manual,set]=useState(false);
  return <label className="field"><span>Для какого телефона</span>
    <select value={manual?"custom":value} onChange={e=>{const v=e.target.value;set(v==="custom");change(v==="custom"?"":v,suggestion(info?.devices.find(d=>d.name===v)))}}>
      <option value="">Определить при подключении</option>
      <option value="Android">Телефон с Android</option>
      {info?.devices.map(d=><option key={d.token} value={d.name}>{d.name} · {d.status}</option>)}
      <option value="custom">Указать модель вручную</option>
    </select>
    {manual&&<input value={value} maxLength={60} placeholder="Например, Pixel 8" onChange={e=>change(e.target.value,0)}/>}
    <small>Для найденного экрана подберём начальную сетку. Для модели, введённой вручную, останется стандартная сетка. Пока собственная ОС запускается на виртуальном телефоне.</small>
  </label>
}
export default function DevicePanel({id,screen,close,apply}:{id:number;screen:Screen;close:()=>void;apply:(s:Screen)=>Promise<void>}){
  const [pending,work]=useState(""),[failure,fail]=useState(""),[result,set]=useState<Build>();
  const [selected,pick]=useState(""),[question,ask]=useState(""),[answer,reply]=useState("");
  const {info,error}=useDevices(!!pending);
  const candidates=info?.devices.filter(d=>d.ok&&(!screen.device||screen.device==="Android"||screen.device===d.name))||[];
  const target=info?.devices.find(d=>d.token===selected&&d.ok)??(!selected&&candidates.length===1?candidates[0]:undefined);
  async function run(action:string){
    if(pending)return;
    work(action);fail("");
    try{
      if(action==="mind"){reply((await request<{advice:string}>("mind",question)).advice);return}
      if(action==="reveal"){await request("reveal",result!.sha256);return}
      const next=action==="install"&&target?{...screen,device:target.name}:screen;
      await apply(next);
      set(undefined);
      set(await request<Build>(action,target?.token||"",id,next));
    }catch(e){fail(String(e))}
    finally{work("")}
  }
  return <div className="modal-backdrop"><section role="dialog" aria-modal="true" className="modal device-panel">
    <button style={{float:"right"}} disabled={!!pending} onClick={close}>Закрыть</button>
    <h2>Подойдёт ли телефон для MEILIS OS?</h2>
    <p>Сейчас система проверена на виртуальном устройстве QEMU. При подключении телефона конструктор прочитает доступные сведения. Данные и система телефона останутся на месте.</p>
    <fieldset disabled={!!pending}>
      <h3>Подключите телефон по USB</h3>
      {screen.device&&<p>Цель проекта · {screen.device}</p>}
      {!info?<p>{error||"Ищем устройства…"}</p>:!info.devices.length?<p>Сейчас устройств не видно. Разблокируйте телефон и проверьте кабель.</p>:null}
      {info?.devices.map(d=><button key={d.token} className="device-row" aria-pressed={d.token===selected} onClick={async()=>{
        pick(d.token);try{await apply({...screen,device:d.name})}catch(e){fail(String(e))}
      }}>{screen.device===d.name?"✓ ":""}{d.name}<small>{d.status}</small></button>)}
      <p>Нажмите название, чтобы сохранить модель в проекте. На Android для чтения характеристик нужна отладка по USB и разрешение на телефоне.</p>
      {target&&suggestion(target)>0&&<button onClick={async()=>{
        try{await apply(regrid({...screen,device:target.name},4,suggestion(target)));close()}catch(e){fail(String(e))}
      }}>Подогнать сетку под {target.name} · 4 × {suggestion(target)}</button>}
      <h3>Установка собственной ОС пока недоступна</h3>
      <p>Ни для одной физической модели пока не проверены загрузка ядра, экран, связь и восстановление телефона. Установщик не меняет разделы устройства.</p>
      <details className="android-demo"><summary>Дополнительно · показать рабочий стол внутри Android</summary>
      <p>Это отдельная демонстрация. Собственного ядра MEILIS здесь нет. Требуется Android 8 или новее на ARM.</p>
      <h3>Приложение для демонстрации</h3>
      <p>Программа соберёт проект, проверит подпись и откроет MEILIS. Предыдущая сборка приложения на выбранном устройстве обновится. Новая раскладка заменит вид рабочего стола MEILIS.</p>
      {target&&<button className="device-primary" onClick={()=>run("install")}>Установить на {target.name}</button>}
      <button onClick={()=>run("apk")}>Сохранить приложение Android (.apk)</button>
      {result&&<aside role="status">
        <b>{result.installed?(result.launched?"Открыто на ":"Установлено. Откройте MEILIS на ")+result.installed:"Приложение готово. Перенесите файл на Android и откройте его."}</b>
        <button onClick={()=>run("reveal")}>Показать файл в Finder</button>
      </aside>}
      <h3>Выберите, что откроется после включения</h3>
      <p>Для обычного запуска нажмите значок MEILIS. Чтобы всегда видеть свой экран, откройте в MEILIS «Магазин → Приложения Android и каталоги → Главный экран Android». Там можно вернуть прежний экран.</p>
      <details><summary>О совместимости</summary>
        <p>Прошивки для реальных телефонов пока нет. Ядро MEILIS работает в окне проверки на Mac. Приложению нужны Android 8 или новее и процессор ARM.</p></details>
      </details>
      <details><summary>Спросить MEILIS Mind</summary><p>Локальные советы, если на Mac доступна модель Apple. Помощник не меняет настройки.</p>
        <input value={question} maxLength={600} onChange={e=>ask(e.target.value)} placeholder="Что откроется на телефоне?"/>
        <button disabled={!question.trim()} onClick={()=>run("mind")}>Спросить</button><p>{answer}</p></details>
      {pending&&<p role="status">{pending==="mind"?"Проверяем локальную модель…":"Собираем и проверяем. Дождитесь результата здесь."}</p>}
      {failure&&<div role="alert">{failure}</div>}
    </fieldset>
  </section></div>
}
