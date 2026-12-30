#!/bin/sh
# سهرة كاملة على السيرفر الحقيقي LanServer.java (بلا أندرويد). run.sh "رموز الجولات" ثواني. بدو جافا وbroker.js شغّال على 8899
cd "$(dirname "$0")"; R=$PWD/../../..; T=$(mktemp -d); javac -d $T/c $R/android/app/src/main/java/com/tops/app/LanServer.java $R/android/app/src/main/java/com/tops/app/TvFiles.java Lan.java || exit 1
mkfifo $T/in; java -cp $T/c com.tops.app.Lan $R/docs $T/f http://127.0.0.1:8140 $PWD < $T/in > $T/out 2>$T/err & P=$!; exec 9> $T/in
while ! [ -s $T/out ]; do sleep .3; done; export LAN="$(cat $T/out)"; echo "$LAN"; timeout ${2:-240} python3 ../test_rounds.py "${1:-qdg}" 170 lan; kill $P; grep -v Picked $T/err; ls $T/f | wc -l
