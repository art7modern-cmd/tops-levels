/* وصل التلفزيون بالموبايلات: MQTT صغير فوق WebSocket، والرسائل مشفّرة بمفتاح من رمز الغرفة (الرمز بالـ QR بس) */
var BK=window.TV_BK||["wss://broker.emqx.io:8084/mqtt","wss://broker.hivemq.com:8884/mqtt","wss://mqtt.eclipseprojects.io:443/mqtt","wss://test.mosquitto.org:8081/mqtt"];
function rnd32(){try{var a=new Uint32Array(1);crypto.getRandomValues(a);return a[0]}catch(e){return Math.random()*4294967296>>>0}}
function newCode(b){var s="",c="abcdefghjkmnpqrstuvwxyz23456789";for(var i=0;i<12;i++)s+=c.charAt(rnd32()%c.length);return b+s}
function keyOf(code){var k=[],h=2166136261;for(var r=0;r<9;r++){for(var i=0;i<code.length;i++){h^=code.charCodeAt(i)+r*131;h=Math.imul(h,16777619);h^=h>>>13}h=Math.imul(h^h>>>16,2246822507);k.push((h^h>>>15)>>>0)}return k}
function chacha(k,n,ctr){var s=[1634760805,857760878,2036477234,1797285236,k[0],k[1],k[2],k[3],k[4],k[5],k[6],k[7],ctr,n[0],n[1],n[2]],x=s.slice();
 function R(a,b){return a<<b|a>>>32-b}function Q(a,b,c,d){x[a]=x[a]+x[b]|0;x[d]=R(x[d]^x[a],16);x[c]=x[c]+x[d]|0;x[b]=R(x[b]^x[c],12);x[a]=x[a]+x[b]|0;x[d]=R(x[d]^x[a],8);x[c]=x[c]+x[d]|0;x[b]=R(x[b]^x[c],7)}
 for(var i=0;i<10;i++){Q(0,4,8,12);Q(1,5,9,13);Q(2,6,10,14);Q(3,7,11,15);Q(0,5,10,15);Q(1,6,11,12);Q(2,7,8,13);Q(3,4,9,14)}
 var o=new Uint8Array(64);for(i=0;i<16;i++){var v=x[i]+s[i]|0;o[i*4]=v;o[i*4+1]=v>>>8;o[i*4+2]=v>>>16;o[i*4+3]=v>>>24}return o}
function xor(b,k,n){var o=new Uint8Array(b.length),K;for(var i=0;i<b.length;i++){if(!(i&63))K=chacha(k,n,i>>>6);o[i]=b[i]^K[i&63]}return o}
function toU(s){s=unescape(encodeURIComponent(s));var b=new Uint8Array(s.length);for(var i=0;i<b.length;i++)b[i]=s.charCodeAt(i);return b}
function frU(b){var s="";for(var i=0;i<b.length;i+=4096)s+=String.fromCharCode.apply(null,b.subarray(i,i+4096));return decodeURIComponent(escape(s))}
/* sub/pub: "h" = للتلفزيون، "p" = لكل الموبايلات */
function Net(code,sub,onMsg,onSt){
 var K=keyOf(code),T="topstv/"+K[8].toString(36)+K[0].toString(36).slice(0,3)+code.slice(-3)+"/",url=BK[+code.charAt(0)]||BK[0],ws,ok=0,pt,ct,rt,dead=0,buf=new Uint8Array(0),me=this;
 function str(s){var b=toU(s),o=new Uint8Array(b.length+2);o[0]=b.length>>8;o[1]=b.length;o.set(b,2);return o}
 function pk(h,parts){var n=0,i,L=[];for(i=0;i<parts.length;i++)n+=parts[i].length;var m=n;do{var d=m%128;m=m/128|0;L.push(m?d|128:d)}while(m);var o=new Uint8Array(1+L.length+n);o[0]=h;o.set(L,1);var p=1+L.length;for(i=0;i<parts.length;i++){o.set(parts[i],p);p+=parts[i].length}return o}
 function raw(b){try{if(ws&&ws.readyState===1)ws.send(b.buffer)}catch(e){}}
 function set(v){if(ok!==v){ok=v;me.ok=v;onSt&&onSt(v)}}
 function open(){if(dead)return;clearTimeout(rt);buf=new Uint8Array(0);var w;try{w=ws=new WebSocket(url,"mqtt")}catch(e){return again()}w.binaryType="arraybuffer";
  ct=setTimeout(function(){try{w.close()}catch(e){}},8000);
  w.onopen=function(){raw(pk(16,[str("MQTT"),new Uint8Array([4,2,0,40]),str("tt"+rnd32().toString(36)+rnd32().toString(36))]))};
  w.onmessage=function(e){if(w!==ws)return;var a=new Uint8Array(e.data),n=new Uint8Array(buf.length+a.length);n.set(buf);n.set(a,buf.length);buf=n;while(eat()){}};
  w.onclose=w.onerror=function(){if(w!==ws)return;ws=null;clearTimeout(ct);clearInterval(pt);set(0);again()}}
 function again(){if(!dead){clearTimeout(rt);rt=setTimeout(open,1500)}}
 function eat(){if(buf.length<2)return 0;var n=0,m=1,i=1,d;do{if(i>=buf.length)return 0;d=buf[i++];n+=(d&127)*m;m*=128}while(d&128);if(buf.length<i+n)return 0;var h=buf[0]>>4,b=buf.subarray(i,i+n);buf=buf.slice?buf.slice(i+n):new Uint8Array(buf.subarray(i+n));
  if(h===2){clearTimeout(ct);if(b[1])return ws.close(),0;raw(pk(130,[new Uint8Array([0,1]),str(T+sub),new Uint8Array([0])]));clearInterval(pt);pt=setInterval(function(){raw(new Uint8Array([192,0]))},25000)}
  else if(h===9)set(1);
  else if(h===3){var t=b[0]<<8|b[1],p=b.subarray(t+2);if(p.length>12){try{var v=new DataView(p.buffer,p.byteOffset,12),j=JSON.parse(frU(xor(p.subarray(12),K,[v.getUint32(0),v.getUint32(4),v.getUint32(8)])))}catch(e){return 1}onMsg(j)}}
  return 1}
 me.ok=0;me.pub=function(to,o){var n=[rnd32(),rnd32(),rnd32()],h=new Uint8Array(12),v=new DataView(h.buffer);v.setUint32(0,n[0]);v.setUint32(4,n[1]);v.setUint32(8,n[2]);raw(pk(48,[str(T+to),h,xor(toU(JSON.stringify(o)),K,n)]))};
 me.close=function(){dead=1;try{ws.close()}catch(e){}};me.kick=function(){if(!ws||ws.readyState>1)open()};open()}
