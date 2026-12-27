# 올리기 전에 한 번: python tools/stamp.py
# 파일 내용이 바뀌면 주소 뒤의 ?v= 도 바뀌게 해서, 브라우저가 기억해 둔 옛 파일을 보여 주지 않게 한다
import hashlib,json,os,re
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def h(*fs):
    m=hashlib.md5()
    for f in fs:
        if os.path.exists(P+f):
            b=open(P+f,'rb').read();m.update(b.replace(b'\r\n',b'\n') if f.endswith(('.js','.css')) else b)
    return m.hexdigest()[:8]
def put(f,t):open(P+f,'w',encoding='utf8',newline='').write(t)
K=sorted({f.rsplit('.',1)[0] for d in('models','thumbs') for f in os.listdir(P+d)})
put('js/ver.js','// tools/stamp.py 가 만든 파일 — 직접 고치지 말 것\nconst V='+json.dumps({k:h(f'models/{k}.glb',f'thumbs/{k}.webp') for k in K},separators=(',',':'))+';\nexport const thumb=k=>`thumbs/${k}.webp?v=${V[k]||0}`,model=k=>`models/${k}.glb?v=${V[k]||0}`;\n')
js=[f for f in sorted(os.listdir(P+'js')) if f.endswith('.js') and re.search(r'^\s*(import|export)\b',open(P+'js/'+f,encoding='utf8').read(),re.M)]
imp={'three':'./vendor/three.module.js',**{f'./js/{f}':f'./js/{f}?v={h("js/"+f)}' for f in js if f!='app.js'}}
for f in('index.html','story.html','teacher.html'):
    t=open(P+f,encoding='utf8',newline='').read()
    t=re.sub(r'(<script type="importmap">).*?(</script>)',lambda m:m[1]+json.dumps({'imports':imp},separators=(',',':'))+m[2],t,flags=re.S)
    t=re.sub(r'(src|href)="((?:js/)?[\w-]+\.(?:js|css))(?:\?v=\w+)?"',lambda m:f'{m[1]}="{m[2]}?v={h(m[2])}"',t)
    put(f,t)
print(len(K),'물건',len(js),'js')
