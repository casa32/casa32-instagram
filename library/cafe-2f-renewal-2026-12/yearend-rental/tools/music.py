import numpy as np, wave
SR=44100; BPM=96; B=60/BPM; DUR=20.0; N=int(SR*DUR)
rng=np.random.default_rng(19)
mix=np.zeros((N,2))
def m2f(m): return 440*2**((m+5-69)/12)
def add(sig,t0,pan=0.0,gain=1.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*gain
    mix[i:j,0]+=s*(1-pan)/1.0 if pan>0 else s
    mix[i:j,1]+=s*(1+pan) if pan<0 else s
def ep(m,dur,vel=0.3):
    n=int(SR*(dur+1.2)); t=np.arange(n)/SR; f=m2f(m)
    env=np.exp(-t*2.2)*(1-np.exp(-t*300))
    s=(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*5)+0.08*np.sin(2*np.pi*3*f*t)*np.exp(-t*9))
    s*=env*(1+0.12*np.sin(2*np.pi*4.5*t))
    rel=int(SR*dur); s[rel:]*=np.exp(-np.arange(n-rel)/SR*6)
    return s*vel
def bass(m,dur,vel=0.5):
    n=int(SR*dur); t=np.arange(n)/SR; f=m2f(m)
    env=(1-np.exp(-t*80))*np.exp(-t*1.2); env[-int(SR*0.05):]*=np.linspace(1,0,int(SR*0.05))
    return (np.sin(2*np.pi*f*t)+0.15*np.sin(2*np.pi*2*f*t))*env*vel
def kick(vel=0.7):
    n=int(SR*0.35); t=np.arange(n)/SR
    f=45+75*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*vel
def hp_noise(n,a=0.97):
    x=rng.standard_normal(n); y=np.empty(n); prev=0; px=0
    y=x-np.concatenate([[0],x[:-1]])  # crude highpass (diff)
    return y/3
def shaker(vel=0.05):
    n=int(SR*0.09); t=np.arange(n)/SR
    return hp_noise(n)*np.exp(-t*45)*(1-np.exp(-t*400))*vel
def rim(vel=0.12):
    n=int(SR*0.12); t=np.arange(n)/SR
    return (0.6*np.sin(2*np.pi*1800*t)+hp_noise(n))*np.exp(-t*45)*vel
def chime(m,vel=0.12):
    n=int(SR*2.5); t=np.arange(n)/SR; f=m2f(m)
    return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3))*np.exp(-t*1.6)*(1-np.exp(-t*800))*vel
# chords (midi) per bar: Dmaj9, Bm9, Gmaj9, A6sus, Dmaj9, Gmaj9
chords=[([50],[62,66,69,73,76]),([47],[62,66,69,73]),([43],[59,62,66,69,74]),([45],[61,64,66,71]),([50],[62,66,69,73,76]),([43],[59,62,66,69,74]),([47],[62,66,69,73]),([45],[61,64,66,71])]
bars=int(DUR/(4*B))+1
for b in range(8):
    t0=b*4*B; root,ch=chords[b]
    for hit,dur,v in [(0,1.4*B,0.16),(1.5*B,0.9*B,0.10),(2.5*B,1.4*B,0.13)]:
        for k,m in enumerate(ch): add(ep(m,dur,v),t0+hit+k*0.006,pan=(k-2)*0.15)
    add(bass(root[0],1.8*B),t0); add(bass(root[0]+(7 if b%2 else 0),1.8*B,0.42),t0+2*B)
    if b>0 or True:
        add(kick(0.55 if b else 0.65),t0); add(kick(0.4),t0+2.5*B)
    add(rim(),t0+B); add(rim(),t0+3*B)
    for e in range(8): add(shaker(0.05 if e%2 else 0.035),t0+e*B/2+ (0.012 if e%2 else 0), pan=0.3)
# sparkle chimes at the cut points
for t,m in [(0,86),(2*4*B,88),(4*4*B,86),(6*4*B,88),(7*4*B,81)]: add(chime(m),t,pan=-0.3)
# soft reverse swell into first downbeat? start is t=0, so add a swell before bar 5 (CTA)
n=int(SR*1.2); t=np.arange(n)/SR; sw=hp_noise(n)*(t/1.2)**3*0.10
add(sw,6*4*B-1.2)
# reverb via FFT convolution
ir_n=int(SR*2.0); t=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-t*3.2); irR=rng.standard_normal(ir_n)*np.exp(-t*3.2)
irL[:int(SR*0.02)]=0; irR[:int(SR*0.025)]=0
def conv(x,ir):
    L=len(x)+len(ir); n=1<<(L-1).bit_length()
    return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:len(x)]
wet=np.stack([conv(mix[:,0],irL),conv(mix[:,1],irR)],1)
wet/= (np.abs(wet).max()+1e-9); dry=mix/(np.abs(mix).max()+1e-9)
out=dry*0.8+wet*0.28
# gentle tail fade last 0.4s to loop cleanly
f=int(SR*0.4); out[-f:]*=np.linspace(1,0.25,f)[:,None]
out=np.tanh(out*1.3)/np.tanh(1.3)
out*=0.89/np.abs(out).max()
pcm=(out*32767).astype(np.int16)
w=wave.open('/home/user/work/music20.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('ok')
