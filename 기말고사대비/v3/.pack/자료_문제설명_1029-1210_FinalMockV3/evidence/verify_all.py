from itertools import permutations
from collections import Counter

# P1: linked tree, complete heap, directed arcs, one bubble pass, two slots, BST search.
n = 9
assert 2*n-(n-1) == 10
assert [i for i in range(1,14) if 2*i>13] == list(range(7,14))
edges = ['AC','BC','BD','CE','DE','EF']
assert sum(Counter(e[1] for e in edges).values()) == 6
b = [6,9,2,7]
for i in range(len(b)-1):
    if b[i]>b[i+1]: b[i],b[i+1]=b[i+1],b[i]
assert b==[6,2,7,9]
assert len({12%5,17%5})==1 and len([12,17])<=2
assert 64>50 and 64<70
print('P1: 10; 7..13; 6; 6,2,7,9; collision with capacity; right,left')

# P2: construct from postfix, then traverse and evaluate independently.
def tree(tokens):
    stack=[]
    for t in tokens.split():
        if t.isdigit(): stack.append(int(t))
        else:
            right,left=stack.pop(),stack.pop()
            stack.append((t,left,right))
    assert len(stack)==1
    return stack[0]
def inspect(t):
    if isinstance(t,int): return str(t),str(t),t
    op,l,r=t
    a,b,x=inspect(l)
    c,d,y=inspect(r)
    import operator
    return op+' '+a+' '+c,'('+b+op+d+')',{'-':operator.sub,'*':operator.mul,'+':operator.add}[op](x,y)
assert inspect(tree('9 4 - 2 3 + * 6 -'))==('- * - 9 4 + 2 3 6','(((9-4)*(2+3))-6)',19)
print('P2:',inspect(tree('9 4 - 2 3 + * 6 -')))

def topo(edges):
    left=set('ABCDEF')
    states=[]
    while left:
        ready=sorted(v for v in left if not any(a in left and b==v for a,b in edges))
        if not ready: break
        states.append(''.join(ready))
        left.remove(ready[0])
    return states,''.join(sorted(left))
assert [sum(b==v for a,b in edges) for v in 'ABCDEF']==[0,0,2,1,2,1]
assert topo(edges)==(['AB','B','CD','D','E','F'],'')
assert topo(edges+['FC'])==(['AB','B','D'],'CEF')
print('P3:',topo(edges),topo(edges+['FC']))

keys=[42,15,32,24,11,35,12]
units=sorted(keys,key=lambda v:v%10)
tens=sorted(units,key=lambda v:v//10)
assert units==[11,42,32,12,24,15,35] and tens==sorted(keys)
assert [v for v in reversed(units) if v//10==1]==[15,12,11]
print('P4:',units,tens)
keys=[1234,3412,2571,4016]
fold=[(x//100+x%100)%11 for x in keys]
div=[x%11 for x in keys]
assert fold==[2,2,8,1] and div==[2,2,8,1]
# Compare a prime table size that differentiates the two address functions.
fold=[(x//100+x%100)%13 for x in keys]
div=[x%13 for x in keys]
print('P5 modulo 13:',fold,div)
assert fold==[7,7,5,4] and div==[12,6,10,12]
def search(key):
    a=[31,14,27,14,52]+[key]
    i=0
    while a[i]!=key:i+=1
    return i,i+1,(i if i<len(a)-1 else -1)
assert [search(k) for k in (14,52,19)]==[(1,2,1),(4,5,4),(5,6,-1)]
print('P6:',[search(k) for k in (14,52,19)])
# P7: BST insertion and primitive rotations on child pointers.
t={}
root=48
for k in [48,24,72,12,36,60,84,6,18,30,42,39]:
    if t:
        p=root
        while t[p][k>p] is not None:p=t[p][k>p]
        t[p][k>p]=k
    t[k]=[None,None]
def height(p):return 0 if p is None else 1+max(map(height,t[p]))
def bf(p):return height(t[p][0])-height(t[p][1])
assert [bf(p) for p in [42,36,24,48]]==[1,-1,-1,2]
def rotate(p,side):
    c=t[p][side]
    t[p][side]=t[c][1-side]
    t[c][1-side]=p
    return c
t[root][0]=rotate(24,1)
root=rotate(root,0)
queue=[root]; levels=[]
while queue:
    levels.append(queue)
    queue=[c for p in queue for c in t[p] if c is not None]
assert levels==[[36],[24,48],[12,30,42,72],[6,18,39,60,84]]
assert all(abs(bf(p))<=1 for p in t) and t[24][1]==30 and t[48][0]==42
print('P7: BF +1,-1,-1,+2; LR;',levels,'; transferred 30,42')
