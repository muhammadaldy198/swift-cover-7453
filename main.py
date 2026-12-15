import os,sys
from functools import reduce
from operator import or_
IN_DIR=os.environ.get('MAKEFUN_INPUT_DIR','/input');OUT_DIR=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
W=40;BIT=[0]+[1<<v for v in range(W)]
def edge_table():
 head=[b'%d '%i for i in range(W)];tail=[b'%d'%i for i in range(W)];t={}
 for u in range(W):
  hu=head[u];r=W*u
  for v in range(u):
   x=(1<<(r+v))|(1<<(W*v+u));t[hu+tail[v]]=x;t[head[v]+tail[u]]=x
 return t
ET=None  # edge-line table, built once per process and reused
def parse(data):
 global ET
 if ET is None:ET=edge_table()
 lines=data.split(b'\n');get=ET.__getitem__;row=(1<<W)-1;i=1
 for _ in range(int(lines[0])):
  n,m=map(int,lines[i].split());i+=1
  try:
   M=reduce(or_,map(get,lines[i:i+m]),0)
  except KeyError:
   M=0
   for ln in lines[i:i+m]:
    u,v=map(int,ln.split())
    if u!=v:M|=(1<<(W*u+v))|(1<<(W*v+u))
  i+=m;yield n,[(M>>(W*u))&row for u in range(n)]
def reduce_graph(adj,P):
 taken=0;changed=True;copied=False
 while changed:
  changed=False;Q=P
  while Q:
   i=Q.bit_length()-1;Q^=1<<i;N=adj[i]&P
   if N&(N-1)==0:P&=~(N|1<<i);taken+=1;changed=True;Q&=P
   elif N.bit_count()==2:
    a=(N&-N).bit_length()-1;b=(N^(1<<a)).bit_length()-1
    if adj[a]>>b&1:P&=~(N|1<<i);taken+=1;changed=True;Q&=P
    else:
     if not copied:adj=list(adj);copied=True
     new=((adj[a]|adj[b])&P)&~(N|1<<i);adj[i]=new;NN=new
     while NN:
      bb=NN&-NN;NN^=bb;adj[bb.bit_length()-1]|=1<<i
     P&=~N;taken+=1;changed=True;Q&=P
 return taken,P,adj
def components(adj,P):
 while P:
  C=F=P&-P;side=[F,0];p=0;bip=True
  while F:
   N=0
   while F:b=F&-F;F^=b;N|=adj[b.bit_length()-1]
   N&=P
   if N&side[p]:bip=False
   F=N&~C;C|=F;p^=1;side[p]|=F
  P&=~C;yield C,side[0],side[1] if bip else None
def bipartite_alpha(adj,C,side):
 mate={};vis=0
 def augment(u):
  nonlocal vis
  Q=adj[u]&C&~vis
  while Q:
   b=Q&-Q;vis|=b;w=mate.get(b)
   if w is None or augment(w):mate[b]=u;return True
   Q&=~vis
  return False
 A=side[0] if side[0].bit_count()<=side[1].bit_count() else side[1];matched=0
 while A:
  b=A&-A;A^=b;vis=0
  if augment(b.bit_length()-1):matched+=1
 return C.bit_count()-matched
def peel_relabel(adj,n):
 bit=BIT;R=(1<<n)-1;pb=[0]*(W+1);lab=[0]*(W+1);low=[];full=[0]*n
 while R:
  X=R
  while X:
   b=X&-X;v=b.bit_length();a=adj[v-1];X&=~a^b;N=a&~R;R^=b;k=len(low);bk=bit[k+1];pb[v]=bk;lab[v]=k;m=0
   while N:u=N.bit_length();N^=bit[u];m|=pb[u];full[lab[u]]|=bk
   low.append(m);full[k]|=m
 return low,full
def greedy_lb(adj,C):
 best=0
 for rev in (0,1):
  P=C;c=0
  while P:
   v=P.bit_length()-1 if rev else (P&-P).bit_length()-1;c+=1;P&=~adj[v]&~(1<<v)
  if c>best:best=c
 return best
def search_alpha(adj,C):
 n=len(adj);best=0;full=adj
 if C==(1<<n)-1:
  a=adj[0];a=(a<<1|a>>(n-1))&C
  if adj[1]==a:
   for v in range(2,n):
    a=(a<<1|a>>(n-1))&C
    if adj[v]!=a:break
   else:C&=~adj[0]&~1;best=1
  elif n>=28 and adj[0].bit_count()<=10 and len(set(map(int.bit_count,adj)))==1:
   adj,full=peel_relabel(adj,n)
 off=best;best=off+(greedy_lb(full,C) if C.bit_count()>=24 else 0)
 adj=[0]+adj;non=[0]+[C&~a&~b for a,b in zip(full,BIT[1:])];bit=BIT
 def expand(P,size,adj=adj,non=non,bit=bit):
  nonlocal best
  kmin=best-size;U=P;k=0
  while U and k<kmin:
   k+=1;Q=U
   while Q:v=Q.bit_length();U-=bit[v];Q&=adj[v]
  if not U:return
  vs=[]
  while U:
   k+=1;Q=U
   while Q:v=Q.bit_length();U-=bit[v];Q&=adj[v];vs.append((k,v))
  for k,v in reversed(vs):
   if size+k<=best:return
   NP=P&non[v]
   if NP:expand(NP,size+1)
   elif size>=best:best=size+1
   P-=bit[v]
 expand(C,off)
 return best
def solve_all(data):
 out=[];seen={}
 for n,adj in parse(data):
  key=(n,*adj);r=seen.get(key)
  if r is None:
   alpha,P,adj=(0,(1<<n)-1,adj) if n and min(map(int.bit_count,adj))>=3 else reduce_graph(adj,(1<<n)-1)
   for C,s0,s1 in components(adj,P):
    alpha+=bipartite_alpha(adj,C,(s0,s1)) if s1 is not None else search_alpha(adj,C)
   r=seen[key]=n-alpha
  out.append(r)
 return '\n'.join(map(str,out))+'\n'
def main():
 if not os.path.isdir(IN_DIR):sys.stdout.write(solve_all(sys.stdin.buffer.read()));return
 if not os.path.isdir(OUT_DIR):os.makedirs(OUT_DIR)
 for name in sorted(os.listdir(IN_DIR)):
  if name.endswith('.in'):
   with open(os.path.join(IN_DIR,name),'rb') as f:data=f.read()
   with open(os.path.join(OUT_DIR,name[:-3]+'.out'),'w') as f:f.write(solve_all(data))
if __name__=='__main__':
 import gc;gc.disable();main();sys.stdout.flush();os._exit(0)
