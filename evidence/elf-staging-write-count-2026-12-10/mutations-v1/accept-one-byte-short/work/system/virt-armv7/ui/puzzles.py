"""Deterministic puzzle assets. BFS minimises pushes. Sudoku counts solutions."""
import random
from collections import deque
from pathlib import Path
rng=random.Random(71861)
dirs=[-8,1,8,-1]
def solve(floor,boxes,goals,p,limit=5000):
    pending=deque([(frozenset(boxes),p,"",0)])
    seen=set()
    while pending and len(seen)<limit:
        boxes,p,moves,n=pending.popleft()
        if boxes==goals:return moves,n
        path={p:""};q=[p]
        for x in q:
            for i,d in enumerate(dirs):
                t=x+d
                if t in floor and t not in boxes and t not in path:
                    q.append(t);path[t]=path[x]+str(i)
        key=boxes,min(q)
        if key in seen:continue
        seen.add(key)
        for x in sorted(boxes):
            for i,d in enumerate(dirs):
                if x-d in path and x+d in floor and x+d not in boxes:
                    pending.append(((boxes-{x})|{x+d},x,moves+path[x-d]+str(i),n+1))
def sokoban():
    levels=[]
    cells=[8*y+x for y in range(1,7) for x in range(1,7)]
    # Tutorial starts with a straight two-push solution.
    floor=set(cells);goals={29};boxes={27};player=26
    while len(levels)<12:
        k=len(levels)
        if k:
            floor=set(cells)-set(rng.sample(cells,6))
            m=2 if k<8 else 3
            sel=rng.sample(sorted(floor),2*m+1)
            boxes=set(sel[:m]);goals=set(sel[m:2*m]);player=sel[-1]
            if any(x//8 in (1,6) or x%8 in (1,6) for x in boxes):continue
        sol=solve(floor,boxes,goals,player)
        if not sol or sol[1]<k//2+2:continue
        board="".join("#" if i not in floor else "$" if i in boxes else "." if i in goals else "@" if i==player else " " for i in range(64))
        levels.append((sol[1],board,sol[0]))
    return sorted(levels,key=lambda t:t[0])
group=[{j for j in range(81) if j!=i and (i//9==j//9 or i%9==j%9 or (i//27,i%9//3)==(j//27,j%9//3))} for i in range(81)]
def count(grid):
    def recur(limit):
        best=None
        for i,c in enumerate(grid):
            if c:continue
            values=set(range(1,10))-{grid[j] for j in group[i]}
            if not values:return 0
            if best is None or len(values)<len(best[1]):best=i,values
            if len(values)==1:break
        if not best:return 1
        i,values=best;total=0
        for v in values:
            grid[i]=v;total+=recur(limit-total)
            if total>=limit:break
        grid[i]=0
        return total
    return recur(2)
def sudoku(clues):
    perm=lambda:rng.sample(range(3),3)
    axis=lambda:[i*3+j for i in perm() for j in perm()]
    xs,ys,nums=axis(),axis(),rng.sample(range(1,10),9)
    grid=[nums[(3*r+r//3+c)%9] for r in ys for c in xs]
    answer=grid[:]
    for i in rng.sample(range(81),81):
        grid[i]=0
        if count(grid)!=1:grid[i]=answer[i]
        if grid.count(0)==81-clues:break
    assert count(grid)==1
    return "".join(map(str,grid)),"".join(map(str,answer))
if __name__=="__main__":
    levels=sokoban()
    print("Sokoban minimum pushes", [l[0] for l in levels],flush=True)
    grids=[sudoku(n) for n in (43,34,27) for _ in range(4)]
    # Keep the first twelve boards stable for existing saves.
    seen={board for board,_ in grids}
    for clues_needed,total in ((43,26),(34,26),(27,24)):
        for _ in range(total):
            while True:
                board,solution=sudoku(clues_needed)
                if board not in seen:
                    seen.add(board)
                    grids.append((board,solution))
                    break
    assert len(grids)==len(seen)==88
    print("Sudoku unique puzzles, clues",[81-g[0].count("0") for g in grids])
    with Path(__file__).with_name("levels.h").open("w") as out:
        for name,values in (("warehouses",[l[1] for l in levels]),("walks",[l[2] for l in levels]),("clues",[l[0] for l in grids]),("answers",[l[1] for l in grids])):
            if name=="walks":out.write("#ifdef MEILIS_PUZZLE_TEST\n")
            out.write("static const char *const "+name+"[]={\n"+",\n".join('"'+v+'"' for v in values)+"\n};\n")
            if name=="walks":out.write("#endif\n")
