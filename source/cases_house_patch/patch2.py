import re
NEW_ROOMS='''const ROOMS=[
 {id:"kitchen",n:"المطبخ",x:618,y:126,w:187,h:191,fl:"#f3e3c3",tags:["water"]},
 {id:"bath",n:"الحمام",x:453,y:100,w:152,h:160,fl:"#cfeaf7",tags:["water"]},
 {id:"salon",n:"الصالون",x:553,y:360,w:252,h:248,fl:"#f3c98b",tags:[]},
 {id:"kids",n:"غرفة الأولاد",x:214,y:365,w:191,h:243,fl:"#d9ecc0",tags:["bed"]},
 {id:"bed",n:"غرفة النوم",x:214,y:122,w:222,h:195,fl:"#f6d2dc",tags:["bed"]},
 {id:"balc",n:"الملعب",x:579,y:746,w:217,h:135,fl:"#e7dccb",tags:["out"]}];
const ROOM_ADJ_OLD=[["kitchen","bath"],["kitchen","salon"],["bath","kids"],["salon","kids"],["salon","bed"],["kids","balc"],["bed","balc"]];
const ROOM_ADJ_NEW=[["bed","bath"],["bath","kitchen"],["bed","kids"],["kitchen","salon"],["kids","balc"],["salon","balc"]];
let ROOM_ADJ=ROOM_ADJ_NEW,HCLUE=null;
function houseSVG(){let s=`<image href="img/house.webp" x="0" y="0" width="1000" height="1000" preserveAspectRatio="none"/>`;
 ROOMS.forEach(o=>{const w=o.n.length*15+34;s+=`<rect x="${o.x+o.w/2-w/2}" y="${o.y+4}" width="${w}" height="34" rx="17" fill="#ffffff" stroke="#26315f" stroke-width="4"/><text x="${o.x+o.w/2}" y="${o.y+29}" text-anchor="middle" font-size="22" font-weight="800" fill="#1e2a5a">${o.n}</text>`});
 if(HCLUE)s+=`<image href="img/k_${HCLUE.k}.webp" x="${HCLUE.x-HCLUE.s/2}" y="${HCLUE.y-HCLUE.s/2}" width="${HCLUE.s}" height="${HCLUE.s}"/>`;
 return s}
'''
def patch(s):
    a=s.index('const ROOMS=['); b=s.index('function sceneHouse(n,R){')
    s=s[:a]+NEW_ROOMS+s[b:]
    def R(x,y):
        nonlocal s
        assert s.count(x)==1,x[:60]; s=s.replace(x,y)
    R('{room:"kitchen",title:"لغز الكنافة 🍰",','{room:"kitchen",clue:{k:"plate",x:705,y:262,s:62},title:"لغز الكنافة 🍰",')
    R('{room:"bed",owner:1,title:"نظارة جدو 👓",','{room:"bed",owner:1,clue:{k:"book",x:358,y:280,s:58},title:"نظارة جدو 👓",')
    R('{room:"balc",owner:3,title:"وردة ماما 🌹",intro:"أحدهم قطف وردة ماما من البلكونة! 🌹 من كان هناك؟",q:"من قطف وردة ماما؟ 🌹"}',
      '{room:"balc",title:"شبّاك الجيران ⚽",intro:"طلعت الكورة من الملعب وكسرت شبّاك الجيران! ⚽😱 من كان في الملعب؟",q:"من شاط الكورة؟ ⚽"}')
    R('story=FORCE||pick(HOUSE,R);S=sceneHouse(sp.n,R);','story=FORCE||pick(HOUSE,R);HCLUE=story.clue||null;S=sceneHouse(sp.n,R);')
    R('owner:2,title:"مزهرية تيتا 🏺",','owner:2,clue:{k:"vbroken",x:618,y:455,s:66},title:"مزهرية تيتا 🏺",')
    R('function makeWeek(){FORCE=WEEK.story;','function makeWeek(){FORCE=WEEK.story;ROOM_ADJ=ROOM_ADJ_OLD;')
    R(';FORCE=null;if(lv)lv.week=1;return lv}',';FORCE=null;ROOM_ADJ=ROOM_ADJ_NEW;if(lv)lv.week=1;return lv}')
    return s
