# أصوات لعبة «ما هذا الصوت؟»: تسجيلات CC0 من game-sound-effects (OpenGameArt / Freesound FSD50K / Kenney)
# سطر: ملف | اسم | مجموعة | المصادر (بتنلزق ورا بعض)
import numpy as np,subprocess,json,os,sys
sys.path.insert(0,os.path.dirname(__file__));from sfx import rd,lv,fo,SR
O='/home/claude/tops-levels/docs/tv/snd/'
L='''rooster|ديك|a|freesound/rooster-2
chicken|دجاجة|a|freesound/chicken-4
duck|بطة|a|freesound/duck-2
owl|بومة|a|freesound/owl-1
frog|ضفدع|a|opengameart/frog-1 opengameart/frog-2 opengameart/frog-1
monkey|قرد|a|freesound/monkey-1
wolf|ذئب|a|freesound/wolf_howl-1
bee|نحلة|a|freesound/bee-1
cat|قطة|a|opengameart/cat-2 opengameart/cat-3
dog|كلب|a|opengameart/dog-1 opengameart/dog-2 opengameart/dog-3 opengameart/dog-4
cow|بقرة|a|opengameart/cow-1 opengameart/cow-1
horse|حصان|a|opengameart/horse-1 opengameart/horse-1
sheep|خروف|a|opengameart/sheep-1 opengameart/sheep-2 opengameart/sheep-3
seagull|نورس|a|opengameart/seagull-1
crow|غراب|a|opengameart/crow-1 opengameart/crow-1 opengameart/crow-1
crickets|صرصور الليل|a|opengameart/crickets-1
bird|عصفور|a|opengameart/bird-1
train|صفارة قطار|v|opengameart/steam_whistle-1 opengameart/steam_whistle-2
heli|مروحية|v|opengameart/helicopter-1
plane|طائرة|v|opengameart/airplane-1
siren|سيارة إسعاف|v|opengameart/siren-1
car|تشغيل سيارة|v|opengameart/car_start-1
horn|زمور سيارة|v|opengameart/car_horn-1 opengameart/car_horn-1 opengameart/car_horn-1
bike|جرس دراجة|v|opengameart/bicycle_bell-1 opengameart/bicycle_bell-1
rain|مطر|n|opengameart/rain-1
thunder|رعد|n|opengameart/thunder-1
sea|أمواج البحر|n|opengameart/ocean_wave-1 opengameart/ocean_wave-4
wind|رياح|n|opengameart/wind-1
fire|نار مشتعلة|n|opengameart/campfire-1
drip|قطرات ماء|n|freesound/drip-1
door|جرس الباب|h|opengameart/doorbell-1 opengameart/doorbell-1
phone|هاتف قديم|h|opengameart/phone_ring-1
flush|ماء المرحاض|h|opengameart/toilet_flush-1
snore|شخير|h|freesound/snore-1
heart|دقات القلب|h|opengameart/heartbeat-2 opengameart/heartbeat-2 opengameart/heartbeat-2
eat|شخص يقرمش الطعام|h|opengameart/eat-1 opengameart/eat-2 opengameart/eat-3 opengameart/eat-4
pour|سكب الماء في كأس|h|opengameart/pour-2
fry|قلي الطعام|h|freesound/frying_sizzle-1
page|تقليب صفحات كتاب|t|opengameart/page_turn-1 opengameart/page_turn-2 opengameart/page_turn-3 opengameart/page_turn-5
camera|كاميرا|t|opengameart/camera-1 opengameart/camera-2 opengameart/camera-3
scissors|مقص|t|opengameart/scissors-1 opengameart/scissors-2 opengameart/scissors-3 opengameart/scissors-4 opengameart/scissors-1
saw|منشار|t|opengameart/sawing-2
drill|مثقاب كهربائي|t|opengameart/drill-1 opengameart/drill-3
hammer|مطرقة|t|opengameart/hammer-1 opengameart/hammer-2 opengameart/hammer-3 opengameart/hammer-4 opengameart/hammer-5
typing|كتابة على الحاسوب|t|opengameart/typing-1
zipper|سحّاب ثوب|t|opengameart/zipper-1
cards|خلط ورق اللعب|t|casino-audio/card-shuffle
dice|رمي النرد|t|casino-audio/dice-shake-1 casino-audio/dice-throw-1
match|إشعال عود ثقاب|t|freesound/matchstick-3 freesound/matchstick-1
trumpet|بوق|m|freesound/trumpet-1
tamb|دف|m|freesound/tambourine-5
drums|طبل|m|opengameart/drumroll-1
'''
if __name__=='__main__':
    J=[]
    for l in L.strip().split('\n'):
        f,n,g,s=l.split('|');P=[]
        for x in s.split():
            try:a=rd(x)
            except Exception:print('!!',x);continue
            e=np.where(abs(a)>.02*abs(a).max())[0];a=lv(a[max(0,e[0]-200):e[-1]],.85);P+=[a,np.zeros(int(.22*SR))]
        a=np.concatenate(P[:-1])[:int(4.6*SR)]
        r=np.sqrt((a**2).mean());a=np.tanh(a*min(4,.16/r));a=fo(a,min(.35,len(a)/SR/4))
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',O+f+'.mp3'],input=a.astype(np.float32).tobytes(),check=True);J.append([f,n,g]);print(f,round(len(a)/SR,1),end=' ')
    open('/home/claude/tops-levels/docs/tv/snd/list.js','w').write('var SB='+json.dumps(J,ensure_ascii=False,separators=(',',':'))+';\n')
