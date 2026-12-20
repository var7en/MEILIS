(async()=>{
 const ipc=window.__TAURI_INTERNALS__.invoke;
 const log=msg=>ipc('ui_test',{msg});
 const $=s=>document.querySelector(s);
 const delay=n=>new Promise(r=>setTimeout(r,n));
 async function until(check) {
   for(let j=0;j<250;j++){if(check())return;await delay(80)}
   throw Error("timeout "+check+" "+document.body.innerText);
 }
 const active=()=>$('.studio-run')&&!$('.studio-run').disabled;
 const slot=i=>$('[data-slot="'+i+'"]');
 const click=async el=>{el.click();await delay(140)};
 const bylabel=t=>Array.from(document.querySelectorAll('button')).find(e=>e.innerText.includes(t));
 async function drag(a,b){
   for (let [kind,el] of [[0,a],[1,b],[2,b]]) {
    let r=el.getBoundingClientRect();
    await log([kind,Math.round(r.left+r.width/2),Math.round(r.top+r.height/2)].join(' '));
    await delay(120);
   }
   await until(active);
 }
 async function create(name) {
   await click($('.studio header button'));
   const i=$('.project-editor input');
   Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,name);
   i.dispatchEvent(new Event('input',{bubbles:true}));
   await delay(100);await click($('.project-editor [type=submit]'));
   await until(()=>active()&&$('.studio select').selectedOptions[0].text===name);
   $('.toast button')?.click();
   await delay(200);
 }
 try {
   await until(active);
   await create('Мой телефон');
   await log("PASS project opens editor");
   await drag(slot(0),slot(13));
   await until(()=>slot(13).innerText==='Калькулятор');
   await log('PASS drag from home');
   await click(slot(13));
   await click(bylabel('Удалить'));
   await until(()=>active()&&!slot(13).innerText);
   await drag($('.studio-catalog button'),slot(13));
   await until(()=>slot(13).innerText==='Калькулятор');
   await log('PASS remove, drag from catalog');
   await click(bylabel('Чёрный'));await until(active);
   await log('3 0 0');await delay(600);
   await click(bylabel("+ Папка"));await until(active);
   await until(()=>slot(0).innerText.includes('Папка'));
   await drag(slot(1),slot(0));
   await until(()=>!slot(1).innerText);
   await click(slot(0));await until(()=>$('.folder-name'));
   const f=$('.folder-name');f.focus();f.value='Личное';f.blur();
   await until(()=>active()&&slot(0).innerText==='Личное');
   await click(bylabel('Разобрать'));await until(()=>active()&&slot(0).innerText==='Часы');
   await drag(slot(0),slot(1));
   await until(()=>!slot(0).innerText);
   await log('PASS create, drag to, rename and unpack folder');
   await click($('.shade-open'));
   const slider=async (i,f)=>{
     const el=document.querySelectorAll('[role=slider]')[i];
     const b=el.getBoundingClientRect();
     const x=Math.round(b.left+b.width*f),y=Math.round(b.top+b.height/2);
     for(let k of [0,2]) {await log([k,x,y].join(' '));await delay(200)}
     await until(active);
     if(Math.abs(el.getAttribute('aria-valuenow')-f*100)>6)throw Error('slider '+el.getAttribute('aria-valuenow'));
   }
   await slider(0,.67);await slider(1,.5);
   const value=(await ipc('load_screen',{id:Number($('.studio select').value)})).effects;
   if(value[0]<60||value[1]<45)throw Error("range commit failed "+value);
   await click($('.studio-controls details summary'));
   const wheel=$('.hue-ring');
   wheel.scrollIntoView({block:'nearest'});await delay(200);
   const b=wheel.getBoundingClientRect();
   for(const k of [0,2])await log([k,Math.round(b.left+b.width*.05),Math.round(b.top+b.height/2)].join(" "));
   await delay(160);
   if($('.color-apply input[aria-label]').value==='#000000')throw Error("hue ring");
   await click($('.color-apply button'));await until(active);
   if((await ipc('load_screen',{id:Number($('.studio select').value)})).ink==='#000000')throw Error("color save");
   await log('PASS real sliders and hue wheel');
   await log('4 0 0');await delay(500);
   await click($('.studio-controls details summary'));await click(bylabel('Закрыть'));
   await click(slot(21));
   if(bylabel('Удалить')||!$('.studio-detail').innerText.includes('Удалить нельзя'))throw Error("Store unprotected");
   await click($('.studio-detail summary'));
   await click($('.studio-detail details .studio-tools button'));await until(active);
   if(!slot(21).querySelector('img'))throw Error("monogram");
   await log("PASS local icon generator");
   const c=document.createElement("canvas");c.width=64;c.height=64;
   const g=c.getContext("2d");g.fillStyle="#1888ab";g.fillRect(4,4,56,56);
   const file=new File([await new Promise(res=>c.toBlob(res))],"own.png",{type:"image/png"});
   const data=new DataTransfer();data.items.add(file);
   const input=$('input[type=file]');input.files=data.files;input.dispatchEvent(new Event('change',{bubbles:true}));
   await until(()=>active()&&slot(21).querySelector('img'));
   await log("PASS custom PNG in editor");
   await create('Второй');
   await click(bylabel("Только база"));await until(active);
   if(!slot(20).innerText.includes('Настройки')||!slot(23).innerText.includes('Магазин'))throw Error("base");
   await click(bylabel('Мои проекты'));
   const card=Array.from(document.querySelectorAll('.project-card')).find(c=>c.innerText.includes('Мой телефон'));
   await click(card.querySelector('button'));
   await until(()=>active()&&slot(13).innerText==='Калькулятор'&&slot(21).querySelector('img'));
   await log("PASS reopen and separate two projects");
   await click($('.studio-run'));
   await until(()=>active()&&$('.studio-note').innerText.includes("проверен"));
   await log("PASS image built and live");
   await delay(1700);window.dispatchEvent(new Event("focus"));
   await until(()=>$('.studio-import'));await click($('.studio-import'));
   await until(()=>active()&&slot(0).innerText==='Калькулятор');
   await log("PASS preview changes applied");
   await drag(slot(0),slot(1));
   await until(()=>slot(1).innerText==='Личное');
   await log("PASS icon on icon folder");
   await click($('.screen-options summary'));
   const form=$('.screen-options form');
   form.elements.x.value=40;form.elements.y.value=40;await click(form.querySelector('button'));
   await until(()=>active()&&slot(1599));
   await log("PASS 1600 cells");
   await click(bylabel('Отменить'));await until(()=>active()&&!slot(1599));
   await click(bylabel("Проверить телефон"));
   await until(()=>$('.device-row'));
   await click(bylabel("Подогнать сетку"));
   await until(()=>active()&&slot(31)&&!slot(32));
   await click(bylabel("Отменить"));await until(()=>active()&&!slot(31));
   await log("PASS fit previous layout to virtual device, undo");
   await click(bylabel("Проверить телефон"));
   await until(()=>$('.device-row'));
   await log("5 0 0");await delay(500);
   await click($(".android-demo summary"));
   await click(bylabel("Сохранить приложение Android"));
   await until(()=>$('.device-panel aside'));
   await log("PASS Android package from current project");
   await log("DONE");
 } catch(e){await log('FAIL '+e+' '+document.body.innerText)}
})();
