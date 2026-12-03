"""Checks the auxiliary numeric claims used in the explanation fragments (pitfalls, small examples)."""
def ins(a):
    a=a[:];c=0
    for i in range(1,len(a)):
        k=a[i];j=i-1
        while j>=0:
            c+=1
            if a[j]>k: a[j+1]=a[j]; j-=1
            else: break
        a[j+1]=k
    return c
def partition(L,l,r,cnt,hi0=1):
    p=L[l];lo=l;hi=r+hi0
    while True:
        while True:
            lo+=1
            if lo<=r:
                cnt[0]+=1
                if L[lo]<p: continue
            break
        while True:
            hi-=1
            if hi>=l:
                cnt[0]+=1
                if L[hi]>p: continue
            break
        if lo<hi: L[lo],L[hi]=L[hi],L[lo]
        if not lo<hi: break
    L[l],L[hi]=L[hi],L[l]; return hi
def qs(L,l,r,cnt):
    if l<r:
        q=partition(L,l,r,cnt); qs(L,l,q-1,cnt); qs(L,q+1,r,cnt)
def radix(a,digits,order,stack=False):
    for d in order:
        b=[[] for _ in range(10)]
        for x in a: b[(x//10**d)%10].append(x)
        a=[y for bk in b for y in (bk[::-1] if stack else bk)]
    return a
print('P1 insertion n=1 sorted:',ins([1]),' n=5 sorted:',ins([1,2,3,4,5]),' n=5 reverse:',ins([5,4,3,2,1]))
L=[6,2,9,4,1,8,3,5];c=[0];q=partition(L,0,7,c,hi0=0);print('P2c high=right on ..5:',L,'q=',q)
L=[6,2,9,4,1,8,3,7];c=[0];q=partition(L,0,7,c,hi0=0);print('P2c high=right on ..7:',L,'q=',q)
L=list(range(1,10));c=[0];qs(L,0,8,c);print('P3 comps n=9:',c[0],' formula',(81+27-4)//2)
L=list(range(1,56));c=[0];qs(L,0,54,c);print('P5 pitfall quick on sorted 55 comps:',c[0])
print('P4 pitfall tens-first-original:',radix([28,93,39,81,62,72,38,26],2,[1]),' MSD-first:',radix([28,93,39,81,62,72,38,26],2,[1,0]))
print('P5a small example 1 3 2 4 6 5:',ins([1,3,2,4,6,5]))
import itertools
base=list(range(55));res=set()
for i in range(1,54):
    for j in range(i+2,54):
        a=base[:];a[i],a[i+1]=a[i+1],a[i];a[j],a[j+1]=a[j+1],a[j];res.add(ins(a))
print('P5a all non-front non-overlapping placements comps:',res)
L=[71,49,92,55,38,82,72,53];L2=L[:];L2[0],L2[5]=L2[5],L2[0]  # pivot swapped with low(82) after first round state
s=[71,49,53,55,38,82,72,92];s[0],s[5]=s[5],s[0];print('P6 pitfall swap with low:',s)
h=[49,55,82,53,38,71,72];print('P6 pitfall smaller-child swap root=55 child 82 violates:',55<82)
ten=[123,398,210,409,528,3,513,129,220,294]
print('P7 LSD:',radix(ten,3,[0,1,2]))
print('P7 pitfall MSD-first:',radix(ten,3,[2,1,0]))
