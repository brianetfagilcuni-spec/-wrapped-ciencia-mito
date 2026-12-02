import numpy as np, wave
sr=44100; dur=40.0; N=int(sr*dur); t=np.arange(N)/sr
out=np.zeros(N)
def f(n): return 440*2**((n-69)/12)
def add(sig,start,gain=1.0):
    i=int(start*sr); j=min(N,i+len(sig))
    if i<N: out[i:j]+=gain*sig[:j-i]
def tone(freq,d,att=0.01,dec=3.0,harm=(1,.35,.12),det=0.0):
    x=np.arange(int(d*sr))/sr
    s=sum(h*np.sin(2*np.pi*freq*(k+1)*(1+det)*x) for k,h in enumerate(harm))
    e=np.minimum(1,x/att)*np.exp(-x*dec)
    return s*e
chords=[(57,[60,64,67,71]),(53,[57,60,64,67]),(48,[55,59,62,64]),(55,[59,62,64,69])]  # Am7 Fmaj7 Cmaj7 G6
beat=0.5; bar=4*beat
scenes=[0,4.5,12.5,20.5,27.5,35.0]
rng=np.random.default_rng(3)
for b in range(int(dur/bar)):
    st=b*bar; root,notes=chords[b%4]
    # pad (suave, toda la pieza)
    for n in notes: add(tone(f(n-12),bar+0.4,att=0.6,dec=0.6,harm=(1,.2),det=0.002),st,0.10)
    # bajo
    add(tone(f(root-12),bar*0.9,att=0.02,dec=1.6,harm=(1,.3)),st,0.30)
    # piano electrico: arpegio desde 4.5 s
    if st>=4.5 and st<38:
        for k,n in enumerate([notes[0],notes[2],notes[1],notes[3],notes[2],notes[1],notes[3],notes[2]]):
            tt=st+k*beat/2+(0.012 if k%2 else 0)
            add(tone(f(n),1.2,att=0.004,dec=4.0,harm=(1,.4,.15,.05)),tt,0.13)
    # percusion desde 4.5 s hasta 38
    if 4.5<=st<38:
        for k in range(4):
            tt=st+k*beat
            if k in (0,2):  # bombo
                x=np.arange(int(.25*sr))/sr; add(np.sin(2*np.pi*(55+90*np.exp(-x*30))*x)*np.exp(-x*14),tt,0.55)
            if k in (1,3):  # caja suave
                x=np.arange(int(.18*sr))/sr; add(rng.standard_normal(len(x))*np.exp(-x*28),tt,0.10)
            for h in (0,.25):  # hi-hat
                x=np.arange(int(.05*sr))/sr; nz=np.diff(rng.standard_normal(len(x)+1)); add(nz*np.exp(-x*90),tt+h,0.12 if h==0 else 0.07)
# campanitas en cada cambio de escena
for s in scenes:
    for k,n in enumerate([81,84,88]): add(tone(f(n),1.6,att=0.003,dec=3.2,harm=(1,.2)),s+k*0.07,0.10)
# envolvente: entrada suave, final con fundido
env=np.ones(N); fi=int(1.0*sr); fo=int(2.0*sr)
env[:fi]=np.linspace(0,1,fi); env[-fo:]=np.linspace(1,0,fo)
out*=env
# filtro paso bajo calido (media movil corta)
k=6; out=np.convolve(out,np.ones(k)/k,mode='same')
out=out/np.max(np.abs(out))*0.8
w=wave.open('musica-reel.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
