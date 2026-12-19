import {useState} from "react";
import type { PointerEvent } from "react";
import {useI18n} from "./i18n";
function hsv(color:string) {
  const [r,g,b]=[1,3,5].map(i=>parseInt(color.slice(i,i+2),16)/255);
  const v=Math.max(r,g,b),d=v-Math.min(r,g,b);
  const h=d===0?0:60*(v===r?(g-b)/d:v===g?2+(b-r)/d:4+(r-g)/d);
  return [(h+360)%360,v?d/v:0,v];
}
function hex([h,s,v]:number[]) {
  const channel=(n:number)=>{
    const k=(n+h/60)%6;
    return Math.round(255*v*(1-s*Math.max(0,Math.min(k,4-k,1)))).toString(16).padStart(2,"0");
  };
  return "#"+[5,3,1].map(channel).join("");
}
export default function ColorWheel({color,onApply}:{color:string;onApply:(hex:string)=>void}) {
  const {language}=useI18n();
  const [values,set]=useState(()=>hsv(color));
  const [raw,edit]=useState(color);
  const [h,s,v]=values;
  const wheel=hex([h,1,1]), theta=h*Math.PI/180;
  const clamp=(v:number)=>Math.min(1,Math.max(0,v));
  function update(next:number[]){set(next);edit(hex(next))}
  function handlers(ring:boolean) {
    function move(e:PointerEvent<HTMLDivElement>) {
      if(!e.currentTarget.hasPointerCapture(e.pointerId))return;
      const box=e.currentTarget.getBoundingClientRect();
      const x=(e.clientX-box.left)/box.width,y=(e.clientY-box.top)/box.height;
      if(ring) update([(Math.atan2(x-.5,.5-y)*180/Math.PI+360)%360,s||.6,v||.4]);
      else update([h,clamp(x),1-clamp(y)]);
    }
    return {onPointerDown:(e:PointerEvent<HTMLDivElement>)=>{e.currentTarget.setPointerCapture(e.pointerId);move(e)},
      onPointerMove:move};
  }
  const valid=/^#[0-9a-f]{6}$/i.test(raw);
  return <div className="color-selector">
    <div className="hue-wrap">
      <div className="hue-ring" {...handlers(true)}>
        <i style={{left:50+45*Math.sin(theta)+"%",top:50-45*Math.cos(theta)+"%",background:wheel}}/>
      </div>
      <div className="hue-square" style={{backgroundColor:wheel}} {...handlers(false)}>
        <i style={{left:100*s+"%",top:100*(1-v)+"%",background:hex(values)}}/>
      </div>
    </div>
    <div className="color-apply">
      <label><input type="color" value={hex(values)} onChange={e=>update(hsv(e.target.value))}/></label>
      <input aria-label="HEX" maxLength={7} value={raw} onChange={e=>{
        const v=e.target.value.toLowerCase();edit(v);
        if(/^#[0-9a-f]{6}$/.test(v))set(hsv(v));
      }} />
      <button disabled={!valid} onClick={()=>onApply(raw.toLowerCase())}>{language==="ru"?"Применить":"Apply"}</button>
    </div>
  </div>
}
