#!/bin/sh
# بيكبّر رقم نسخة لعبة التلفزيون (index.html + ver.txt). شغّله قبل كل رفع
cd "$(dirname "$0")/../../docs/tv" && n=$(($(cat ver.txt)+1)) && sed -i "s/^var V=[0-9]*;/var V=$n;/" index.html && echo $n > ver.txt && python3 ../../source/tv/files.py && echo "النسخة $n"
