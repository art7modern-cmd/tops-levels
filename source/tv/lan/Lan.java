package com.tops.app;
import java.io.*;import java.nio.file.*;
/** فحص LanServer وTvFiles على الكمبيوتر بدل الموبايل: السيرفر الحقيقي للاعبين، وسيرفر ثانٍ يقوم مقام جسر TopsTV (التلفزيون والمضيف). تشغيل: run.sh */
public class Lan{
 static LanServer a,b;
 public static void main(String[] v)throws Exception{ // docs, مجلد مؤقت, عنوان الموقع المحلي
  final String docs=v[0];
  TvFiles f=new TvFiles(p->new FileInputStream(docs+"/"+(p.equals("files.txt")?"tv/files.txt":p)),new File(v[1]),v[2]);
  a=new LanServer(f::pad,m->b.broadcast("{M0"+m+"}"));
  b=new LanServer(p->{InputStream i=p.equals("/host.html")?new FileInputStream(v[3]+"/host.html"):f.open(p,2);if(i==null&&Files.exists(Paths.get(docs+p)))i=new FileInputStream(docs+p);return i==null?null:i.readAllBytes();},m->{
   String s=m.substring(2,m.length()-1);
   if(m.charAt(1)=='O')a.room(s);else if(m.charAt(1)=='H')b.broadcast("{M1"+s+"}");else{a.broadcast(s);b.broadcast("{N"+s+"}");}});
  a.start();b.start();b.room("bridgebridge1");f.lock(true);new Thread(()->{try{for(int i=0;i<5;i++){Thread.sleep(4000);f.sync(true);}}catch(Exception e){}}).start();
  System.out.println(LanServer.ip()+" "+a.port()+" "+b.port());System.out.flush();
  while(System.in.read()>=0);
 }}
