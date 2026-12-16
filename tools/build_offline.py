#!/usr/bin/env python3
"""라오 패스 오프라인판: 앱의 11개 학습 화면과 홈을 HTML 파일 하나로 묶어요.

python3 tools/build_offline.py                                  -> offline/lao-pass-offline.html
python3 tools/build_offline.py docs/index.html --pwa            -> 아이폰·아이패드용 웹 앱
python3 tools/build_offline.py android/assets/index.html --apk  -> 안드로이드 앱 화면
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / 'web'
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
APK = '--apk' in sys.argv
PWA = '--pwa' in sys.argv
OUT = pathlib.Path(ARGS[0] if ARGS else ROOT / 'offline' / 'lao-pass-offline.html')
PAGES = ['base', 'deep', 'b-study', 'b-prac', 'b-test', 'i-study', 'i-prac', 'i-test', 'a-study', 'a-prac', 'a-test']

HELPER = r"""<script>
/* 라오 패스 오프라인: 화면 사이 링크를 앱 안에서 열어요. */
(function(){
var P=null;try{P=window.parent!==window&&window.parent.LaoOff?window.parent.LaoOff:null}catch(e){P=null}
if(P)document.documentElement.classList.add('in-app');
document.addEventListener('click',function(e){
 var a=e.target&&e.target.closest?e.target.closest('a[href]'):null;if(!a)return;
 var h=a.getAttribute('href')||'';
 var m=/^([\w-]+)\.html(#[\w-]*)?$/.exec(h);
 if(m){e.preventDefault();if(P)P.open(m[1],m[2]||'');return}
 if(h.charAt(0)==='#'){e.preventDefault();var id=h.slice(1),el=id?document.getElementById(id):null;
  if(el){if(el.tagName==='DETAILS')el.open=true;el.scrollIntoView({behavior:'smooth',block:'start'})}else if(!id){window.scrollTo(0,0)}}
},true);
})();
</script>"""


TTS = r"""<script>
/* 라오 패스 앱: 휴대폰의 음성 엔진으로 라오어를 읽어요. */
(function(){var B=null;try{B=window.LaoTTS||(window.parent&&window.parent.LaoTTS)||null}catch(e){B=null}if(!B)return;
var voices=[],ss={onvoiceschanged:null,speaking:false,pending:false,paused:false,
 getVoices:function(){return voices.slice()},speak:function(u){try{B.speak(String(u&&u.text||''),+(u&&u.rate)||1)}catch(e){}},
 cancel:function(){try{B.stop()}catch(e){}},pause:function(){},resume:function(){},addEventListener:function(){},removeEventListener:function(){}};
window.SpeechSynthesisUtterance=function(t){this.text=t==null?'':String(t);this.lang='';this.rate=1;this.pitch=1;this.volume=1;this.voice=null};
try{Object.defineProperty(window,'speechSynthesis',{value:ss,configurable:true,writable:true})}catch(e){try{window.speechSynthesis=ss}catch(e2){}}
var n=0;(function poll(){var st=0;try{st=B.state()}catch(e){st=2}
 if(st===1){voices=[{lang:'lo-LA',name:'Lao',default:true,localService:true,voiceURI:'lo-LA'}];if(typeof ss.onvoiceschanged==='function'){try{ss.onvoiceschanged()}catch(e){}}}
 else if(st===0&&n++<60)setTimeout(poll,250)})();
})();
</script>"""


WIDGET_JS = r"""/* ---------- 홈 화면 위젯: 진도에 맞는 복습 카드를 앱에 넘겨요 ---------- */
let lastW='';
function pushWidget(){
 try{if(!window.LaoWidget)return;const r=reviewSet(progress());if(!r)return;
  const key=JSON.stringify(r);if(key===lastW)return;lastW=key;
  r.at=Date.now();window.LaoWidget.update(JSON.stringify(r))}catch(e){}
}
setInterval(pushWidget,5000);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')pushWidget()});
window.LaoOff.pushWidget=()=>{lastW='';pushWidget()};
pushWidget();"""


def js_string(s):
    s = json.dumps(s, ensure_ascii=False)
    return s.replace('</', '<\\/').replace('<!--', '<\\!--').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


pages = {}
for p in PAGES:
    html = (APP / f'{p}.html').read_text(encoding='utf-8')
    tag = '<script src="inapp.js"></script>'
    assert html.count(tag) == 1, p
    html = html.replace(tag, HELPER)
    if APK:
        i = html.index('<head>') + len('<head>')
        html = html[:i] + '\n' + TTS + html[i:]
    assert not re.search(r'(src|href)="https?:', html), p
    pages[p] = html

vocab = json.loads((APP / 'vocab.json').read_text(encoding='utf-8'))
shell = (APP / 'index.html').read_text(encoding='utf-8')


def cut(s, start, end, new=''):
    i = s.index(start)
    j = s.index(end, i) + len(end) if end else len(s)
    return s[:i] + new + s[j:]


# 머리: 제목, 검색 설명
shell = shell.replace('<title>라오 패스</title>', '<title>라오 패스 오프라인</title>')
shell = re.sub(r'<meta name="claude:search"[^>]*>\n', '', shell)
shell = shell.replace('<span class="brand">라오 패스 <span class="lo">ພາສາລາວ</span></span>',
                      '<span class="brand">라오 패스 <span class="lo">ພາສາລາວ</span></span>')
shell = shell.replace('<span id="sync">진도 불러오는 중</span>', '<span id="sync">오프라인</span>')
extra_css = (
    '.warn{background:light-dark(#fff4e0,#3a2a0e);color:var(--ink);border:2px solid var(--gold);border-radius:16px;padding:14px 18px;margin:16px 0 0}'
    '.warn b{display:block;margin-bottom:4px}'
    'textarea{width:100%;min-height:96px;font:13px/1.4 ui-monospace,monospace;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:12px;padding:10px}'
    '.row{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}'
    '.row button{background:var(--acc);color:var(--acc-ink);border:0;border-radius:999px;padding:10px 16px;min-height:44px;font-weight:700}'
    '.row button.ghost{background:transparent;color:var(--acc);border:2px solid var(--acc)}'
    '#bkMsg{min-height:1.4em;margin:4px 0 0;color:var(--muted)}'
    '#view iframe{background:var(--bg)}'
)
shell = shell.replace('</style>', extra_css + '\n</style>')

# 본문: 경고, 진도 안내, 진도 옮기기
warn = ('<div class="warn" id="warn" hidden><b>이렇게 연 파일에서는 진도가 저장되지 않아요</b>'
        '공부는 할 수 있지만 창을 닫으면 기록이 사라져요. Chrome 주소창에 '
        '<code>file:///sdcard/Download/lao-pass-offline.html</code> 을 입력해서 다시 열어 보세요.</div>\n')
shell = shell.replace('<div class="path" id="path"></div>', warn + '<div class="path" id="path"></div>')
new_notes = '''<h2>오프라인 진도</h2>
<div class="note">
<p>이 파일은 인터넷 없이 열려요. 진도는 이 휴대폰의 브라우저 안에만 저장되고, 온라인 라오 패스 앱이나 계정의 진도와는 따로예요.</p>
<p>파일을 지우거나 다른 이름으로 다시 받아도 진도는 브라우저에 남지만, 브라우저 데이터를 지우면 함께 지워져요. 가끔 아래 전체 진도 코드를 만들어 메모장 같은 곳에 보관해 두면 안전해요.</p>
<p id="syncNote"></p>
</div>

<h2>진도 옮기기</h2>
<div class="note">
<p><b>전체 진도 코드</b>는 이 오프라인 파일의 모든 진도를 한 번에 담아요. 온라인 라오 패스 앱, 설치용 앱, 다른 휴대폰의 오프라인 파일과 주고받거나 백업할 때 써요. 온라인 앱에서는 홈 아래쪽 <b>전체 진도 코드</b> 칸에서 만들고 불러와요.</p>
<textarea id="bk" aria-label="전체 진도 코드" placeholder="여기에 코드가 나와요. 불러올 때는 코드를 붙여 넣어요."></textarea>
<div class="row"><button type="button" id="bkMake">전체 진도 코드 만들기</button><button type="button" class="ghost" id="bkCopy">복사</button><button type="button" class="ghost" id="bkLoad">코드로 불러오기</button></div>
<p id="bkMsg" role="status"></p>
<p><b>화면 하나만 옮길 때</b>는 그 화면 아래쪽에 있는 <b>진도 백업</b>을 써요. 온라인 앱과 이 파일은 같은 학습 화면이라 코드가 서로 맞아요.</p>
<ol>
<li>가져올 쪽에서 같은 화면(예: 기초 완성)을 열고 <b>백업 코드 만들기</b>를 눌러 코드를 복사해요.</li>
<li>받을 쪽에서 같은 화면을 열고 코드를 붙여 넣은 뒤 <b>코드로 불러오기</b>를 눌러요.</li>
</ol>
<p>진도가 있는 화면만 옮기면 돼요: 기초 코스, 심화 과정, 기초·중급·고급 완성, 그리고 단계마다 종합 연습이나 레벨 테스트 중 하나(둘이 기록을 함께 써요).</p>
</div>
</main>'''
shell = cut(shell, '<h2>진도와 위젯</h2>', '</main>', new_notes)

# 스크립트: 데이터 넣고, 동기화와 위젯 코드 빼기
data_js = ('const PAGES={' + ','.join(f'{json.dumps(k)}:{js_string(v)}' for k, v in pages.items()) + '};\n'
           'let VOCAB=' + js_string(json.dumps(vocab, ensure_ascii=False, separators=(',', ':'))) + ';VOCAB=JSON.parse(VOCAB);\n')
shell = shell.replace("const KEYS=[", data_js + "const KEYS=[", 1)
shell = shell.replace("const meta=json(ls.get('laoApp.sync'),{});\nconst saveMeta=()=>ls.set('laoApp.sync',JSON.stringify(meta));\n", '')
shell = cut(shell, "let VOCAB=null;\nfetch('vocab.json')", "catch(()=>{});\n")

route_js = r'''/* ---------- 학습 화면 열기 (파일 안에 든 화면) ---------- */
const frame=$('#frame');let showing=null,loaded=null;
function fileOf(id){return id.startsWith('base-')?'base':id}
function open(id){location.hash=id}
function openUnit(){
 let doc=null;try{doc=frame.contentDocument}catch(e){}
 if(!doc||!showing||!showing.startsWith('base-'))return;
 const el=doc.getElementById(showing.slice(5));if(el){el.open=true;setTimeout(()=>el.scrollIntoView({block:'start'}),60)}
}
function route(){
 const h=location.hash.slice(1);
 const ok=h==='deep'||/^[abi]-(study|prac|test)$/.test(h)||/^base(-u\d+)?$/.test(h);
 if(!ok){document.body.classList.remove('reading');$('#homeBtn').hidden=true;showing=null;loaded=null;frame.removeAttribute('srcdoc');render();return}
 document.body.classList.add('reading');$('#homeBtn').hidden=false;
 if(showing===h)return;showing=h;
 const f=fileOf(h);
 if(loaded===f){openUnit();return}
 loaded=f;frame.srcdoc=PAGES[f];
}
frame.addEventListener('load',()=>{openUnit()});
window.addEventListener('hashchange',route);
$('#homeBtn').onclick=()=>{location.hash='home'};
window.LaoOff={open(name,frag){if(!PAGES[name])return;const id=(name==='base'&&/^#u\d+$/.test(frag))?'base-'+frag.slice(1):name;if(location.hash.slice(1)===id){showing=null;loaded=null}location.hash=id;route()}};

/* ---------- 저장 확인 ---------- */
let STORE_OK=false;
try{localStorage.setItem('laoOff.check','1');STORE_OK=localStorage.getItem('laoOff.check')==='1';localStorage.removeItem('laoOff.check')}catch(e){STORE_OK=false}
$('#sync').textContent=STORE_OK?'이 기기에 저장':'저장 안 됨';
$('#warn').hidden=STORE_OK;
$('#syncNote').textContent=STORE_OK?'지금 이 브라우저에 진도가 저장되고 있어요.':'지금은 진도가 저장되지 않아요. 위 안내대로 다시 열어 주세요.';

/* ---------- 전체 진도 코드 ---------- */
const ALL=KEYS.concat(['laoPath.series.theme']);
const msg=t=>{$('#bkMsg').textContent=t};
$('#bkMake').onclick=()=>{
 const keys={};ALL.forEach(k=>{const v=ls.get(k);if(v!==null)keys[k]=v});
 if(!Object.keys(keys).length){msg('아직 저장된 진도가 없어요.');return}
 $('#bk').value='LAOPASS1:'+btoa(unescape(encodeURIComponent(JSON.stringify({app:'laopass',v:1,at:Date.now(),keys}))));
 msg('코드를 만들었어요. 복사해서 보관하거나 옮길 곳에 붙여 넣어요.');
};
$('#bkCopy').onclick=async()=>{
 const t=$('#bk').value.trim();if(!t){msg('먼저 코드를 만들어요.');return}
 try{await navigator.clipboard.writeText(t);msg('복사했어요.')}catch(e){$('#bk').select();msg('코드를 길게 눌러 직접 복사해 주세요.')}
};
$('#bkLoad').onclick=()=>{
 const t=$('#bk').value.trim();
 let o=null;try{if(!t.startsWith('LAOPASS1:'))throw 0;o=JSON.parse(decodeURIComponent(escape(atob(t.slice(9)))))}catch(e){o=null}
 if(!o||o.app!=='laopass'||!o.keys||typeof o.keys!=='object'){msg('전체 진도 코드가 아니거나 일부가 빠졌어요. 화면별 백업 코드는 그 화면의 진도 백업 칸에 넣어 주세요.');return}
 const ks=Object.keys(o.keys).filter(k=>ALL.indexOf(k)>=0&&typeof o.keys[k]==='string');
 if(!ks.length){msg('코드에 진도가 없어요.');return}
 if(!confirm('이 기기의 진도를 코드에 담긴 진도로 바꿔요. 계속할까요?'))return;
 ALL.forEach(k=>{if(ks.indexOf(k)>=0)ls.set(k,o.keys[k]);else ls.del(k)});
 sel=null;render();msg(STORE_OK?'진도를 불러왔어요.':'불러왔지만 지금은 저장되지 않는 상태예요.');
};
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!showing)render()});
route();
}
</script>'''
shell = cut(shell, '/* ---------- 학습 화면 열기 (앱 안의 iframe) ---------- */', '</script>', route_js)

for bad in ['claude.', 'db.', 'fetch(', 'writeWidget', 'queueWidget', 'checkLocal', 'LaoApp', 'saveMeta', 'meta[']:
    found = [m.start() for m in re.finditer(re.escape(bad), shell.split('const PAGES=')[0] + shell.split(';VOCAB=JSON.parse(VOCAB);')[1])]
    assert not found, (bad, found)

if APK:
    reps = [
        ('<title>라오 패스 오프라인</title>', '<title>라오 패스</title>'),
        ('<b>이렇게 연 파일에서는 진도가 저장되지 않아요</b>공부는 할 수 있지만 창을 닫으면 기록이 사라져요. Chrome 주소창에 <code>file:///sdcard/Download/lao-pass-offline.html</code> 을 입력해서 다시 열어 보세요.',
         '<b>지금은 진도가 저장되지 않아요</b>공부는 할 수 있지만 앱을 닫으면 기록이 사라져요. 앱을 다시 열어도 이 안내가 보이면 휴대폰의 Android System WebView를 업데이트해 보세요.'),
        ('<h2>오프라인 진도</h2>', '<h2>앱 진도</h2>'),
        ('이 파일은 인터넷 없이 열려요. 진도는 이 휴대폰의 브라우저 안에만 저장되고, 온라인 라오 패스 앱이나 계정의 진도와는 따로예요.',
         '이 앱은 인터넷 없이 돌아가요. 진도는 이 휴대폰의 앱 안에만 저장되고, 온라인 라오 패스 앱이나 계정의 진도와는 따로예요.'),
        ('파일을 지우거나 다른 이름으로 다시 받아도 진도는 브라우저에 남지만, 브라우저 데이터를 지우면 함께 지워져요. 가끔 아래 전체 진도 코드를 만들어 메모장 같은 곳에 보관해 두면 안전해요.',
         '앱을 지우거나 앱 데이터를 지우면 진도도 함께 지워져요. 앱을 새 버전으로 덮어 설치하면 진도는 남아요. 가끔 아래 전체 진도 코드를 만들어 메모장 같은 곳에 보관해 두면 안전해요.'),
        ('지금 이 브라우저에 진도가 저장되고 있어요.', '지금 이 앱에 진도가 저장되고 있어요.'),
        ('위 안내대로 다시 열어 주세요.', '위 안내를 확인해 주세요.'),
        ('이 오프라인 파일의 모든 진도를 한 번에 담아요. 온라인 라오 패스 앱, 설치용 앱, 다른 휴대폰의 오프라인 파일과',
         '이 앱의 모든 진도를 한 번에 담아요. 온라인 라오 패스 앱, 다른 휴대폰의 설치용 앱이나 오프라인 파일과'),
        ('앱을 지우거나 앱 데이터를 지우면 진도도 함께 지워져요.', '홈 화면의 라오 패스 복습 위젯도 이 진도를 따라 바뀌어요. 앱을 지우거나 앱 데이터를 지우면 진도도 함께 지워져요.'),
        ('온라인 앱과 이 파일은 같은 학습 화면이라', '온라인 앱과 이 앱은 같은 학습 화면이라'),
        ("document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!showing)render()});",
         "document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!showing)render()});\n" + WIDGET_JS),
    ]
    for a, b in reps:
        assert shell.count(a) == 1, a
        shell = shell.replace(a, b)

if PWA:
    reps = [
        ('<title>라오 패스 오프라인</title>',
         '<title>라오 패스</title>\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#0b3b2a">\n'
         '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
         '<meta name="apple-mobile-web-app-title" content="라오 패스">\n<meta name="apple-mobile-web-app-status-bar-style" content="black">\n'
         '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n<link rel="icon" href="icons/icon-192.png">'),
        ('<b>이렇게 연 파일에서는 진도가 저장되지 않아요</b>공부는 할 수 있지만 창을 닫으면 기록이 사라져요. Chrome 주소창에 <code>file:///sdcard/Download/lao-pass-offline.html</code> 을 입력해서 다시 열어 보세요.',
         '<b>지금은 진도가 저장되지 않아요</b>공부는 할 수 있지만 창을 닫으면 기록이 사라져요. Safari의 개인정보 보호 브라우징을 끄거나, 홈 화면에 추가한 아이콘으로 열어 주세요.'),
        ('<h2>오프라인 진도</h2>', '<h2>앱 진도</h2>'),
        ('이 파일은 인터넷 없이 열려요. 진도는 이 휴대폰의 브라우저 안에만 저장되고, 온라인 라오 패스 앱이나 계정의 진도와는 따로예요.',
         '홈 화면에 추가하면 처음 한 번 내려받은 뒤로는 인터넷 없이 열려요. 진도는 이 기기의 이 앱 안에만 저장되고, 온라인 라오 패스 앱, 계정, Safari에서 연 페이지의 진도와는 따로예요.'),
        ('파일을 지우거나 다른 이름으로 다시 받아도 진도는 브라우저에 남지만, 브라우저 데이터를 지우면 함께 지워져요.',
         '홈 화면에서 앱을 지우거나 Safari 방문 기록과 웹사이트 데이터를 지우면 진도도 함께 지워져요.'),
        ('지금 이 브라우저에 진도가 저장되고 있어요.', '지금 이 기기에 진도가 저장되고 있어요.'),
        ('이 오프라인 파일의 모든 진도를 한 번에 담아요. 온라인 라오 패스 앱, 설치용 앱, 다른 휴대폰의 오프라인 파일과',
         '이 앱의 모든 진도를 한 번에 담아요. 온라인 라오 패스 앱, 안드로이드 설치용 앱, 오프라인 파일, 다른 기기의 이 앱과'),
        ('온라인 앱과 이 파일은 같은 학습 화면이라', '온라인 앱과 이 앱은 같은 학습 화면이라'),
        ("document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!showing)render()});",
         "document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!showing)render()});\n"
         "if('serviceWorker' in navigator&&location.protocol==='https:'){navigator.serviceWorker.register('sw.js').catch(()=>{})}"),
    ]
    for a, b in reps:
        assert shell.count(a) == 1, a
        shell = shell.replace(a, b)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(shell, encoding='utf-8')
print(OUT, OUT.stat().st_size)
