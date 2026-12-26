import math
# wavelength in micrometers
COEFFS = {'FCD1': [2.2181132, -0.005799427, 0.0083470679, 6.5046523e-05, 8.5142186e-06, -5.8852269e-07], 'FCD100': [2.0482157, -0.0043211222, 0.0061826755, 3.141148e-05, 3.5370793e-06, -1.6694497e-07]}
def hoya(l,a): return math.sqrt(sum(x*l**k for x,k in zip(a,[0,2,-2,-4,-6,-8])))
def caf(l): return math.sqrt(1+sum(a*l*l/(l*l-b*b) for a,b in [(0.5675888,.050263605),(.4710914,.1003909),(3.8484723,34.649040)]))
for name in ["FCD1","FCD100","CaF2","OK-4"]:
    g,f,d,c = [1.45331,1.45071,1.44734,1.44585] if name=="OK-4" else [(caf(l) if name=="CaF2" else hoya(l,COEFFS[name])) for l in [.435835,.48613,.58756,.65627]]
    print(name, g,f,d,c,(d-1)/(f-c),(g-f)/(f-c))
for wl,pv,rms in [(532,.148,.023),(632.8,.359,.056)]: print(wl,pv*wl,rms*wl,math.exp(-(2*math.pi*rms)**2))
