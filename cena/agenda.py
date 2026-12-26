# coreografia dos cubos (comum ao Blender, ao compositor e ao som). quadros a 30 i/s. cada salto = (quadro inicial, face nova)
import random
D=5                       # duração de um salto, em quadros
r=random.Random(11);PAR=18;N=36   # ciclo do embaralhado : N quadros, sem emenda
OFF=[2,5,-3,3,1,-2,4,0]   # quadro do 1º salto de cada cubo (negativo = já no ar no quadro 0)
def gira():
    S=[]
    for i in range(8):
        s=[];u=None
        for k in range(2):
            d=r.choice([x for x in '0123456789' if x!=u]) if i not in(0,2) else r.choice([x for x in('0123' if i==0 else '01') if x!=u]);u=d
            s+=[(OFF[i]+k*PAR+r.choice((0,1)) if k else OFF[i],d),(OFF[i]+k*PAR+D+2,'?')]
        S.append(s)
    return S
GIRA=gira()
FINAL='08072023'
TRAVA=[[(a,d)] for a,d in zip((0,1,5,6,10,11,12,13),FINAL)];NT=18
def estado(i,f,modo):     # -> (quartos de volta, face em j)
    if modo=='trava':
        q=[(a,d) for a,d in TRAVA[i]];fs=['?']+[d for _,d in q]
    else:
        q=[(a+n*N,d) for n in(-1,0,1) for a,d in GIRA[i]];q.sort();fs=['?']+[d for _,d in q]
    k=0.
    for a,_ in q:k+=min(1.,max(0.,(f-a)/D))
    return k,(lambda j:fs[max(0,min(len(fs)-1,j))])
def quedas():             # instantes (quadros) em que um cubo bate na mesa durante o ciclo : (quadro, cubo)
    return sorted(((a+D)%N,i) for i in range(8) for a,_ in GIRA[i])
