#!/bin/bash
# ينسخ أدوات الترجمة للمستودع ثم يرفع: bash sync.sh "رسالة"
cd /home/claude/w; D=/home/claude/tops-levels/source/translate
cp -f build.mjs pack.mjs pack_js.js pack.css rec.py rec_en.txt rec_de.txt rec_all.json rec_tr.json kui.txt miss.json shn.txt shn.mjs msgs.txt logo_s.txt lt.py lo.py sync.sh $D/ 2>/dev/null
for f in mak.py mak.txt tales_*.txt tales.py cards.txt cards_do.mjs ice.py ice.txt;do [ -f $f ]&&cp -f $f $D/;done
cd /home/claude/tops-levels;git add -A;git commit -qm "$1";git pull -q --rebase origin main&&git -c push.negotiate=true push -q origin HEAD:main;git log --oneline -2;git status -sb|head -2
