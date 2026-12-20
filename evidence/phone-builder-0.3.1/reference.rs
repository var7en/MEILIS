#[path = "@SOURCE@"]
mod rd;
extern "C"{
    fn start(mode:i32);
    fn can(a:i32,b:i32)->i32;
    fn forward(a:i32,b:i32,p:i32);
    fn done()->i32;
    fn get_piece(i:i32)->i32;
}
fn main(){unsafe{
    let mut seed=812345u64;
    for mode in 0..3{
        let mut count=0;
        for _ in 0..24{
            start(mode);
            let mut chess=rd::Chess::new();
            let mut ck=rd::Checkers::new(false);ck.free=mode==2;
            for _ in 0..120{
                count+=1;
                seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;
                let mut possible=[[false;64];64];
                let c=if mode==0 {chess.legal()} else {vec![]};
                let d=if mode!=0 {ck.moves()} else {vec![]};
                for m in &c{possible[m.from][m.to]=true;}
                for m in &d{possible[m.path[0]][m.path[1]]=true;}
                for i in 0..64{for j in 0..64{assert_eq!(can(i,j)==1,possible[i as usize][j as usize],"mode {} {} to {}",mode,i,j)}}
                if c.len()+d.len()==0{break}
                if mode==0{
                    let m=&c[seed as usize%c.len()];forward(m.from as i32,m.to as i32,m.promo.abs() as i32);chess.play(m);
                }else{
                    let m=&d[seed as usize%d.len()];
                    for x in m.path.windows(2){forward(x[0] as i32,x[1] as i32,0)}
                    assert!(done()!=0);ck.play(m);
                }
                let board=if mode==0 {chess.b}else{ck.b};
                for i in 0..64{assert_eq!(get_piece(i),board[i as usize] as i32)}
            }
        }
        println!("PASS RealDreamV2 mode {} positions {} legal first steps and complete sampled turns",mode,count);
    }
}}
