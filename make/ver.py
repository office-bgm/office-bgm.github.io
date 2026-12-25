# 公開前に実行: 中身から版の番号を作り、index.html と v.txt に書く
import re,hashlib
s=open('index.html').read();b=re.sub(r"VER='\w+'","VER='0'",re.sub(r'scene\.js\?v=\w+','scene.js?v=0',s))
v=hashlib.sha1((b+open('scene.js').read()).encode()).hexdigest()[:8]
open('index.html','w').write(b.replace("VER='0'",f"VER='{v}'").replace('scene.js?v=0','scene.js?v='+v));open('v.txt','w').write(v);print(v)
