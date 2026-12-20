import type {Screen} from "./WorkspaceCanvas";
export function regrid(screen:Screen,w:number,h:number):Screen{
    const [cols,rows]=screen.grid;
    const slots=Array.from(screen.home.slice(1),c=>parseInt(c,36));
    const code=(id:number)=>id.toString(36).toUpperCase();
    const cells=Array(w*h).fill("0"),overflow:string[]=[];
    slots.forEach((app,i)=>{
      if(!app)return;
      const col=Math.round((i%cols)*(w-1)/Math.max(1,cols-1));
      const row=Math.round(Math.floor(i/cols)*(h-1)/Math.max(1,rows-1));
      const j=row*w+col;
      if(cells[j]==="0")cells[j]=code(app);else overflow.push(code(app));
    });
    overflow.forEach(c=>cells[cells.indexOf("0")]=c);
    return {...screen,grid:[w,h],home:screen.home[0]+cells.join("")};
}
