import subprocess,json
from wheel import *
O=M+"out/";F=["Ship_Room1_v3","Ship_Room2","Ship_Room3_v2","Ship_Room4","Ship_Room5","Ship_Room6","Ship_Room11","Ship_Room7","Ship_Room8","Ship_Room9","Ship_Room10"]
N=["البداية وغرفة القيادة","المطبخ: مَن الطبّاخُ المزيّف؟","جريمة الكبينة 20","المطعم: مَن في خطر؟","غرفة المحرّكات","المخزن: أين يختبئ؟","العجلة: ما هو دورك على السفينة؟","غرفة الخرائط: لغز الصناديق","العيادة: ماذا تغيّر؟","سرّ المنارة","النهاية: مَن سرق البوصلة؟"]
D=[float(subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=duration","-of","csv=p=0",O+f+".mp4"],capture_output=True,text=True).stdout) for f in F]
T=[sum(D[:i]) for i in range(len(D)+1)]
Image.fromarray(np.array(Image.fromarray(sprite("cm",lambda:pill("اكتبْ جوابَك",(20,150,90,255),"com"))).resize((430,151),Image.LANCZOS))).save("/tmp/o_com.png"); Image.fromarray(P_LIKE).resize((470,167),Image.LANCZOS).save("/tmp/o_like.png")
import ship2,ship3,ship4,ship5,ship6,ship8
C=[(T[1]+ship2.C0+1.5,6.5),(T[2]+ship3.C0+1.5,6.5),(T[5]+ship6.C0+1.5,6.5),(T[8]+ship8.C0+1.5,6.5)]; LK=(T[3]+ship4.v(38.0),3.2)
fc="".join(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}];" for i in range(len(F)))+"".join(f"[v{i}][a{i}]" for i in range(len(F)))+f"concat=n={len(F)}:v=1:a=1[v][a];"
def ov(a,d): return f"x='-w+(w+18)*min(1,max(0,(t-{a:.2f})/0.25))-(w+18)*min(1,max(0,(t-{a+d:.2f})/0.25))':y=250+6*sin(t*6):enable='between(t,{a:.2f},{a+d+.3:.2f})'"
n=len(F);cur="v"; fc+=f"[{n}:v]split={len(C)}"+"".join(f"[c{i}]" for i in range(len(C)))+";"
for i,(a,d) in enumerate(C): fc+=f"[{cur}][c{i}]overlay={ov(a,d)}[w{i}];";cur=f"w{i}"
fc+=f"[{cur}][{n+1}:v]overlay={ov(*LK)}[vo];[a]volume=1.5dB,alimiter=limit=0.94:level=false[ao]"
cmd=["ffmpeg","-y","-v","error","-stats_period","30","-progress","/tmp/prog.txt"]
for f in F: cmd+=["-i",O+f+".mp4"]
cmd+=["-loop","1","-i","/tmp/o_com.png","-loop","1","-i","/tmp/o_like.png","-filter_complex",fc,"-map","[vo]","-map","[ao]","-t",f"{T[-1]:.3f}","-r","30","-c:v","libx264","-preset","veryfast","-crf","22","-maxrate","7M","-bufsize","14M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart",O+"Tops_Escape_Ship_FULL.mp4"]
open("/tmp/chap.txt","w").write("\n".join(f"{int(t//60):02d}:{int(t%60):02d} {n_}" for t,n_ in zip(T,N))+f"\nTOTAL {T[-1]:.1f}\n"); print(open("/tmp/chap.txt").read(),flush=True)
subprocess.run(cmd,check=True);print("FINISHED")
