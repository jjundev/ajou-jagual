import itertools
def partition(a,left,right,init_high=None,cnt=None,trace=None):
    low=left; high=right+1 if init_high is None else init_high
    pivot=a[left]; first=True
    while True:
        while True:
            low+=1
            if not low<=right: break
            if cnt is not None: cnt[0]+=1
            if not a[low]<pivot: break
        while True:
            high-=1
            if not high>=left: break
            if cnt is not None: cnt[0]+=1
            if not a[high]>pivot: break
        if low<high: a[low],a[high]=a[high],a[low]
        if trace is not None: trace.append((low,high,a[:]))
        if not low<high: break
    a[left],a[high]=a[high],a[left]
    return high
print("== P2")
a=[6,2,9,4,1,8,3,7]; tr=[]
q=partition(a,0,7,trace=tr)
for t in tr: print(" iter low=%d high=%d after-if %s"%t)
print(" final",a,"q=",q)
for arr in ([6,2,9,4,1,8,3,7],[6,2,9,4,1,8,3,5]):
    b=arr[:];tr=[];q=partition(b,0,7,init_high=7,trace=tr)
    print(" high=right on",arr,"->",b,"q=",q,"trace",[(l,h) for l,h,_ in tr])
print("== P3")
calls=[];cnt=[0]
def qs(a,l,r):
    if l<r:
        q=partition(a,l,r,cnt=cnt); calls.append((l,r,q)); qs(a,l,q-1); qs(a,q+1,r)
a=list(range(1,10)); qs(a,0,8)
print(" calls(l,r,q):",calls); print(" partition calls",len(calls),"key comparisons",cnt[0])
print("== P4")
def radix(xs,digits,stack=False,show=True):
    for d in range(digits):
        B=[[] for _ in range(10)]
        for x in xs: B[(x//10**d)%10].append(x)
        xs=[y for b in B for y in (reversed(b) if stack else b)]
        if show: print("  pass",d,"buckets",[b for b in B],"->",xs)
    return xs
v=[28,93,39,81,62,72,38,26]
print(" queue:"); radix(v,2)
print(" stack:"); radix(v,2,stack=True)
print(" buckets: binary 2, alphabet 26")
print("== P5a")
def ins(a):
    a=a[:];c=0
    for i in range(1,len(a)):
        key=a[i];j=i-1
        while j>=0:
            c+=1
            if a[j]>key: a[j+1]=a[j]; j-=1
            else: break
        a[j+1]=key
    return c
n=55;res=set()
for i in range(1,n-1):
    for k in range(i+2,n-1):
        a=list(range(n)); a[i],a[i+1]=a[i+1],a[i]; a[k],a[k+1]=a[k+1],a[k]; res.add(ins(a))
print(" insertion counts over placements (incl. front i=0? no):",res,"sorted:",ins(list(range(n))))
a=list(range(n));a[0],a[1]=a[1],a[0];a[5],a[6]=a[6],a[5];print(" with front swap:",ins(a))
print(" selection n(n-1)/2 =",n*(n-1)//2,"bubble (no early exit) =",n*(n-1)//2)
# bubble with early exit flag
def bub(a):
    a=a[:];c=0;passes=0
    for i in range(len(a)-1,0,-1):
        sw=False;passes+=1
        for j in range(i):
            c+=1
            if a[j]>a[j+1]: a[j],a[j+1]=a[j+1],a[j];sw=True
        if not sw: break
    return c,passes
a=list(range(n));a[10],a[11]=a[11],a[10];a[30],a[31]=a[31],a[30];print(" bubble w/ early-exit example:",bub(a))
print("== P6 quick")
def qs6(a,l,r):
    if l<r:
        q=partition(a,l,r); print("  partition(%d,%d) pivot q=%d ->"%(l,r,q),a); qs6(a,l,q-1); qs6(a,q+1,r)
a=[71,49,92,55,38,82,72,53]; qs6(a,0,7)
print("== P6 merge")
def ms(a,l,r):
    if l<r:
        m=(l+r)//2; ms(a,l,m); ms(a,m+1,r)
        a[l:r+1]=sorted(a[l:r+1]); print("  merge [%d..%d]+[%d..%d] ->"%(l,m,m+1,r),a)
a=[71,49,92,55,38,82,72,53]; ms(a,0,7)
print("== P6 heap")
h=[]
for x in [71,49,92,55,38,82,72,53]:
    h.append(x);i=len(h)-1
    while i>0 and h[(i-1)//2]<h[i]: h[i],h[(i-1)//2]=h[(i-1)//2],h[i]; i=(i-1)//2
    print("  insert",x,"heap",h)
out=[None]*8
for k in range(7,-1,-1):
    m=h[0];last=h.pop()
    if h:
        h[0]=last;i=0
        while True:
            c=2*i+1
            if c>=len(h):break
            if c+1<len(h) and h[c+1]>h[c]: c+=1
            if h[i]>=h[c]:break
            h[i],h[c]=h[c],h[i];i=c
    out[k]=m; print("  delete",m,"heap",h,"array",out)
print("== P7")
r=radix([123,398,210,409,528,3,513,129,220,294],3)
