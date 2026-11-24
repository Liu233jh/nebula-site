import re, os, json

SRC = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = SRC + '../'

def rd(p):
    return open(SRC + p, encoding='utf-8').read()

AS = json.load(open(SRC + 'assets.json'))
BASE = AS['base']

def u(k):
    return BASE + AS[k]

# ---- LQIP 内联（极小，直接进 assets.json 占位） ----
for i in range(1, 5):
    AS[f'g{i}lq'] = 'data:image/webp;base64,' + rd(f'lq/g{i}-lq.b64').strip()

old = rd('poster-src.html')
css = re.search(r'<style>(.*?)</style>', old, re.S).group(1)
poster = re.search(r'(<section class="poster">.*?</section>)', old, re.S).group(1)
poster = re.sub(r'<div class="topbar">.*?</div>\s*(?=<div class="poster-body">)', '', poster, flags=re.S)
marquee = re.search(r'(<div class="marquee".*?</div>\s*</div>\s*</div>)', old, re.S).group(1)
main = re.search(r'<main id="main">(.*?)</main>', old, re.S).group(1)
home = ('<section class="page on" data-page="home">\n' + poster + '\n' + marquee + '\n'
        + main + '\n' + rd('spark.html') + '\n</section>')

shell = rd('shell.html')

def strip_tags(h):
    return re.sub(r'<[^>]+>', ' ', h).replace('&quot;', '"').replace('&mdash;', '—').replace('&amp;', '&')

def squeeze(t):
    return ' '.join(t.split())

sidx = []
for m in re.finditer(r'<article class="post" data-slug="([^"]+)" data-tags="[^"]*">(.*?)</article>', shell, re.S):
    slug, blk = m.group(1), m.group(2)
    tt = re.search(r'class="post-tt">(.*?)</h2>', blk, re.S)
    bd = re.search(r'class="post-bd-in">(.*?)<div class="post-tags">', blk, re.S)
    sidx.append({'k': '笔记', 'p': 'journal', 's': slug,
                 't': squeeze(strip_tags(tt.group(1))) if tt else '',
                 'b': squeeze(strip_tags(bd.group(1))) if bd else ''})
for m in re.finditer(r'<article class="talk"[^>]*>(.*?)</article>', shell, re.S):
    sidx.append({'k': '说说', 'p': 'talks', 's': '', 't': '说说', 'b': squeeze(strip_tags(m.group(1)))})
for m in re.finditer(r'<li data-rv>(?:<span class="bdg[^"]*">[^<]*</span>)?<span class="vno">([^<]*)</span><p>(.*?)</p></li>', shell, re.S):
    sidx.append({'k': '日志', 'p': 'log', 's': '', 't': '日志 ' + squeeze(strip_tags(m.group(1))),
                 'b': squeeze(strip_tags(m.group(2)))})

giscus = json.load(open(SRC + 'giscus.json'))
shell = (shell.replace('__SINDEX__', json.dumps(sidx, ensure_ascii=False))
              .replace('__GISCUS__', json.dumps(giscus, ensure_ascii=False))
              .replace('__CSS_BASE__', css)
              .replace('__LENIS__', rd('lenis.min.js'))
              .replace('__HOME__', home)
              .replace('__SHOTS__', 'https://cdn.jsdelivr.net/gh/liu233jh/nebula-site@main/shots')
              .replace('__JS__', rd('app.js')))

for i in range(1, 5):
    shell = shell.replace(f'__G{i}__', u(f'g{i}'))
    shell = shell.replace(f'__G{i}LQ__', AS[f'g{i}lq'])
shell = (shell.replace('data:audio/mp3;base64,__MUSIC2__', u('music2'))
              .replace('data:audio/mp3;base64,__MUSIC__', u('music')))

figA = ('<figure class="art" aria-hidden="true"><div class="fbody">'
        f'<img class="fbase" src="{u("full")}" alt="">'
        f'<img class="eopen" src="{u("eopen")}" alt="">'
        f'<img class="eclosed" src="{u("eclosed")}" alt="">'
        '</div></figure>')

ART = '<figure class="art" aria-hidden="true"><img src="__ART__" alt="" decoding="async"></figure>'

ART_LOCAL = 'https://cdn.jsdelivr.net/gh/liu233jh/nebula-site@main/art'

figB = ('<div class="pup" aria-hidden="true"><div class="pbody">'
        f'<img class="pbase" src="{ART_LOCAL}/pbase.webp" alt="">'
        f'<img class="eopen" src="{u("eopen")}" alt="">'
        f'<img class="eclosed" src="{u("eclosed")}" alt="">'
        f'<div class="pbangs"><img src="{u("bangs")}" alt=""></div>'
        f'<img class="pleft" src="{u("pleft")}" alt="">'
        f'<img class="plow" src="{ART_LOCAL}/plow.webp" alt="">'
        f'<div class="rtop"><img src="{u("rtop")}" alt=""></div>'
        f'<img class="rbot" src="{ART_LOCAL}/rbot.webp" alt="">'
        '</div></div>')

os.makedirs(OUT + 'art', exist_ok=True)
for f in ('pbase.webp', 'rbot.webp', 'plow.webp'):
    open(OUT + 'art/' + f, 'wb').write(open(SRC + 'art/' + f, 'rb').read())
print('art assets copied')

# ---- jsDelivr 多级降级链：cdn -> gcore -> testingcf -> github.io ----
_FALLBACK = """<script>(function(){
var doms=['cdn.jsdelivr.net','gcore.jsdelivr.net','testingcf.jsdelivr.net'];
window.__nextSrc=function(s){
  var m=s.match(/https:\\/\\/([a-z0-9.]+)\\.jsdelivr\\.net/);
  if(!m)return null;
  var i=doms.indexOf(m[1]);
  if(i<0||i>=doms.length-1)return s.replace(/https:\\/\\/[a-z0-9.]+\\.jsdelivr\\.net\\/gh\\/liu233jh\\/nebula-site@main\\//,'https://liu233jh.github.io/nebula-site/');
  return s.replace(m[1]+'.jsdelivr.net',doms[i+1]+'.jsdelivr.net');
};
document.addEventListener('error',function(e){
  var t=e.target;if(!t||!t.src)return;
  var n=window.__nextSrc(t.src);
  if(n)t.src=n;
},true);
})();</script>"""
shell = shell.replace('</body>', _FALLBACK + '</body>')

A = shell.replace(ART, figA)
B = shell.replace(ART, figB)
assert '__ART__' not in B, 'B版人物未替换'

os.makedirs(OUT + 'a', exist_ok=True)
open(OUT + 'a/index.html', 'w', encoding='utf-8').write(A)
open(OUT + 'b/index.html', 'w', encoding='utf-8').write(B)
print('A', os.path.getsize(OUT + 'a/index.html') // 1024, 'KB')
print('B', os.path.getsize(OUT + 'b/index.html') // 1024, 'KB')