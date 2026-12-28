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

rep(' <a class="helpbtn julbtn" href="jul.html">❄ Saknar du julen? Testa vår vintriga julutgåva</a>', ' <a class="helpbtn julbtn" href="index.html">Till vanliga spelet</a>')
rep('content="https://elnatsspel.energikontor.se/og.png"', 'content="https://elnatsspel.energikontor.se/og_jul.png"')
rep('content="https://elnatsspel.energikontor.se/"', 'content="https://elnatsspel.energikontor.se/jul.html"')
rep('<meta property="og:title" content="Regionnätsspelet">', '<meta property="og:title" content="Regionnätsspelet – julutgåvan ❄">')
rep('· ny förfrågan', '· 🎁 ny förfrågan')
rep('<p class="foot">', '<p class="godjul">God jul!</p><p class="foot">')
# julutgåvan har ljus bakgrund och ljus karta, så den tvingas till ljust tema (annars blir texten ljus på ljust i mörkt läge)
rep('<html lang="sv">', '<html lang="sv" data-theme="light">')
rep('<title>Regionnätsspelet</title>', '<title>Regionnätsspelet – julutgåvan</title>')
rep('<h1>Regionnätsspelet</h1>', '<h1>Regionnätsspelet <span class="julbadge">Julspecial</span></h1>')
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
    s = s.replace("['%s'," % a, "['%s'," % b).replace("q.sub='%s'" % a, "q.sub='%s'" % b).replace("'%s':[" % a, "'%s':[" % b)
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
const JUL_SUB={
'Batterifabrik för elrenslädar':null,
'Halstablettfabrik':['Efter all julsång och glögg är efterfrågan på halstabletter rekordhög.','Tomtarna hesa av alla ho-ho-ho vill ha fler halstabletter.'],
'Halkbekämpningsfabrik':['Snö och is gör att efterfrågan på halkbekämpning ökar kraftigt.','Vägarna ska vara säkra för släden och julhandeln.'],
'Julgransodling och trävaror':['Julgranarna ska sågas, torkas och paketeras innan december.','Granskogen räcker inte till alla julgranar, så verksamheten ska växa.'],
'Glittergruva':['Glittret till årets julpynt bryts i gruvan.','Efterfrågan på glitter och julkulor har aldrig varit högre.'],
'Snöbollsförsvarsindustri':['Inför årets stora snöbollskrig behövs mer utrustning.','Snöfortens försvar ska moderniseras innan nästa vinter.'],
'Släde- och mekanikverkstad':['Släderna ska servas inför julaftons stora leveransrusch.','Verkstaden bygger nya medar och växlar åt tomtens släde.'],
'Julfärgs- och kemiindustri':['Julpyntets färger och glasyr tillverkas med processkemi som kräver mycket el.','Efterfrågan på julfärg och glasyr har ökat.'],
'Pepparkaks- och livsmedelsindustri':['Pepparkaksdegen ska kavlas, gräddas och packas i stor skala före jul.','Julbordet ska vara dukat, och bagerierna behöver mer ugnskapacitet.'],
'Kärnteknisk industri (vintervärme)':['Vintervärmen till tomtestugorna ska vara stabil hela mörka månaden.','Tomtarna vill ha jämn och fossilfri värme under de kallaste veckorna.'],
'Presentpappersbruk':['Efterfrågan på presentpapper och snören har ökat inför julklappsrushen.','Pappersbruket kör för fullt för att alla julklappar ska bli inslagna.'],
'Gjuteri för julgransfötter':['Julgransfötterna gjuts av metall, och ugnarna behöver mycket el.','Fler julgranar kräver fler stabila julgransfötter.'],
'Bioteknik för pepparkaksjäst':['Forskarna vill odla fram en ny, mer hållbar pepparkaksjäst.','Laboratorier och odlingsrum behöver jämn el hela dygnet.'],
'Växthus för julstjärnor':['Julstjärnor och hyacinter ska blomma i tid till advent.','Växthusen behöver belysning och värme under de mörka månaderna.']
};
const julNote=r=>{const a=r.swap?['Tomtarna har slutat tillverka, och datacentret tar över fabrikens abonnemang.']:r.sub==='Jultomtens verkstad'?['Tomtarna flyttar verkstaden från Nordpolen. Julklapparna tillverkas med ren, fossilfri el, och hela byn får jobb.']:((r.sub&&JUL_SUB[r.sub])||JUL_TXT[r.kind]||[]); if(!a.length) return ''; const g=state.game, i=((r.mw||0)+(r.host||'').length+(g?g.round:0))%a.length; return `<small class="julq">Klarar elnätet julruschen?</small> <small class="julnote">❄ ${a[i]}</small> `};
const KN=x=>""")


# Jultomtens verkstad: särskild fabrik med högsta nytta, förekommer bara en gång (slumpad kommun och år, en gång per spel)
rep("const t=NYTTA_TAB[kind]; if(!t) return [0,0,0];", "const t=NYTTA_TAB[kind]; if(!t) return [0,0,0];\n  if(kind==='batt'&&sub==='Jultomtens verkstad') return [5,5,5];")
rep("    /* Case 1, 2029: fabriken i Knivsta", "    /* julutgåvan: Jultomtens verkstad kommer en gång per spel, år och kommun slumpas (men är fasta för ett givet case). Case 1:s fasta år 2028 och 2029 lämnas orörda. */\n    {const rv=mulberry(((g.seed||GAME_SEED)*6007+11)|0), yrs=[1,2,3,4,5,6,7].filter(y=>!(gameCase(g).dc&&(y===2||y===3))), vy=yrs[Math.floor(rv()*yrs.length)], vh=km[Math.floor(rv()*km.length)]; if(g.round===vy){const qv={kind:'batt',mw:30,host:vh,sub:'Jultomtens verkstad'}; g.reqs[0]={...qv,from:'Tomtarna på Nordpolen'}}}\n    /* Case 1, 2029: fabriken i Knivsta")

# --- utseende: snötäckt karta, vinterfärger, fallande snö ---
CSS = """
body.jul{--bg:#E4EEF6}
.julx{font-weight:600;color:#c0392b}
body.jul .sea,body.jul.gskin .sea{fill:#6bbcf0}
body.jul .land2,body.jul.gskin .land2{fill:#f6fafd;stroke:#6f8396;stroke-width:1.1;opacity:1}
body.jul .land,body.jul.gskin .land{fill:#e3f0fa;stroke:#6f8396;stroke-width:2.2}
body.jul .land:hover,body.jul.gskin .land:hover{fill:#d2e8f7}
.julbadge{display:inline-block;vertical-align:middle;background:#d92d20;color:#fff;font-family:inherit;font-weight:700;font-size:16px;line-height:1;border-radius:10px;padding:6px 12px;margin-left:8px}
.julq{display:block;font-weight:700;font-size:15px;margin:6px 0 0;color:#13202c}
.godjul{font-family:inherit;font-style:italic;font-weight:800;font-size:30px;line-height:1.1;color:#d92d20;margin:14px 0 4px;text-align:center}
body.jul .decor path[fill="#2f9e5a"]{fill:#2f7a52}
.snowcap{fill:#fff;stroke:none}
.julnote{display:block;color:#a8322a;margin:4px 0 2px;font-style:italic}
#snowfall{position:fixed;inset:0;pointer-events:none;z-index:50;overflow:hidden}
#snowfall i{position:absolute;top:-12px;color:#fff;text-shadow:0 0 3px rgba(60,90,120,.7);animation:snowfall linear infinite;font-style:normal;user-select:none}
@keyframes snowfall{to{transform:translate3d(var(--dx,30px),108vh,0) rotate(180deg)}}
@media (prefers-reduced-motion:reduce){#snowfall{display:none}}
</style>"""
rep("</style>", CSS)
# paket och små snöhus bland träden
rx(r"return out\.map\(o=>`<g transform=", "return out.map((o,i)=>i%9===4?julGift(o):i%9===8?julHouse(o):`<g transform=")
rep("let DECOR=null;", r'''let DECOR=null;
const julGift=o=>`<g transform="translate(${o.x.toFixed(1)} ${o.y.toFixed(1)}) scale(${o.sc.toFixed(2)})" pointer-events="none"><ellipse cx="0" cy="5" rx="10" ry="3" fill="#fff"/><rect x="-6" y="-6" width="12" height="11" rx="1.5" fill="#d92d20" stroke="#1f2a3a" stroke-width="1.3"/><rect x="-1.4" y="-6" width="2.8" height="11" fill="#ffd23f"/><rect x="-6" y="-1.6" width="12" height="2.8" fill="#ffd23f"/><path d="M0 -6C-4 -12 -8 -7 0 -6C8 -7 4 -12 0 -6z" fill="#ffd23f" stroke="#1f2a3a" stroke-width="1"/></g>`;
const julHouse=o=>`<g transform="translate(${o.x.toFixed(1)} ${o.y.toFixed(1)}) scale(${(o.sc*0.95).toFixed(2)})" pointer-events="none"><ellipse cx="0" cy="5" rx="11" ry="3" fill="#fff"/><rect x="4" y="-13" width="3.4" height="7" fill="#a33" stroke="#1f2a3a" stroke-width="1"/><circle cx="6" cy="-16" r="2.2" fill="#fff" opacity=".85"/><rect x="-8" y="-5" width="16" height="10" fill="#d92d20" stroke="#1f2a3a" stroke-width="1.3"/><path d="M-10 -4L0 -12L10 -4z" fill="#fff" stroke="#1f2a3a" stroke-width="1.3" stroke-linejoin="round"/><rect x="-2" y="0" width="4" height="5" fill="#ffd23f"/></g>`;''')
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
