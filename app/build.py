import base64, json, os
# Gera app/index.html (versao leve) e dist-html/Reiatsu Atelie.html (tudo embutido, usado no app desktop)
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
VER=json.load(open('../desktop/package.json'))['version']
r=lambda f:open(f,encoding='utf-8').read()
t=r('tpl.html').replace('__APPVER__',VER)
page=(t.replace('__BUNDLE__',r('bundle.json').replace('<','\\u003c'))
 .replace('__RELICS__',r('relics_app.json').replace('<','\\u003c'))
 .replace('__PATHS__',r('paths.json').replace('<','\\u003c'))
 .replace('__NEWS__',r('news.json').replace('</','<\\/'))
 .replace('__VMLINES__',r('vmlines.json'))
 .replace('__FBACQ__',r('fbacq.json'))
 .replace('__VZX__',r('vzx.json').replace('<','\\u003c'))
 .replace('__VZREC__',r('vzrec.json'))
 .replace('__LEVEL__',r('lvl.json').replace('<','\\u003c'))
 .replace('__ACT__',r('act.json').replace('<','\\u003c'))
 .replace('__ITEMS__',r('items.json').replace('<','\\u003c')))
open('index.html','w',encoding='utf-8').write(page)
st=page
for f in ['app_atlas.webp','hollow_atlas.webp','hollow_regions.webp','ress_atlas.webp','relic_icons.webp','app_warp.png','icon.png','mob_atlas.webp','moto_atlas.webp','items_atlas.webp','vz_masks.webp']:
  uri='data:image/'+('webp' if f.endswith('webp') else 'png')+';base64,'+base64.b64encode(open(f,'rb').read()).decode()
  st=st.replace("'"+f+"'","'"+uri+"'").replace('"'+f+'"','"'+uri+'"')
st=st.replace('<link rel="artifact-thumbnail" href="thumb.png">\n','').replace('<script type="application/json" id="claude-artifacts-manifest">{"permissions": []}</script>\n','')
bb=base64.b64encode(open('builds.html','rb').read()).decode()
i=st.rfind('</body>');st=st[:i]+"<script>const BUILDS_B64='"+bb+"';</script>\n"+st[i:]
os.makedirs('../dist-html',exist_ok=True)
open('../dist-html/Reiatsu Atelie.html','w',encoding='utf-8').write(st)
print('ok',VER)
