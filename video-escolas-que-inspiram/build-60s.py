import random, json, os
P=os.path.dirname(os.path.abspath(__file__))
os.makedirs(P+"/compositions",exist_ok=True)
BEAT0, SPB = 0.925, 60/110.0
def beat(n): return round(BEAT0+SPB*n, 3)

NAVY="#081338"; DEEP="#040a22"; GOLD="#e0b04f"; GOLD2="#f6d98b"

def bokeh(seed, n, prefix):
    r=random.Random(seed); out=[]
    for i in range(n):
        s=r.randint(6,46); x=r.randint(20,1880); y=r.randint(40,1060); o=round(r.uniform(.12,.45),2)
        out.append(f'<div class="bk" id="{prefix}-bk{i}" style="width:{s}px;height:{s}px;left:{x}px;top:{y}px;opacity:{o}"></div>')
    return "\n    ".join(out)

def laurel(side, idp):
    import math
    cx,cy,R=128,112,92
    parts=[]
    for i in range(8):
        a=math.radians(100+i*20)
        x=cx+R*math.cos(a); y=cy+R*math.sin(a)
        tang=math.degrees(a)+90
        sz=1-i*0.06
        for off,d in ((-38,1),(38,-1)):
            ox=x+math.cos(a)*d*12; oy=y+math.sin(a)*d*12
            parts.append(f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{6.5*sz:.1f}" ry="{17*sz:.1f}" transform="rotate({tang+off+90:.1f} {ox:.1f} {oy:.1f})"/>')
    a0,a1=math.radians(95),math.radians(250)
    stem=f'M{cx+R*math.cos(a0):.1f} {cy+R*math.sin(a0):.1f} A {R} {R} 0 0 1 {cx+R*math.cos(a1):.1f} {cy+R*math.sin(a1):.1f}'
    tr = 'transform="translate(200,0) scale(-1,1)"' if side=="r" else ""
    return f'''<svg id="{idp}" class="laurel" viewBox="0 0 200 220" width="150" height="165"><defs><linearGradient id="{idp}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD2}"/><stop offset="1" stop-color="#b8862c"/></linearGradient></defs><g {tr} fill="url(#{idp}-g)"><path d="{stem}" stroke="url(#{idp}-g)" stroke-width="3.5" fill="none"/>{"".join(parts)}</g></svg>'''

def words(text, cls, idp):
    return " ".join(f'<span class="{cls}" id="{idp}-w{i}">{w}</span>' for i,w in enumerate(text.split()))

COMMON_CSS=f"""
    .bk{{position:absolute;border-radius:50%;background:radial-gradient(circle,{GOLD2} 0%,rgba(224,176,79,.35) 45%,rgba(224,176,79,0) 70%);}}
    .w{{display:inline-block;}}
"""

# ---------------- INTRO ----------------
INTRO_DUR=6.4
intro=f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;}}
    #intro-bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#1b2f7a 0%,{NAVY} 45%,{DEEP} 100%);}}
    #intro-stage{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}}
    #intro-crest{{display:flex;align-items:center;gap:28px;}}
    #intro-premio{{font-family:'Playfair Display',serif;font-weight:700;font-size:118px;letter-spacing:.06em;color:{GOLD};
      background:linear-gradient(180deg,{GOLD2} 10%,{GOLD} 55%,#a8781f 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
    #intro-premio span{{display:inline-block;background:linear-gradient(180deg,{GOLD2} 10%,{GOLD} 55%,#a8781f 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
    #intro-title{{font-family:'Playfair Display',serif;font-weight:700;font-size:112px;line-height:1.02;color:#fff;text-align:center;margin-top:18px;text-shadow:0 6px 30px rgba(0,0,0,.45);}}
    #intro-rule{{width:520px;height:3px;margin:34px 0 26px;background:linear-gradient(90deg,rgba(224,176,79,0),{GOLD},rgba(224,176,79,0));transform-origin:50% 50%;}}
    #intro-year{{font-weight:700;font-size:46px;letter-spacing:.5em;color:{GOLD2};padding-left:.5em;}}
    #intro-ure{{margin-top:22px;font-weight:600;font-size:28px;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.72);}}
{COMMON_CSS}
  </style>
  <div id="root" data-composition-id="intro" data-width="1920" data-height="1080" data-layout-allow-overflow>
    <div id="intro-bg"></div>
    {bokeh(7,14,"intro")}
    <div id="intro-stage">
      <div id="intro-crest">{laurel("l","intro-laurel-l")}<div id="intro-premio">{"".join(f'<span id="intro-p{i}">{c}</span>' for i,c in enumerate("PRÊMIO"))}</div>{laurel("r","intro-laurel-r")}</div>
      <div id="intro-title">{words("ESCOLAS QUE","w","intro-t1")}<br>{words("INSPIRAM","w","intro-t2")}</div>
      <div id="intro-rule"></div>
      <div id="intro-year">2026</div>
      <div id="intro-ure">Unidade Regional de Ensino de Araçatuba</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#intro-bg",{{scale:1.08}},{{scale:1,duration:{INTRO_DUR},ease:"none"}},0);
    tl.fromTo(".bk",{{y:30}},{{y:-60,duration:{INTRO_DUR},ease:"none"}},0);
    tl.fromTo("#intro-laurel-l",{{opacity:0.6,x:40,rotate:-12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},0);
    tl.fromTo("#intro-laurel-r",{{opacity:0.6,x:-40,rotate:12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},0);
    tl.fromTo("#intro-premio span",{{opacity:0.0,filter:"blur(6px)",y:10}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.35,stagger:0.09,ease:"power4.out"}},0.15);
    tl.fromTo("#intro-title .w",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,stagger:0.12,ease:"power4.out"}},1.25);
    tl.fromTo("#intro-rule",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},1.9);
    tl.fromTo("#intro-year",{{opacity:0,filter:"blur(8px)",scale:1.12}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.6,ease:"expo.out"}},2.05);
    tl.fromTo("#intro-ure",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},2.6);
    // zoom through as the first photo irises open
    tl.fromTo("#intro-stage",{{scale:1,opacity:1,filter:"blur(0px)"}},{{scale:1.35,opacity:0,filter:"blur(14px)",duration:0.55,ease:"power3.in"}},{beat(9)-0.25});
    window.__timelines["intro"] = tl;
  </script>
</template>
"""
open(P+"/compositions/intro.html","w").write(intro)

# ---------------- MONTAGE ----------------
M0=beat(9)          # montage scene start (absolute)
shots=[ # id, beatStart, transition-in, kenburns (s0,s1,x0,x1,y0,y1), caption
 ("trofeus",9,"iris",(1.12,1.0,0,-20,0,0),None),
 ("apresentadora",17,"blur",(1.0,1.08,0,-30,0,10),None),
 ("discurso",23,"cut",(1.08,1.0,-30,0,0,0),None),
 ("plateia",29,"blur",(1.0,1.07,20,-20,0,-10),None),
 ("risada",35,"cut",(1.04,1.12,0,-40,0,10),None),
 ("sorriso",40,"blur",(1.1,1.02,-20,10,0,0),None),
 ("olhar",45,"cut",(1.0,1.08,0,-40,0,0),None),
 ("chamada",50,"whip",(1.08,1.0,30,0,0,0),None),
 ("comemoracao",56,"flash",(1.0,1.08,0,0,10,-10),None),
 ("certificados",63,"blur",(1.08,1.0,0,0,-10,10),None),
 ("escola-ouro",70,"whip",None,None),
 ("alunos-1",78,"flash",(1.0,1.08,20,-30,0,0),None),
 ("alunos-2",84,"cut",(1.08,1.0,-20,20,0,0),None),
]
END_BEAT=91
captions={ # shot id -> (kicker, headline, start offset in shot (s), duration)
 "trofeus":("Prêmio Escolas que Inspiram","Um dia para celebrar quem transforma a educação",0.7,3.4),
 "plateia":(None,"Encontros, histórias e muita emoção",0.5,2.9),
 "comemoracao":(None,"Cada conquista, uma história",0.45,3.3),
 "alunos-1":(None,"A alegria que move a escola",0.45,5.6),
}
LEAD={"blur":0.4,"whip":0.28,"iris":0.0,"cut":0.0,"flash":0.0}
FINALE_ABS=beat(END_BEAT)
MONTAGE_DUR=round(FINALE_ABS-M0+0.7,3)
clips=[];tw=[];caps=[]
for i,(sid,b,tr,kb,cap) in enumerate(shots):
    t_in=beat(b)-M0
    t_out=(beat(shots[i+1][1]) if i+1<len(shots) else FINALE_ABS+0.7)-M0
    nxt=shots[i+1][2] if i+1<len(shots) else None
    start=max(0,t_in-LEAD[tr]); end=t_out  # stays under incoming overlap: incoming starts at t_out-lead(next) which is < t_out
    dur=round(end-start,3); start=round(start,3)
    if sid=="escola-ouro":
        inner=f'''<div class="fx" id="m-{sid}-fx"><img class="ph" id="m-{sid}-bg" src="assets/photos/escola-ouro-fundo.jpg"><div class="ouro-tint" id="m-ouro-tint"></div>
        <div class="ouro-frame" id="m-{sid}-frame"><img id="m-{sid}-img" src="assets/photos/escola-ouro.jpg"></div>
        <div class="ouro-text" id="m-{sid}-text"><div class="kicker" id="m-ouro-k">Escola Ouro 2025</div><div class="ouro-h" id="m-ouro-h">{words("Resultados que inspiram","w","m-ouro-h")}</div><div class="ouro-rule" id="m-ouro-rule"></div><div class="ouro-sub" id="m-ouro-sub">Metas superadas com o compromisso de toda a comunidade escolar</div></div></div>'''
    else:
        inner=f'<div class="fx" id="m-{sid}-fx"><div class="kb" id="m-{sid}-kb"><img class="ph" id="m-{sid}-img" src="assets/photos/{sid}.jpg" data-var-src="foto_{sid.replace("-","_")}"></div></div>'
    clips.append(f'<div class="clip shot" id="m-{sid}" data-start="{start}" data-duration="{dur}" data-track-index="{1+(i%2)}" style="z-index:{10+i}">\n      {inner}\n    </div>')
    # ken burns
    if kb:
        s0,s1,x0,x1,y0,y1=kb
        tw.append(f'tl.fromTo("#m-{sid}-kb",{{scale:{s0},x:{x0},y:{y0}}},{{scale:{s1},x:{x1},y:{y1},duration:{dur},ease:"none"}},{start});')
    else:
        tw.append(f'tl.fromTo("#m-{sid}-bg",{{scale:1.1}},{{scale:1.0,duration:{dur},ease:"none"}},{start});')
        tw.append(f'tl.fromTo("#m-{sid}-frame",{{scale:0.94,y:20,rotate:-1.5}},{{scale:1,y:0,rotate:0,duration:0.9,ease:"expo.out"}},{round(t_in,3)});')
        tw.append(f'tl.fromTo("#m-{sid}-img",{{scale:1.0}},{{scale:1.06,duration:{dur},ease:"none"}},{start});')
        tw.append(f'tl.fromTo("#m-ouro-k",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},{round(t_in+0.45,3)});')
        tw.append(f'tl.fromTo("#m-ouro-h .w",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,stagger:0.08,ease:"power4.out"}},{round(t_in+0.7,3)});')
        tw.append(f'tl.fromTo("#m-ouro-rule",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{round(t_in+1.0,3)});')
        tw.append(f'tl.fromTo("#m-ouro-sub",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.25,ease:"power4.out"}},{round(t_in+1.2,3)});')
        tw.append(f'tl.fromTo("#m-{sid}-text",{{opacity:1,filter:"blur(0px)"}},{{opacity:0,filter:"blur(8px)",duration:0.2,ease:"power2.in"}},{round(t_out-0.45,3)});')
    # transition in
    if tr=="iris":
        tw.append(f'tl.fromTo("#m-{sid}-fx",{{clipPath:"circle(0% at 50% 50%)"}},{{clipPath:"circle(75% at 50% 50%)",duration:0.6,ease:"power3.inOut"}},0);')
    elif tr=="blur":
        tw.append(f'tl.fromTo("#m-{sid}-fx",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:{LEAD[tr]},ease:"power2.out"}},{start});')
    elif tr=="whip":
        tw.append(f'tl.fromTo("#m-{sid}-fx",{{x:700,opacity:0.6,filter:"blur(22px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:{LEAD[tr]+0.12},ease:"expo.out"}},{start});')
    # outgoing for whip
    if nxt=="whip":
        tw.append(f'tl.fromTo("#m-{sid}-fx",{{x:0,filter:"blur(0px)"}},{{x:-700,filter:"blur(22px)",duration:{LEAD["whip"]},ease:"power3.in",immediateRender:false}},{round(t_out-LEAD["whip"],3)});')
    if nxt=="flash":
        tw.append(f'tl.fromTo("#m-flash",{{opacity:0}},{{opacity:0.9,duration:0.12,ease:"power2.in",immediateRender:false}},{round(t_out-0.12,3)});')
        tw.append(f'tl.fromTo("#m-flash",{{opacity:0.9}},{{opacity:0,duration:0.45,ease:"power2.out",immediateRender:false}},{round(t_out,3)});')
    if sid in captions:
        k,h,off,cd=captions[sid]
        cs=round(t_in+off,3); cid=f"m-cap-{sid}"
        kick=f'<div class="kicker" id="{cid}-k">{k}</div>' if k else ""
        caps.append(f'''<div class="clip cap" id="{cid}" data-start="{cs}" data-duration="{cd}" data-track-index="3" style="z-index:60">
      <div class="scrim" id="{cid}-scrim"></div><div class="cap-box" id="{cid}-box"><div class="cap-rule" id="{cid}-rule"></div>{kick}<div class="cap-h" id="{cid}-h">{words(h,"w",cid+"-h")}</div></div>
    </div>''')
        tw.append(f'tl.fromTo("#{cid}-scrim",{{opacity:0}},{{opacity:1,duration:0.5,ease:"power2.out"}},{cs});')
        tw.append(f'tl.fromTo("#{cid}-rule",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{cs});')
        if k: tw.append(f'tl.fromTo("#{cid}-k",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},{round(cs+0.1,3)});')
        tw.append(f'tl.fromTo("#{cid}-h .w",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,stagger:0.08,ease:"power4.out"}},{round(cs+0.25,3)});')
        tw.append(f'tl.fromTo("#{cid}-box",{{opacity:1,filter:"blur(0px)"}},{{opacity:0,filter:"blur(8px)",duration:0.2,ease:"power2.in"}},{round(cs+cd-0.3,3)});')
        tw.append(f'tl.fromTo("#{cid}-scrim",{{opacity:1}},{{opacity:0,duration:0.25,ease:"power2.in",immediateRender:false}},{round(cs+cd-0.3,3)});')

montage=f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;}}
    .shot{{position:absolute;inset:0;overflow:hidden;}}
    .cap{{position:absolute;inset:0;}}
    .ouro-tint{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,19,56,.55) 0%,rgba(8,19,56,.82) 55%,rgba(4,10,34,.92) 100%);}}
    .fx,.kb{{position:absolute;inset:0;}}
    .ph{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}}
    #m-flash{{position:absolute;inset:0;z-index:80;opacity:0;background:radial-gradient(circle at 50% 45%,#fffaf0 0%,{GOLD2} 45%,{GOLD} 100%);mix-blend-mode:screen;}}
    .scrim{{position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(0deg,rgba(4,10,34,.88) 0%,rgba(4,10,34,.55) 45%,rgba(4,10,34,0) 100%);}}
    .cap-box{{position:absolute;left:160px;bottom:140px;max-width:1300px;}}
    .cap-rule{{width:140px;height:4px;background:{GOLD};margin-bottom:22px;transform-origin:0 50%;}}
    .kicker{{font-weight:700;font-size:30px;letter-spacing:.24em;text-transform:uppercase;color:{GOLD2};margin-bottom:14px;}}
    .cap-h{{font-family:'Playfair Display',serif;font-weight:700;font-size:72px;line-height:1.08;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.5);}}
    .ouro-frame{{position:absolute;left:250px;top:75px;width:620px;height:928px;padding:14px;background:linear-gradient(160deg,{GOLD2},{GOLD} 40%,#9c6f1c);box-shadow:0 30px 80px rgba(0,0,0,.55);overflow:hidden;}}
    .ouro-frame img{{width:100%;height:100%;object-fit:cover;display:block;}}
    .ouro-text{{position:absolute;left:1000px;top:0;bottom:0;width:780px;display:flex;flex-direction:column;justify-content:center;}}
    .ouro-h{{font-family:'Playfair Display',serif;font-weight:700;font-size:92px;line-height:1.04;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.5);}}
    .ouro-rule{{width:180px;height:4px;background:{GOLD};margin:34px 0 28px;transform-origin:0 50%;}}
    .ouro-sub{{font-weight:600;font-size:34px;line-height:1.35;color:rgba(255,255,255,.88);max-width:700px;}}
    .w{{display:inline-block;}}
  </style>
  <div id="root" data-composition-id="montage" data-width="1920" data-height="1080" data-layout-allow-overflow data-layout-allow-overlap>
    {chr(10).join("    "+c for c in clips)}
    {chr(10).join("    "+c for c in caps)}
    <div id="m-flash"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    "+t for t in tw)}
    window.__timelines["montage"] = tl;
  </script>
</template>
"""
open(P+"/compositions/montage.html","w").write(montage)

# ---------------- FINALE ----------------
TOTAL=60.0
FD=round(TOTAL-FINALE_ABS,3)
finale=f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;}}
    #f-bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#1b2f7a 0%,{NAVY} 45%,{DEEP} 100%);}}
    .f-stage{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;}}
    #f-parabens{{font-family:'Playfair Display',serif;font-weight:700;font-size:170px;line-height:1;
      background:linear-gradient(180deg,{GOLD2} 10%,{GOLD} 55%,#a8781f 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
    #f-parabens span{{display:inline-block;background:linear-gradient(180deg,{GOLD2} 10%,{GOLD} 55%,#a8781f 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
    #f-line{{font-family:'Playfair Display',serif;font-weight:700;font-size:76px;color:#fff;margin-top:22px;}}
    #f-rule{{width:420px;height:3px;margin:40px 0 30px;background:linear-gradient(90deg,rgba(224,176,79,0),{GOLD},rgba(224,176,79,0));}}
    #f-thanks{{font-weight:600;font-size:34px;line-height:1.4;color:rgba(255,255,255,.85);max-width:1250px;}}
    #f-crest{{display:flex;align-items:center;gap:24px;}}
    #f-premio{{font-family:'Playfair Display',serif;font-weight:700;font-size:84px;letter-spacing:.06em;
      background:linear-gradient(180deg,{GOLD2} 10%,{GOLD} 55%,#a8781f 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
    #f-name{{font-family:'Playfair Display',serif;font-weight:700;font-size:84px;line-height:1.04;color:#fff;margin-top:10px;}}
    #f-year{{font-weight:700;font-size:40px;letter-spacing:.5em;padding-left:.5em;color:{GOLD2};margin-top:30px;}}
    #f-ure{{margin-top:20px;font-weight:600;font-size:28px;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.7);}}
{COMMON_CSS}
  </style>
  <div id="root" data-composition-id="finale" data-width="1920" data-height="1080" data-layout-allow-overflow>
    <div id="f-bg"></div>
    {bokeh(11,14,"f")}
    <div class="f-stage" id="f-msg">
      <div id="f-parabens">{"".join(f'<span id="f-p{i}">{c}</span>' for i,c in enumerate("Parabéns!"))}</div>
      <div id="f-line">{words("a todas as escolas que inspiram","w","f-line")}</div>
      <div id="f-rule"></div>
      <div id="f-thanks" data-var-text="agradecimento">Gestores, professores, equipes e estudantes: obrigado por fazerem a diferença todos os dias.</div>
    </div>
    <div class="f-stage" id="f-mark">
      <div id="f-crest">{laurel("l","f-laurel-l")}<div id="f-premio">PRÊMIO</div>{laurel("r","f-laurel-r")}</div>
      <div id="f-name">ESCOLAS QUE INSPIRAM</div>
      <div id="f-year">2026</div>
      <div id="f-ure">Unidade Regional de Ensino de Araçatuba</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#f-bg",{{opacity:0}},{{opacity:1,duration:0.6,ease:"power2.inOut"}},0);
    tl.fromTo(".bk",{{opacity:0,y:40}},{{opacity:1,y:-70,duration:{FD},ease:"none"}},0);
    tl.fromTo("#f-parabens span",{{opacity:0,filter:"blur(8px)",y:14}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.4,stagger:0.07,ease:"power4.out"}},0.55);
    tl.fromTo("#f-line .w",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,stagger:0.08,ease:"power4.out"}},1.35);
    tl.fromTo("#f-rule",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},1.9);
    tl.fromTo("#f-thanks",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},2.2);
    tl.fromTo("#f-msg",{{opacity:1,filter:"blur(0px)",scale:1}},{{opacity:0,filter:"blur(10px)",scale:0.97,duration:0.3,ease:"power2.in"}},5.6);
    tl.fromTo("#f-mark",{{opacity:0}},{{opacity:1,duration:0.01}},5.85);
    tl.fromTo("#f-laurel-l",{{opacity:0,x:40,rotate:-12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},5.85);
    tl.fromTo("#f-laurel-r",{{opacity:0,x:-40,rotate:12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},5.85);
    tl.fromTo("#f-premio",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power4.out"}},5.95);
    tl.fromTo("#f-name",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power4.out"}},6.2);
    tl.fromTo("#f-year",{{opacity:0,filter:"blur(8px)",scale:1.12}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.6,ease:"expo.out"}},6.45);
    tl.fromTo("#f-ure",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},6.8);
    window.__timelines["finale"] = tl;
  </script>
</template>
"""
open(P+"/compositions/finale.html","w").write(finale)

# ---------------- ROOT ----------------
w_intro=round(M0-0.30,3)  # whoosh into iris
w_whips=[round(beat(50)-0.32,3), round(beat(70)-0.32,3)]
w_fin=round(FINALE_ABS-0.25,3)
app=round(beat(56)+0.2,3)
root=f"""<!doctype html>
<html lang="pt-BR" data-composition-variables='[{{"id":"agradecimento","type":"string","label":"Agradecimento final","default":"Gestores, professores, equipes e estudantes: obrigado por fazerem a diferença todos os dias."}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:1920px; height:1080px; overflow:hidden; background:{DEEP}; }}
      #root {{ width:100%; height:100%; position:relative; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="intro" data-composition-id="intro" data-composition-src="compositions/intro.html" data-start="0" data-duration="{INTRO_DUR}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:1"></div>
      <div id="montage" data-composition-id="montage" data-composition-src="compositions/montage.html" data-start="{M0}" data-duration="{MONTAGE_DUR}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:2"></div>
      <div id="finale" data-composition-id="finale" data-composition-src="compositions/finale.html" data-start="{FINALE_ABS}" data-duration="{FD}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:3"></div>
      <audio id="musica" src="assets/audio/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
      <audio id="sfx-whoosh-abertura" src="assets/audio/whoosh1.mp3" data-start="{w_intro}" data-duration="1.5" data-track-index="6" data-volume="0.7"></audio>
      <audio id="sfx-whoosh-1" src="assets/audio/whoosh2.mp3" data-start="{w_whips[0]}" data-duration="1.2" data-track-index="6" data-volume="0.6"></audio>
      <audio id="sfx-aplausos" src="assets/audio/applause.mp3" data-start="{app}" data-duration="6" data-track-index="7" data-volume="0.55" data-fade-in="0.6" data-fade-out="1.5"></audio>
      <audio id="sfx-whoosh-2" src="assets/audio/whoosh1.mp3" data-start="{w_whips[1]}" data-duration="1.5" data-track-index="6" data-volume="0.6"></audio>
      <audio id="sfx-whoosh-final" src="assets/audio/whoosh2.mp3" data-start="{w_fin}" data-duration="1.2" data-track-index="6" data-volume="0.6"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(P+"/index.html","w").write(root)
print("montage start",M0,"dur",MONTAGE_DUR,"finale",FINALE_ABS,FD)
