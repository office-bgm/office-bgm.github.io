# 公開前に実行: 中身から版の印を作って index.html と v.txt に書き、変わっていたらバージョン番号を1つ増やす
import re,hashlib,datetime,os
s=open('index.html').read();no=re.search(r"NO='([^']*)'",s)[1]
b=re.sub(r"NO='[^']*'","NO='0'",re.sub(r"VER='\w+'","VER='0'",re.sub(r'scene\.js\?v=\w+','scene.js?v=0',s)))
v=hashlib.sha1((b+open('scene.js').read()).encode()).hexdigest()[:8]
if v!=open('v.txt').read().strip() or no=='0':
    n=int(re.match(r'\d+',no)[0]) or int(os.popen('git -C ../office-bgm.github.io rev-list --count HEAD').read());d=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)));no=f'{n+1}（{d.month}/{d.day}）'
open('index.html','w').write(b.replace("VER='0'",f"VER='{v}'").replace("NO='0'",f"NO='{no}'").replace('scene.js?v=0','scene.js?v='+v));open('v.txt','w').write(v);print(v,no)
