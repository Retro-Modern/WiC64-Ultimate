"""Vergleicht den Nachbau der Original-ESP-App 1.14 mit der App aus Commodores
update_1.2.1.cfw und ordnet jede Abweichung zu (verschobene Adresse oder Rest).

    espdiff.py update_1.2.1.cfw u64ctrl.bin
"""
import struct,sys
def segs(b):
    p=24;s=[]
    for i in range(b[1]):
        a,l=struct.unpack('<II',b[p:p+8]); s.append((a,b[p+8:p+8+l])); p+=8+l
    return s
cfw=open(sys.argv[1],'rb').read()
O=segs(cfw[cfw.index(b'\x32\x54\xcd\xab')-32:]); N=segs(open(sys.argv[2],'rb').read())
do,dn=O[0][1],N[0][1]; base=O[0][0]
# Zuordnung alt->neu im Konstantenbereich: Bloecke zwischen den beiden Pfadtexten
pre_o=b'/builds/idf/crosstool-NG'; pre_n=b'/Users/brnomac003/.gitlab-runner/builds/qR2TxTby/0/idf/crosstool-NG'
def alle(d,x):
    r=[];i=d.find(x)
    while i>=0: r.append(i); i=d.find(x,i+1)
    return r
po,pn=alle(do,pre_o),alle(dn,pre_n); print('Pfade alt',[hex(x) for x in po],'neu',[hex(x) for x in pn])
ende=lambda d,i:d.index(b'\0',i)+1
bl=[]; a=b=0
for x,y in zip(po,pn):
    assert x-a==y-b,(x-a,y-b); bl.append((a,x,b)); a,b=ende(do,x),ende(dn,y)
g=len(dn)-len(do); d1=b-a
# ab hier d1 verschoben, bis die naechste ausgerichtete Sektion auf g springt
s=a
while s<len(do) and do[s]==dn[s+d1]: s+=1
e=s
while e%4 or do[e:e+16]!=dn[e+g:e+g+16]: e+=1
print('Verschiebung',d1,'bis',hex(s),'dann',g,'ab',hex(e),'dazwischen alt',do[s:e].hex(),'neu',dn[s+d1:e+g].hex())
bl.append((a,s,a+d1)); bl.append((e,len(do),e+g))
def neu(adr):
    v=adr-base
    if len(do)<=v<len(do)+0x4000: return adr+g   # rodata_noload
    for s,e,n in bl:
        if s<=v<e or (v==len(do) and e==len(do)): return adr+n-s
    for x,y in zip(po,pn):
        if v==x: return base+y
    return None
def vergleich(name,x,y,start):
    assert len(x)==len(y),(name,len(x),len(y)); versch=0; rest=[]
    for i in range(0,len(x)&~3,4):
        p,q=x[i:i+4],y[i:i+4]
        if p==q: continue
        u,w=struct.unpack('<I',p)[0],struct.unpack('<I',q)[0]
        if neu(u)==w: versch+=1
        else: rest.append((hex(start+i),p.hex(),q.hex(),p,q))
    print('%-22s %7d Byte, verschobene Adressen %4d, sonstige Worte %d'%(name,len(x),versch,len(rest))); return rest
rest=[]
for k,(s,e,n) in enumerate(bl): rest+=[('drom%d'%k,)+r for r in vergleich('Konstanten %d'%k,do[s:e],dn[n:n+e-s],base+s)]
rest+=[('dram',)+r for r in vergleich('Daten',O[1][1],N[1][1],O[1][0])]
io,in_=O[2][1]+O[4][1],N[2][1]+N[4][1]; print('IRAM zusammenhaengend:',O[2][0]+len(O[2][1])==O[4][0],N[2][0]+len(N[2][1])==N[4][0])
rest+=[('iram',)+r for r in vergleich('IRAM-Code',io,in_,O[2][0])]
rest+=[('irom',)+r for r in vergleich('Flash-Code',O[3][1],N[3][1],O[3][0])]
rest+=[('rtc',)+r for r in vergleich('RTC',O[5][1],N[5][1],O[5][0])]
print('Uebrig:',len(rest)); 
aussen=[r for r in rest if not (r[0]=='drom0' and base<=int(r[1],16)<base+0xb0+32-0)]
print('davon ausserhalb der App-Kennung (Version, Datum, IDF, Pruefsumme):',len(aussen)); [print(r[:4]) for r in aussen[:20]]
