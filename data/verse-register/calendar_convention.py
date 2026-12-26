"""Compare month conventions without epochs or altered rates."""
from fractions import Fraction as F
T=F(62,61)
def phase(paksha,tithi,convention):
    return tithi-1+(15 if (paksha=='bright')==(convention=='purnimanta') else 0)
def distance(gap,start,end,c):
    return 30*gap+phase(*end,c)-phase(*start,c)
def test():
    for c in ('purnimanta','amanta'):
        a=distance(3,('bright',5),('dark',5),c)
        b=distance(2,('dark',4),('bright',9),c)
        print(c,'festival_tithis=',a,'months=',F(a,30),'fast_tithi_steps=',b,'inclusive_labels=',b+1,
              'same_phase_days=',F(b)/T,'open_elapsed_days=',(F(b-1)/T,F(b+1)/T))
        if c=='purnimanta':assert (a,b)==(75,80)
        else:assert (a,b)==(105,50)
if __name__=='__main__': test()
