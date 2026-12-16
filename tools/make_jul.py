#!/usr/bin/env python3
"""Skapar jul.html (julutgåvan av Regionnätsspelet) från index.html.
Spelet är detsamma; bara texter, namn och utseende är julmässiga och kartan snötäckt.
index.html ändras aldrig. Körs automatiskt vid publicering (se .github/workflows/pages.yml).
En ersättning som inte hittar sitt mönster hoppas över med en varning, så att publiceringen aldrig stoppas."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
s = (root/'index.html').read_text(encoding='utf-8')

def rep(a, b, count=1):
    global s
    if a not in s:
        print('VARNING: hittade inte', a[:60].replace('\n', ' '), file=sys.stderr); return
    s = s.replace(a, b, count)

def rx(pat, b, flags=re.S):
    global s
    n = re.subn(pat, lambda m: b, s, count=1, flags=flags)
    if n[1] == 0: print('VARNING: hittade inte', pat[:60], file=sys.stderr)
    s = n[0]

rep(' <a class="helpbtn julbtn" href="jul.html">❄ Testa vår vintriga julutgåva</a>', ' <a class="helpbtn julbtn" href="index.html">Till vanliga spelet</a>')
rep('content="https://elnatsspel.energikontor.se/og.png"', 'content="https://elnatsspel.energikontor.se/og_jul.png"')
rep('content="https://elnatsspel.energikontor.se/"', 'content="https://elnatsspel.energikontor.se/jul.html"')
rep('<meta property="og:title" content="Regionnätsspelet">', '<meta property="og:title" content="Regionnätsspelet – julutgåvan ❄">')
rep('<title>Regionnätsspelet</title>', '<title>Regionnätsspelet – julutgåvan</title>')
rep('<h1>Regionnätsspelet</h1>', '<h1>Regionnätsspelet <span class="julx">– julutgåvan ❄</span></h1>')
rep('<body', '<body class="jul"', 1) if '<body class=' not in s else rep('<body class="', '<body class="jul ', 1)
rep("KEY='rns_notice_seen'", "KEY='rns_notice_seen_jul'")
rep('Pröva i ett förenklat, fiktivt regionnät över Uppsala län.', 'Pröva i ett förenklat, fiktivt regionnät över Uppsala län. I julutgåvan är spelet detsamma, men det är vinter, snö på marken och förfrågningarna kommer från tomtar, renar och pepparkaksbagare.')

# --- namn på etableringar och avsändare ---
rx(r"const GAME_SRC=\{.*?\n\};", """const GAME_SRC={
  dc:['Tomtens Molntjänst','Renlogistik Data AB','Julklappsmolnet','Lucia Cloud'],
  batt:['Tomtens Industrikoncern','Nordpolens Industri','Ett lokalt tomteföretag','Renindustrier AB'],
  h2:['Rudolf Vätgas','Glögg & Gas AB','Nordpolen Energi','Snöflingan Teknik'],
  ladd:['Tomtens Paketdistribution','Renpost Logistik','Julklappsexpressen','Glad Jul Frakt'],
  vind:['Snöstorms Vindkraft','Vinterbris Energi','Isvind AB','Lucia Vind']
};""")
JUL_FABS = {'Batterifabrik':'Batterifabrik för elrenslädar','Läkemedelsindustri':'Halstablettfabrik','Betongfabrik':'Halkbekämpningsfabrik',
 'Trävaruindustri':'Julgransodling och trävaror','Gruvindustri':'Glittergruva','Försvarsindustri':'Snöbollsförsvarsindustri',
 'Mekanisk industri':'Släde- och mekanikverkstad','Kemiindustri':'Julfärgs- och kemiindustri','Livsmedelsindustri':'Pepparkaks- och livsmedelsindustri',
 'Kärnteknisk industri':'Kärnteknisk industri (vintervärme)','Pappers- och massaindustri':'Presentpappersbruk','Stål- och gjuteriindustri':'Gjuteri för julgransfötter',
 'Bioteknik- och medicinteknikindustri':'Bioteknik för pepparkaksjäst','Växthusodling':'Växthus för julstjärnor'}
for a, b in JUL_FABS.items():
    s = s.replace("['%s'," % a, "['%s'," % b).replace("q.sub='%s'" % a, "q.sub='%s'" % b)
rx(r"const GAME_FAB=\[.*?\];", "const GAME_FAB=['Pepparkaksbageriet','Julgransfot AB','Glittergruppen','Marsipanfabriken','Tomtebolaget','Julskinksverket','Lussebullen AB','Glöggbryggeriet','Snöskovelverket','Julkortstryckeriet','Nordic Ljusstake','Isbrytar Mekaniska','Kolbullefabriken','Knäckebolaget Jul','Adventsljus Syd','Kanelbullsfabriken','Tomtedräkter Nord','Renfoder AB','Skidvalls Verkstad','Mandelmassan','Julmust Bryggeri','Ullvantar & Lappar','Snöröjning Industri','Kakel & Kamin','Brasved Norr','Pulkaverket','Vinterkläder Mälar','Gran & Garn','Lingonsylt Fabriken','Isskulptur Verkstad'];")
rep("const KN=x=>x.sub||KINDS[x.kind].name;", "const JUL_KN={dc:'Julklappsdatacenter',h2:'Elektrolysör för julgrön vätgas',ladd:'Paketlogistikcenter',vind:'Vindpark i snöyran'};\nconst KN=x=>x.sub||JUL_KN[x.kind]||KINDS[x.kind].name;")
rep("const ART = {kommun:'En kommunlast',dc:'Ett datacenter',batt:'En batterifabrik',h2:'En elektrolysör',ladd:'Ett logistikcenter',vind:'En vindpark',",
    "const ART = {kommun:'En kommunlast',dc:'Ett julklappsdatacenter',batt:'En batterifabrik',h2:'En elektrolysör för julgrön vätgas',ladd:'Ett paketlogistikcenter',vind:'En vindpark i snöyran',")

# --- berättelse på förfrågningskortet ---
rep("<small>${r.swap?`Fabriken är en del av kommunlasten", "${julNote(r)}<small>${r.swap?`Fabriken är en del av kommunlasten")
rep("const KN=x=>", """const JUL_TXT={
  dc:['Behöver ström till julhandelns streamingtjänster och tomtens kundregister.','Servrarna håller värmen i snön och ska hålla reda på alla önskelistor.'],
  batt:['Efterfrågan på batterier till elrenslädar och julbelysning har rusat.','Renarna vill ha tystare och snålare släder.'],
  h2:['Vill göra grön vätgas till julgrönt bränsle för släden.','Elektrolysen ska hålla Nordpolens vintertrafik fossilfri.'],
  ladd:['Julklappsrushen kräver fler sorteringsmaskiner och laddning av hela lastbilsflottan.','Paketen ska ut före jul, och bilarna ska laddas samtidigt.'],
  vind:['Vintervindarna blåser, och vindparken vill blåsa in el i nätet.','Snöstormarna gör att det blåser som bäst just när det är kallt.']
};
const julNote=r=>{const a=r.swap?['Tomtarna har slutat tillverka, och datacentret tar över fabrikens abonnemang.']:(JUL_TXT[r.kind]||[]); if(!a.length) return ''; const g=state.game, i=((r.mw||0)+(r.host||'').length+(g?g.round:0))%a.length; return `<small class="julnote">❄ ${a[i]}</small> `};
const KN=x=>""")

# --- utseende: snötäckt karta, vinterfärger, fallande snö ---
CSS = """
body.jul{--bg:#E4EEF6}
.julx{font-weight:600;color:#c0392b}
body.jul .sea,body.jul.gskin .sea{fill:#b9dcee}
body.jul .land2,body.jul.gskin .land2{fill:#f4f8fb;stroke:#6f8396;stroke-width:1.1;opacity:1}
body.jul .land,body.jul.gskin .land{fill:#ffffff;stroke:#6f8396;stroke-width:2.2}
body.jul .land:hover,body.jul.gskin .land:hover{fill:#e8f3fb}
body.jul .decor path[fill="#2f9e5a"]{fill:#2f7a52}
.snowcap{fill:#fff;stroke:none}
.julnote{display:block;color:#a8322a;margin:4px 0 2px;font-style:italic}
#snowfall{position:fixed;inset:0;pointer-events:none;z-index:50;overflow:hidden}
#snowfall i{position:absolute;top:-12px;color:#fff;text-shadow:0 0 3px rgba(60,90,120,.7);animation:snowfall linear infinite;font-style:normal;user-select:none}
@keyframes snowfall{to{transform:translate3d(var(--dx,30px),108vh,0) rotate(180deg)}}
@media (prefers-reduced-motion:reduce){#snowfall{display:none}}
</style>"""
rep("</style>", CSS)
# snö på träden: vit topp på granarna och trädkronorna
rep("""'<path d="M0 -13L5.5 -4H-5.5z M0 -9L7 1H-7z" fill="#2f9e5a" stroke="#1f2a3a" stroke-width="1.3" stroke-linejoin="round"/>':'<circle cx="0" cy="-6" r="5.5" fill="#46b866" stroke="#1f2a3a" stroke-width="1.3"/>'""",
    """'<path d="M0 -13L5.5 -4H-5.5z M0 -9L7 1H-7z" fill="#2f9e5a" stroke="#1f2a3a" stroke-width="1.3" stroke-linejoin="round"/><path class="snowcap" d="M0 -13L2.9 -8.2L0 -9.4L-2.9 -8.2z M0 -9L3.4 -3.8L0 -5L-3.4 -3.8z"/>':'<circle cx="0" cy="-6" r="5.5" fill="#cfe3d8" stroke="#1f2a3a" stroke-width="1.3"/><path class="snowcap" d="M-4.6 -8.4A5.5 5.5 0 0 1 4.6 -8.4Q0 -6.6 -4.6 -8.4z"/>'""")
# fallande snö
rep("</body>", """<div id="snowfall" aria-hidden="true"></div>
<script>
(function(){const el=document.getElementById('snowfall'); if(!el||matchMedia('(prefers-reduced-motion:reduce)').matches) return;
 const ch=['❄','❅','❆','•'];
 for(let i=0;i<46;i++){const f=document.createElement('i'); f.textContent=ch[i%ch.length]; f.style.left=(Math.random()*100)+'vw'; f.style.fontSize=(8+Math.random()*14)+'px'; f.style.opacity=.55+Math.random()*.4;
  f.style.animationDuration=(9+Math.random()*12)+'s'; f.style.animationDelay=(-Math.random()*20)+'s'; f.style.setProperty('--dx',(Math.random()*80-40)+'px'); el.appendChild(f)}})();
</script>
</body>""")
(root/'jul.html').write_text(s, encoding='utf-8')
print('jul.html skapad,', len(s), 'tecken')
