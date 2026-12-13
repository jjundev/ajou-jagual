"""V5 독립 검산. Python 3, 표준 라이브러리만 사용."""
from heapq import heappush, heappop
from itertools import combinations, permutations
assert 18+14*5+12==100
print('P1 후위 순회 (자식 합산 후 부모), O(1) (루트 조회), 사이클, 퀵, 해시 함수, 균형 인수 (왼쪽 높이 - 오른쪽 높이)')
h=[]
for x in [90,85,80,75,70,65]:
    heappush(h,x)
    print('P2',h)
assert h==[65,75,70,90,80,85] and heappop(h)==65 and h==[70,75,85,90,80]
print('P2 delete',h)
V='ABCDEF'
mat=[[0,4,None,None,None,9],[4,0,8,None,None,11],[None,8,0,2,None,None],[None,None,2,0,6,7],[None,None,None,6,0,1],[9,11,None,7,1,0]]
W={(a,b):mat[i][j] for i,a in enumerate(V) for j,b in enumerate(V) if mat[i][j]}
assert all(W[b,a]==w for (a,b),w in W.items()) and len(W)==16
T='C'
edges=[]
while len(T)<6:
    w,a,b=min((w,a,b) for (a,b),w in W.items() if a in T and b not in T)
    T+=b
    edges.append(a+b)
    print('P3 Prim',T,a+b,w)
assert T=='CDEFBA' and edges=='CD DE EF CB BA'.split() and sum(W[tuple(e)] for e in edges)==21
inf=float('inf')
d=dict.fromkeys(V,inf)
d['A']=0
S=''
while len(S)<6:
    a=min((v for v in V if v not in S),key=d.get)
    S+=a
    for b in V:d[b]=min(d[b],d[a]+W.get((a,b),inf))
    print('P3 Dijkstra',S,list(d.values()))
assert S=='ABFECD' and list(d.values())==[0,4,12,14,10,9]
for end in V[1:]:
    mid=set(V)-{'A',end}
    paths=[('A',)+p+(end,) for n in range(5) for p in permutations(mid,n)]
    assert min(sum(W.get(e,inf) for e in zip(p,p[1:])) for p in paths)==d[end]
a=[7,4,9,6,3,8]
count=sum(x<y for x,y in combinations(a,2))
swaps=[]
passes=[]
for j in range(1,len(a)):
    i=j
    while i and a[i-1]<a[i]:
        a[i-1],a[i]=a[i],a[i-1]
        swaps.append(''.join(map(str,a)))
        i-=1
    passes.append(''.join(map(str,a)))
print('P4 swaps',swaps,'passes',passes)
assert count==len(swaps)==7 and swaps=='794638 974638 976438 976483 976843 978643 987643'.split()
assert passes=='749638 974638 976438 976438 987643'.split()
table=[None]*11
for k in [12,44,13,88,23,94,11,39,20,16,5]:
    probes=[]
    for i in range(11):
        pos=(k+i*(7-k%7))%11
        probes.append(pos)
        if table[pos] is None:
            table[pos]=k
            break
    print('P5',k,probes)
assert table==[44,12,13,88,39,20,23,5,16,11,94]
A=list(range(1,21))
l,r=0,19
target=19
pos=l+(target-A[l])*(r-l)//(A[r]-A[l])
tr=[]
while l<=r:
    m=(l+r)//2
    tr.append(m)
    if A[m]==target:break
    if A[m]<target:l=m+1
    else:r=m-1
assert tr==[9,14,17,18] and pos==18 and A[pos]==target
print('P6 binary indices',tr,'interpolation',pos)
def height(t):
    return 0 if not t else 1+max(height(t[1]),height(t[2]))
def rot(t,i):
    r=t[i]
    t[i]=r[3-i]
    r[3-i]=t
    return r
def insert(t,x,avl):
    if not t:return [x,None,None]
    i=1 if x<t[0] else 2
    t[i]=insert(t[i],x,avl)
    bf=height(t[1])-height(t[2])
    if avl and abs(bf)>1:
        j=1 if x<t[i][0] else 2
        events.append((x,t[0],bf,' LR'[i]+' LR'[j]))
        if i!=j:t[i]=rot(t[i],j)
        t=rot(t,i)
    return t
def check(t,avl):
    if not t:return []
    if avl:assert abs(height(t[1])-height(t[2]))<=1
    return check(t[1],avl)+[t[0]]+check(t[2],avl)
for avl in (False,True):
    t=None
    events=[]
    keys=[60,50,20,80,90,70,55,10,40,35]
    for i,x in enumerate(keys):
        t=insert(t,x,avl)
        assert check(t,avl)==sorted(keys[:i+1])
        print('P7','AVL' if avl else 'BST',x,t)
    path=[]
    while t:
        path.append(t[0])
        if t[0]==35:break
        t=t[1 if 35<t[0] else 2]
    print('P7',events,path)
    assert path==([60,40,20,35] if avl else [60,50,20,40,35])
assert events==[(20,60,2,'LL'),(90,60,-2,'RR'),(70,50,-2,'RL'),(35,50,2,'LR')]
print('PASS')
