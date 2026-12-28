const A=require('aedes'),http=require('http'),ws=require('ws'),{createWebSocketStream}=ws;
(async()=>{const a=A.Aedes&&A.Aedes.createBroker?await A.Aedes.createBroker():new(A.Aedes||A)();const s=http.createServer();new ws.Server({server:s,handleProtocols:p=>'mqtt'}).on('connection',(c,r)=>a.handle(createWebSocketStream(c),r));s.listen(8899,()=>console.log('up'))})();
