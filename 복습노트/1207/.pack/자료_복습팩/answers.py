"""1207 복습팩 정답 재현 검산 (저장소를 변경하지 않는다)."""
VAL={c:101+i for i,c in enumerate('abcdefghijklmnopqrstuvwxyz')}

def open_addr(keys,M,probe):
    t=[None]*M;col=0
    for k in keys:
        h=k%M
        for i in range(M):
            a=probe(k,h,i)%M
            if t[a] is None: t[a]=k;break
            col+=1
    return t,col

K=[12,44,13,88,23,94,11,39,20,16,5]

def verify_p1():  # 2016-final-ljw-q5 double hashing
    t,_=open_addr(K,11,lambda k,h,i:h+i*(7-k%7))
    assert t==[44,12,13,88,39,20,23,5,16,11,94],t
    return t

def verify_p2():  # 2021-mock1-q9
    lin,_=open_addr(K,11,lambda k,h,i:h+i)
    quad,_=open_addr(K,11,lambda k,h,i:h+i*i)
    dbl,_=open_addr(K,11,lambda k,h,i:h+i*(7-k%7))
    ch={b:[] for b in range(11)}
    for k in K: ch[k%11].append(k)   # 슬라이드 p19처럼 리스트 끝에 연결
    assert lin==[44,12,13,88,23,11,94,39,16,20,5]
    assert quad==[44,12,13,16,88,23,94,39,5,11,20]
    assert dbl==[44,12,13,88,39,20,23,5,16,11,94]
    assert ch[0]==[44,88,11] and ch[1]==[12,23] and ch[5]==[16,5] and ch[6]==[94,39] and ch[2]==[13] and ch[9]==[20]
    return lin,quad,dbl,ch

def boundary(s):
    return sum(int(str(VAL[c])[::-1]) if i%2 else VAL[c] for i,c in enumerate(s))
def shift(s):
    return sum(VAL[c] for c in s)

def bucket_insert(keys,B=10,S=2):
    t={b:[] for b in range(B)};col=ov=0;addr={}
    for k in keys:
        h=boundary(k)%B;addr[k]=(boundary(k),h)
        if t[h]: col+=1
        if len(t[h])<S: t[h].append(k);continue
        ov+=1
        step=7-shift(k)%7;a=h
        while True:
            a=(a+step)%B
            if t[a]: col+=1
            if len(t[a])<S: t[a].append(k);break
    return t,col,ov,addr

def verify_p3():  # 2019-final-q10
    t,col,ov,addr=bucket_insert(["find","cafe","hill","keep","team","wave","vine","have"])
    assert (col,ov)==(4,1),(col,ov)
    assert t[1]==['cafe'] and t[2]==['find','hill'] and t[3]==['team'] and t[7]==['wave','have'] and t[8]==['keep','vine']
    return t,col,ov,addr

def verify_p6():  # unk-final-ltk-q8
    t,col,ov,addr=bucket_insert(["fine","hill","keep","wave","vine","have"])
    assert (col,ov)==(4,1)
    assert t[2]==['fine','hill'] and t[7]==['wave','have'] and t[8]==['keep','vine']
    return t,col,ov,addr

def verify_p5():  # 2017-final-kdh-q5 linear probing
    t,col=open_addr([66,158,8,72,22,24,130,35],11,lambda k,h,i:h+i)
    assert t==[66,22,24,35,158,None,72,None,8,130,None] and col==2
    return t,col

def verify_p7():  # 강의 예제 S11 p15-16: 문자열 선형 조사 M=13
    words=["do","for","if","case","else","return","function"]
    sums={w:sum(ord(c) for c in w) for w in words}
    assert [sums[w] for w in words]==[211,327,207,412,425,672,870]
    M=13;t=[None]*M;probes={}
    for w in words:
        h=sums[w]%M
        for i in range(M):
            a=(h+i)%M
            if t[a] is None: t[a]=w;probes[w]=i+1;break
    assert t[0]=='function' and t[2]=='for' and t[3]=='do' and t[9]=='case' and t[10]=='else' and t[11]=='return' and t[12]=='if'
    assert probes['return']==3 and probes['function']==2
    # 이차 조사로 같은 입력: return은 9,10,13%13=0
    t2=[None]*M
    for w in words:
        h=sums[w]%M
        for i in range(M):
            a=(h+i*i)%M
            if t2[a] is None: t2[a]=w;break
    alpha=7/13
    assert round(alpha,2)==0.54
    return t,probes,t2,alpha

def verify_p8():  # 강의 예제 S11 p20-22: 적재 밀도와 성능표
    n,M=36,40
    alpha=n/M
    assert alpha==0.9
    # S11 p21 표(제산 함수): 체인 vs 선형 조사 평균 버킷 접근 수
    table={0.5:(1.19,4.52),0.9:(1.38,22.42)}
    assert table[0.9][1]/table[0.9][0]>16
    # 선형 조사 적재 밀도 0.5 이하 유지 -> 최소 M
    import math
    assert math.ceil(n/0.5)==72
    return alpha

def verify_textbook():
    assert 27%13==1 and 130%13==0  # ch14-q02 -> C
    return 'ch14-q01: 2, ch14-q02: C'

if __name__=='__main__':
    for f in [verify_p1,verify_p2,verify_p3,verify_p5,verify_p6,verify_p7,verify_p8,verify_textbook]:
        print(f.__name__, f())
    print('ALL PASS')
