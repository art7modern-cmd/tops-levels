import sherpa_onnx,wave,numpy as np,subprocess,re,glob
d=glob.glob('asr/*')[0]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/small-encoder.int8.onnx',decoder=d+'/small-decoder.int8.onnx',tokens=d+'/small-tokens.txt',language='ar',task='transcribe',num_threads=2)
for n in('tops','com'):
    print('==',n);w=wave.open(n+'.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    e=subprocess.run(['ffmpeg','-i',n+'.wav','-af','silencedetect=n=-33dB:d=0.13','-f','null','-'],capture_output=True,text=True).stderr
    ss=[float(a) for a in re.findall(r'silence_start: ([\d.]+)',e)];se=[float(a) for a in re.findall(r'silence_end: ([\d.]+)',e)]
    b=[0]+se;f=ss+[len(x)/24000]
    for a,c in zip(b,f):
        if c-a<.12: continue
        s=r.create_stream();s.accept_waveform(24000,np.concatenate([np.zeros(4800,np.float32),x[int(a*24000):int(c*24000)],np.zeros(12000,np.float32)]));r.decode_stream(s);print(f'{a:.2f}-{c:.2f} {s.result.text.strip()}')
