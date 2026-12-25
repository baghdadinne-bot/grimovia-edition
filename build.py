import json,glob,os,shutil,html,re
e=html.escape
def load(p): return json.load(open(p,encoding='utf-8'))
S=load('contenu/reglages.json'); url=(S.get('url') or '').rstrip('/')
C={p.replace(os.sep,'/'):load(p) for p in glob.glob('contenu/categories/*.json')}
L=[]
for p in glob.glob('contenu/livres/*.json'):
    b=load(p)
    if b.get('visible'): b['slug']=re.sub(r'[^a-z0-9-]+','-',os.path.basename(p)[:-5].lower()); L.append(b)
L.sort(key=lambda b:(b.get('ordre') or 999,b['titre']))
shutil.rmtree('public',ignore_errors=True); shutil.copytree('images','public/images'); shutil.copy('style.css','public')
try:
    from PIL import Image,ImageOps
    for b in L:
        p='public'+b.get('couverture','')
        if os.path.isfile(p):
            im=ImageOps.exif_transpose(Image.open(p)).convert('RGB'); im.thumbnail((900,1400))
            out=os.path.splitext(p)[0]+'-web.jpg'; im.save(out,quality=88); b['couverture']=out[6:]
except ImportError: pass
def img(b): return (b.get('couverture') or '').lstrip('/')
def card(b): return f'<a class="card" data-c="{e(b.get("categorie") or "")}" href="livre-{b["slug"]}.html"><div class="c"><img src="{e(img(b))}" alt="Couverture : {e(b["titre"])}" loading="lazy"></div><h3>{e(b["titre"])}</h3></a>'
def txt(k,d): return f'<p class="txt">{e(S.get(k) or d)}</p>'
NAV=[('index','Accueil'),('bibliotheque','Bibliothèque'),('biographie','Biographie'),('edition','GRIMOVIA ÉDITION'),('contact','Contact')]
pages=[]
def page(n,title,desc,body,extra=''):
    pages.append(n); t=f'{title} | Nassim Baghdadi'
    can=f'<link rel="canonical" href="{url}/{"" if n=="index" else n+".html"}">' if url else ''
    menu=''.join(f'<a href="{a}.html">{x}</a>' for a,x in NAV)
    open(f'public/{n}.html','w',encoding='utf-8').write(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t)}</title><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(t)}">{can}{extra}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond&family=Jost&display=swap"><link rel="stylesheet" href="style.css"></head><body><header><a href="index.html"><img class="logo" src="images/logo.jpg" alt="GRIMOVIA"></a><nav class="menu">{menu}</nav></header><main>{body}</main><footer>Nassim Baghdadi, GRIMOVIA ÉDITION<br><a href="mentions.html">Mentions légales</a></footer></body></html>')
top=[b for b in L if b.get('avant')]; rest=[b for b in L if not b.get('avant')]
person='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"Person","name":"Nassim Baghdadi","jobTitle":"Auteur"})+'</script>'
page('index','Auteur','Les livres de Nassim Baghdadi, GRIMOVIA ÉDITION.',f'<div class="dark"><h1>Nassim Baghdadi</h1><p class="sub">{e(S.get("accroche") or "GRIMOVIA ÉDITION")}</p><div class="top">{"".join(map(card,top))}</div></div><section><h2>Également au catalogue</h2><div class="g">{"".join(map(card,rest))}</div></section>',person)
cats=sorted(C.items(),key=lambda x:x[1].get('ordre') or 999)
filt='<button data-f="" aria-pressed="true">Tous</button>'+''.join(f'<button data-f="{e(k)}" aria-pressed="false">{e(v["nom"])}</button>' for k,v in cats if any(b.get('categorie')==k for b in L))
js="<script>document.querySelectorAll('[data-f]').forEach(x=>x.onclick=()=>{document.querySelectorAll('[data-f]').forEach(y=>y.setAttribute('aria-pressed',y==x));document.querySelectorAll('.card').forEach(c=>c.style.display=!x.dataset.f||c.dataset.c==x.dataset.f?'':'none')})</script>"
page('bibliotheque','Bibliothèque','Tous les livres de Nassim Baghdadi par catégorie.',f'<section><h1>Bibliothèque</h1><p>{filt}</p><div class="g">{"".join(map(card,L))}</div></section>{js}')
for b in L:
    links=''.join(f'<a class="btn" rel="noopener" href="{e(b[k])}">{n} sur Amazon</a>' for k,n in (('kindle','Kindle'),('broche','Broché')) if b.get('liens_verifies') and str(b.get(k) or '').startswith('https://'))
    cat=C.get(b.get('categorie'),{}).get('nom','')
    isbn=f'<p>ISBN : {e(b["isbn"])}</p>' if b.get('isbn') else ''
    page('livre-'+b['slug'],b['titre'],(b.get('resume') or b.get('sous_titre') or b['titre'])[:155],f'<section class="fiche"><img src="{e(img(b))}" alt="Couverture : {e(b["titre"])}"><div><h1>{e(b["titre"])}</h1><p><em>{e(b.get("sous_titre") or "")}</em></p><p>{e(cat)}</p><p class="txt">{e(b.get("resume") or "")}</p>{isbn}{links}</div></section>')
page('biographie','Biographie','Biographie de Nassim Baghdadi.','<section><h1>Biographie</h1>'+txt('biographie','Biographie à compléter.')+'</section>')
page('edition','GRIMOVIA ÉDITION','GRIMOVIA ÉDITION, imprint de Nassim Baghdadi.','<section><h1>GRIMOVIA ÉDITION</h1>'+txt('edition','Présentation à compléter.')+'</section>')
m=S.get('email'); page('contact','Contact','Contacter Nassim Baghdadi.','<section><h1>Contact</h1>'+(f'<a href="mailto:{e(m)}">{e(m)}</a>' if m else '<p>Adresse e-mail à compléter.</p>')+'</section>')
page('mentions','Mentions légales','Mentions légales.','<section><h1>Mentions légales</h1>'+txt('mentions','À compléter : responsable de publication, statut, adresse, hébergeur.')+'</section>')
robots='User-agent: *\nAllow: /\n'
if url:
    robots+=f'Sitemap: {url}/sitemap.xml\n'
    open('public/sitemap.xml','w').write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{url}/{"" if n=="index" else n+".html"}</loc></url>' for n in pages)+'</urlset>')
open('public/robots.txt','w').write(robots)
print(len(L),'livres')
