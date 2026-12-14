"""Gera o vídeo de ~3 min do Prêmio Escolas que Inspiram 2026.

python3 build.py  ->  reescreve index.html, compositions/*.html e assets/audio/music.mp3
A versão anterior (60 s, 13 fotos) está em build-60s.py.
"""
import random, os, math, subprocess
P = os.path.dirname(os.path.abspath(__file__))
os.makedirs(P + "/compositions", exist_ok=True)
BEAT0, SPB = 0.925, 60 / 110.0
def beat(n): return round(BEAT0 + SPB * n, 3)
def r3(x): return round(x, 3)

NAVY = "#081338"; DEEP = "#040a22"; GOLD = "#e0b04f"; GOLD2 = "#f6d98b"

def bokeh(seed, n, prefix):
    r = random.Random(seed); out = []
    for i in range(n):
        s = r.randint(6, 46); x = r.randint(20, 1880); y = r.randint(40, 1060); o = round(r.uniform(.12, .45), 2)
        out.append(f'<div class="bk" id="{prefix}-bk{i}" style="width:{s}px;height:{s}px;left:{x}px;top:{y}px;opacity:{o}"></div>')
    return "\n    ".join(out)

def laurel(side, idp):
    cx, cy, R = 128, 112, 92
    parts = []
    for i in range(8):
        a = math.radians(100 + i * 20)
        x = cx + R * math.cos(a); y = cy + R * math.sin(a)
        tang = math.degrees(a) + 90
        sz = 1 - i * 0.06
        for off, d in ((-38, 1), (38, -1)):
            ox = x + math.cos(a) * d * 12; oy = y + math.sin(a) * d * 12
            parts.append(f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{6.5*sz:.1f}" ry="{17*sz:.1f}" transform="rotate({tang+off+90:.1f} {ox:.1f} {oy:.1f})"/>')
    a0, a1 = math.radians(95), math.radians(250)
    stem = f'M{cx+R*math.cos(a0):.1f} {cy+R*math.sin(a0):.1f} A {R} {R} 0 0 1 {cx+R*math.cos(a1):.1f} {cy+R*math.sin(a1):.1f}'
    tr = 'transform="translate(200,0) scale(-1,1)"' if side == "r" else ""
    return f'''<svg id="{idp}" class="laurel" viewBox="0 0 200 220" width="150" height="165"><defs><linearGradient id="{idp}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD2}"/><stop offset="1" stop-color="#b8862c"/></linearGradient></defs><g {tr} fill="url(#{idp}-g)"><path d="{stem}" stroke="url(#{idp}-g)" stroke-width="3.5" fill="none"/>{"".join(parts)}</g></svg>'''

def words(text, cls, idp):
    return " ".join(f'<span class="{cls}" id="{idp}-w{i}">{w}</span>' for i, w in enumerate(text.split()))

def ph(pid):  # nome do arquivo da foto
    return f"p{int(pid):03d}" if str(pid).isdigit() else pid

COMMON_CSS = f"""
    .bk{{position:absolute;border-radius:50%;background:radial-gradient(circle,{GOLD2} 0%,rgba(224,176,79,.35) 45%,rgba(224,176,79,0) 70%);}}
    .w{{display:inline-block;}}
"""

# ---------------------------------------------------------------- ROTEIRO
# Tipos: ("s", foto) 4 batidas · ("d", a, b) 6 batidas · ("t", grande, b, c) 7 batidas
# Legenda opcional: ("s", foto, "texto")
CHAPTERS = [
    dict(id="c1", kicker="01 · Recepção", title="Encontros que inspiram", items=[
        ("s", 3), ("s", 12), ("d", 14, 18), ("s", 15), ("t", 11, 16, 22), ("d", 43, 44), ("s", 48),
        ("t", 56, 27, 36), ("d", 54, 58), ("d", 20, 39), ("s", 63, "Abraços, sorrisos e reencontros"),
    ]),
    dict(id="c2", kicker="02 · Abertura", title="Um auditório em festa", items=[
        ("s", 72), ("s", 75), ("s", "apresentadora"), ("d", 81, "discurso"), ("d", "plateia", "olhar"),
        ("s", "alunos-1", "A alegria que move a escola"), ("s", "alunos-2"),
    ]),
    dict(id="c3", kicker="03 · Premiações", title="Cada conquista, uma história", items=[
        ("s", "trofeus"), ("s", 90), ("d", 93, 99), ("s", 96), ("t", 108, 102, 105), ("s", 111),
        ("s", 117, "Reconhecimento que nasce do trabalho em equipe"), ("d", 120, 126), ("s", 129), ("s", 132),
        ("t", 189, 180, 183), ("d", 156, 162), ("s", 159), ("t", 177, 171, 192), ("s", "comemoracao"),
        ("d", "risada", "sorriso"), ("d", "chamada", "certificados"),
    ]),
    dict(id="c4", kicker="04 · Escola Ouro 2025", title="Resultados que inspiram", ouro=True, items=[
        ("s", 201), ("s", 204), ("d", 216, 228), ("s", 225), ("t", 213, 210, 219), ("s", 207),
        ("s", 222, "Metas superadas, juntos"),
    ]),
    dict(id="c5", kicker="05 · Destaques", title="Excelência em cada detalhe", items=[
        ("s", 240), ("s", 246), ("d", 252, 258), ("s", 264), ("s", 270), ("s", 276), ("d", 282, 288),
        ("s", 294, "Excelência reconhecida em cada escola"),
    ]),
    dict(id="c6", kicker="06 · Encerramento", title="Juntos, fazemos a diferença", items=[
        ("t", 300, 306, 312), ("s", 324), ("d", 318, 339), ("s", 330),
        ("s", 336, "Obrigado a todos que fizeram parte desta história"),
    ]),
]
BEATS = {"s": 4, "d": 6, "t": 7}
CARD_BEATS, OURO_BEATS = 6, 9
CH_LEAD = 0.35     # o cartão do capítulo seguinte entra por cima do último plano
KB = [(1.12, 1.0, 0, -20, 0, 0), (1.0, 1.08, 0, -30, 0, 10), (1.08, 1.0, -30, 0, 0, 0),
      (1.0, 1.07, 20, -20, 0, -10), (1.04, 1.12, 0, -40, 0, 10), (1.1, 1.02, -20, 10, 0, 0)]

CH_CSS = f"""
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;background:{DEEP};}}
    .shot,.card{{position:absolute;inset:0;overflow:hidden;}}
    .fx,.kb{{position:absolute;inset:0;}}
    .ph{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}}
    .grid{{background:radial-gradient(ellipse at 50% 45%,#13245e 0%,{NAVY} 55%,{DEEP} 100%);}}
    .pan{{position:absolute;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.5),inset 0 0 0 2px rgba(246,217,139,.55);}}
    .pan img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}}
    .card-bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#1b2f7a 0%,{NAVY} 45%,{DEEP} 100%);}}
    .card-stage{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;}}
    .card-k{{font-weight:700;font-size:34px;letter-spacing:.3em;text-transform:uppercase;color:{GOLD2};padding-left:.3em;}}
    .card-rule{{width:360px;height:3px;margin:30px 0 30px;background:linear-gradient(90deg,rgba(224,176,79,0),{GOLD},rgba(224,176,79,0));}}
    .card-t{{font-family:'Playfair Display',serif;font-weight:700;font-size:104px;line-height:1.05;color:#fff;text-shadow:0 6px 30px rgba(0,0,0,.45);max-width:1500px;}}
    .scrim{{position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(0deg,rgba(4,10,34,.88) 0%,rgba(4,10,34,.55) 45%,rgba(4,10,34,0) 100%);}}
    .cap{{position:absolute;inset:0;}}
    .cap-box{{position:absolute;left:160px;bottom:140px;max-width:1400px;}}
    .cap-rule{{width:140px;height:4px;background:{GOLD};margin-bottom:22px;transform-origin:0 50%;}}
    .cap-h{{font-family:'Playfair Display',serif;font-weight:700;font-size:72px;line-height:1.08;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.5);}}
    .ouro-tint{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,19,56,.55) 0%,rgba(8,19,56,.82) 55%,rgba(4,10,34,.92) 100%);}}
    .ouro-frame{{position:absolute;left:250px;top:75px;width:620px;height:928px;padding:14px;background:linear-gradient(160deg,{GOLD2},{GOLD} 40%,#9c6f1c);box-shadow:0 30px 80px rgba(0,0,0,.55);overflow:hidden;}}
    .ouro-frame img{{width:100%;height:100%;object-fit:cover;display:block;}}
    .ouro-text{{position:absolute;left:1000px;top:0;bottom:0;width:780px;display:flex;flex-direction:column;justify-content:center;}}
    .ouro-k{{font-weight:700;font-size:32px;letter-spacing:.24em;text-transform:uppercase;color:{GOLD2};margin-bottom:18px;}}
    .ouro-h{{font-family:'Playfair Display',serif;font-weight:700;font-size:92px;line-height:1.04;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.5);}}
    .ouro-rule{{width:180px;height:4px;background:{GOLD};margin:34px 0 28px;transform-origin:0 50%;}}
    .ouro-sub{{font-weight:600;font-size:34px;line-height:1.35;color:rgba(255,255,255,.88);max-width:700px;}}
{COMMON_CSS}
"""

# layout dos painéis (px): margem 28, vão 16
M, G = 28, 16
H = 1080 - 2 * M
DUO = [(M, M, (1920 - 2 * M - G) // 2, H), (M + (1920 - 2 * M - G) // 2 + G, M, (1920 - 2 * M - G) // 2, H)]
BIGW = 1160
SMW = 1920 - 2 * M - G - BIGW; SMH = (H - G) // 2
TRIO = [(M, M, BIGW, H), (M + BIGW + G, M, SMW, SMH), (M + BIGW + G, M + SMH + G, SMW, SMH)]

def build_chapter(ch, start_beat, is_last):
    cid = ch["id"]; el = []; tw = []; caps = []
    cb = start_beat
    card_beats = OURO_BEATS if ch.get("ouro") else CARD_BEATS
    t0 = beat(cb) - CH_LEAD           # início da composição (absoluto)
    rel = lambda b: r3(beat(b) - t0)  # batida -> tempo relativo
    # sequência de inícios
    starts = [cb + card_beats]
    for it in ch["items"]:
        starts.append(starts[-1] + BEATS[it[0]] + (2 if (it[0] == "s" and len(it) > 2) else 0))
    end_beat = starts[-1]
    comp_end = r3(beat(end_beat) - t0 + (CH_LEAD if not is_last else 0.7))
    # ---- cartão
    card_out = rel(cb + card_beats)
    if ch.get("ouro"):
        el.append(f'''<div class="clip card" id="{cid}-card" data-start="0" data-duration="{r3(card_out+0.3)}" data-track-index="1" style="z-index:5">
      <div class="fx" id="{cid}-card-fx"><img class="ph" id="{cid}-ouro-bg" src="assets/photos/escola-ouro-fundo.jpg"><div class="ouro-tint"></div>
      <div class="ouro-frame" id="{cid}-ouro-frame"><img id="{cid}-ouro-img" src="assets/photos/escola-ouro.jpg"></div>
      <div class="ouro-text" id="{cid}-ouro-text"><div class="ouro-k" id="{cid}-k">{ch["kicker"]}</div><div class="ouro-h" id="{cid}-t">{words(ch["title"],"w",cid+"-t")}</div><div class="ouro-rule" id="{cid}-rule"></div><div class="ouro-sub" id="{cid}-sub">Metas superadas com o compromisso de toda a comunidade escolar</div></div></div>
    </div>''')
        tw += [f'tl.fromTo("#{cid}-card-fx",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:{CH_LEAD+0.1},ease:"power2.out"}},0);',
               f'tl.fromTo("#{cid}-ouro-bg",{{scale:1.1}},{{scale:1.0,duration:{r3(card_out+0.3)},ease:"none"}},0);',
               f'tl.fromTo("#{cid}-ouro-frame",{{scale:0.94,y:20,rotate:-1.5}},{{scale:1,y:0,rotate:0,duration:0.9,ease:"expo.out"}},{CH_LEAD});',
               f'tl.fromTo("#{cid}-ouro-img",{{scale:1.0}},{{scale:1.06,duration:{r3(card_out+0.3)},ease:"none"}},0);',
               f'tl.fromTo("#{cid}-k",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},{r3(CH_LEAD+0.45)});',
               f'tl.fromTo("#{cid}-t .w",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,stagger:0.08,ease:"power4.out"}},{r3(CH_LEAD+0.7)});',
               f'tl.fromTo("#{cid}-rule",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{r3(CH_LEAD+1.0)});',
               f'tl.fromTo("#{cid}-sub",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.25,ease:"power4.out"}},{r3(CH_LEAD+1.2)});',
               f'tl.fromTo("#{cid}-ouro-text",{{opacity:1,filter:"blur(0px)"}},{{opacity:0,filter:"blur(8px)",duration:0.2,ease:"power2.in"}},{r3(card_out-0.45)});']
    else:
        el.append(f'''<div class="clip card" id="{cid}-card" data-start="0" data-duration="{r3(card_out+0.3)}" data-track-index="1" style="z-index:5">
      <div class="fx" id="{cid}-card-fx"><div class="card-bg" id="{cid}-card-bg"></div>
      {bokeh(sum(map(ord, cid)), 12, cid)}
      <div class="card-stage" id="{cid}-stage"><div class="card-k" id="{cid}-k">{ch["kicker"]}</div><div class="card-rule" id="{cid}-rule"></div><div class="card-t" id="{cid}-t">{words(ch["title"],"w",cid+"-t")}</div></div></div>
    </div>''')
        tw += [f'tl.fromTo("#{cid}-card-fx",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:{CH_LEAD+0.1},ease:"power2.out"}},0);',
               f'tl.fromTo("#{cid}-card-bg",{{scale:1.08}},{{scale:1,duration:{r3(card_out+0.3)},ease:"none"}},0);',
               f'tl.fromTo("#{cid}-card .bk",{{y:30}},{{y:-50,duration:{r3(card_out+0.3)},ease:"none"}},0);',
               f'tl.fromTo("#{cid}-k",{{opacity:0,filter:"blur(6px)",y:10}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.35,ease:"power4.out"}},{r3(CH_LEAD+0.1)});',
               f'tl.fromTo("#{cid}-rule",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{r3(CH_LEAD+0.3)});',
               f'tl.fromTo("#{cid}-t .w",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,stagger:0.1,ease:"power4.out"}},{r3(CH_LEAD+0.5)});',
               f'tl.fromTo("#{cid}-stage",{{scale:1,opacity:1,filter:"blur(0px)"}},{{scale:1.3,opacity:0,filter:"blur(14px)",duration:0.5,ease:"power3.in"}},{r3(card_out-0.2)});']
    # ---- itens
    photos = []
    for i, it in enumerate(ch["items"]):
        kind = it[0]
        t_in = rel(starts[i]); t_out = rel(starts[i + 1]) if i + 1 < len(ch["items"]) else comp_end
        lead = 0.3 if i == 0 else (0.35 if (kind == "s" and i % 3 == 1) else 0.0)
        st = r3(max(0, t_in - lead)); dur = r3(t_out - st)
        sid = f"{cid}-i{i}"
        z = 10 + i
        if kind == "s":
            pid = it[1]; cap = it[2] if len(it) > 2 else None; photos.append(pid)
            el.append(f'<div class="clip shot" id="{sid}" data-start="{st}" data-duration="{dur}" data-track-index="{2+(i%2)}" style="z-index:{z}"><div class="fx" id="{sid}-fx"><div class="kb" id="{sid}-kb"><img class="ph" id="{sid}-img" src="assets/photos/{ph(pid)}.jpg"></div></div></div>')
            s0, s1, x0, x1, y0, y1 = KB[(starts[i] + i) % len(KB)]
            tw.append(f'tl.fromTo("#{sid}-kb",{{scale:{s0},x:{x0},y:{y0}}},{{scale:{s1},x:{x1},y:{y1},duration:{dur},ease:"none"}},{st});')
            if lead > 0:
                tw.append(f'tl.fromTo("#{sid}-fx",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:{lead},ease:"power2.out"}},{st});')
            if cap:
                cs = r3(t_in + 0.3); cd = r3(t_out - t_in - 0.35 + (CH_LEAD if i + 1 == len(ch["items"]) else 0))
                capid = f"{sid}-cap"
                caps.append(f'''<div class="clip cap" id="{capid}" data-start="{cs}" data-duration="{cd}" data-track-index="4" style="z-index:60">
      <div class="scrim" id="{capid}-scrim"></div><div class="cap-box" id="{capid}-box"><div class="cap-rule" id="{capid}-rule"></div><div class="cap-h" id="{capid}-h">{words(cap,"w",capid+"-h")}</div></div>
    </div>''')
                tw += [f'tl.fromTo("#{capid}-scrim",{{opacity:0}},{{opacity:1,duration:0.5,ease:"power2.out"}},{cs});',
                       f'tl.fromTo("#{capid}-rule",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{cs});',
                       f'tl.fromTo("#{capid}-h .w",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,stagger:0.07,ease:"power4.out"}},{r3(cs+0.2)});',
                       f'tl.fromTo("#{capid}-box",{{opacity:1,filter:"blur(0px)"}},{{opacity:0,filter:"blur(8px)",duration:0.2,ease:"power2.in"}},{r3(cs+cd-0.3)});',
                       f'tl.fromTo("#{capid}-scrim",{{opacity:1}},{{opacity:0,duration:0.25,ease:"power2.in",immediateRender:false}},{r3(cs+cd-0.3)});']
        else:
            pids = it[1:]; photos += list(pids)
            lay = DUO if kind == "d" else TRIO
            pans = []
            for j, (pid, (x, y, w, h)) in enumerate(zip(pids, lay)):
                pans.append(f'<div class="pan" id="{sid}-p{j}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img id="{sid}-p{j}-img" src="assets/photos/{ph(pid)}.jpg"></div>')
            el.append(f'<div class="clip shot grid" id="{sid}" data-start="{st}" data-duration="{dur}" data-track-index="{2+(i%2)}" style="z-index:{z}">' + "".join(pans) + '</div>')
            dirs = [(-80, 0), (80, 0), (0, 80)] if kind == "d" else [(-80, 0), (0, -80), (0, 80)]
            for j in range(len(pids)):
                dx, dy = dirs[j]
                tw.append(f'tl.fromTo("#{sid}-p{j}",{{x:{dx},y:{dy},opacity:0}},{{x:0,y:0,opacity:1,duration:0.6,ease:"expo.out"}},{r3(t_in + 0.09*j)});')
                z0, z1 = (1.0, 1.08) if (i + j) % 2 == 0 else (1.08, 1.0)
                tw.append(f'tl.fromTo("#{sid}-p{j}-img",{{scale:{z0}}},{{scale:{z1},duration:{dur},ease:"none"}},{st});')
    html = f"""<template>
  <style>{CH_CSS}  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-layout-allow-overflow data-layout-allow-overlap>
    {chr(10).join("    " + e for e in el)}
    {chr(10).join("    " + c for c in caps)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + t for t in tw)}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(P + f"/compositions/{cid}.html", "w").write(html)
    return dict(id=cid, start=r3(t0), dur=comp_end, end_beat=end_beat, photos=photos, card_abs=r3(t0))

# ---------------------------------------------------------------- INTRO
INTRO_DUR = 6.4
intro = f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;}}
    #intro-bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#1b2f7a 0%,{NAVY} 45%,{DEEP} 100%);}}
    #intro-stage{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}}
    #intro-crest{{display:flex;align-items:center;gap:28px;}}
    #intro-premio{{font-family:'Playfair Display',serif;font-weight:700;font-size:118px;letter-spacing:.06em;}}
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
    tl.fromTo("#intro-stage",{{scale:1,opacity:1,filter:"blur(0px)"}},{{scale:1.35,opacity:0,filter:"blur(14px)",duration:0.55,ease:"power3.in"}},{beat(9)-0.25});
    window.__timelines["intro"] = tl;
  </script>
</template>
"""
open(P + "/compositions/intro.html", "w").write(intro)

# ---------------------------------------------------------------- CAPÍTULOS
chs = []; b = 9
for k, ch in enumerate(CHAPTERS):
    info = build_chapter(ch, b, k == len(CHAPTERS) - 1)
    chs.append(info); b = info["end_beat"]
FINALE_ABS = beat(b)
all_photos = [p for c in chs for p in c["photos"]] + ["escola-ouro"]
assert len(all_photos) == len(set(map(str, all_photos))), "foto repetida"

# ---------------------------------------------------------------- FINAL
FD = 10.0
TOTAL = r3(FINALE_ABS + FD)
finale = f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;}}
    #f-bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#1b2f7a 0%,{NAVY} 45%,{DEEP} 100%);}}
    .f-stage{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;}}
    #f-parabens{{font-family:'Playfair Display',serif;font-weight:700;font-size:170px;line-height:1;}}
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
    tl.fromTo("#f-msg",{{opacity:1,filter:"blur(0px)",scale:1}},{{opacity:0,filter:"blur(10px)",scale:0.97,duration:0.3,ease:"power2.in"}},5.8);
    tl.fromTo("#f-mark",{{opacity:0}},{{opacity:1,duration:0.01}},6.05);
    tl.fromTo("#f-laurel-l",{{opacity:0,x:40,rotate:-12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},6.05);
    tl.fromTo("#f-laurel-r",{{opacity:0,x:-40,rotate:12}},{{opacity:1,x:0,rotate:0,duration:0.9,ease:"expo.out"}},6.05);
    tl.fromTo("#f-premio",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power4.out"}},6.15);
    tl.fromTo("#f-name",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power4.out"}},6.4);
    tl.fromTo("#f-year",{{opacity:0,filter:"blur(8px)",scale:1.12}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.6,ease:"expo.out"}},6.65);
    tl.fromTo("#f-ure",{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out"}},7.0);
    window.__timelines["finale"] = tl;
  </script>
</template>
"""
open(P + "/compositions/finale.html", "w").write(finale)

# ---------------------------------------------------------------- TRILHA
A = P + "/assets/audio/"
seq = ["bed2", "bed2", "bed1", "bed1", "bed2", "bed2", "bed1"]
inputs = " ".join(f"-i {A}{s}.mp3" for s in seq)
n = len(seq); xf = 0.6
chain = ""; last = "[0:a]"
for i in range(1, n):
    if seq[i] == seq[i - 1]:
        chain += f"{last}[{i}:a]concat=n=2:v=0:a=1[m{i}];"
    else:
        chain += f"{last}[{i}:a]acrossfade=d={xf}:c1=tri:c2=tri[m{i}];"
    last = f"[m{i}]"
chain += f"{last}atrim=0:{TOTAL},afade=t=in:d=0.3,afade=t=out:st={TOTAL-3.2}:d=3.2,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
subprocess.run(f'ffmpeg -v error -y {inputs} -filter_complex "{chain}" -map "[out]" -ar 44100 -b:a 192k {A}music.mp3', shell=True, check=True)

# ---------------------------------------------------------------- RAIZ
comp_tags = []
for k, c in enumerate(chs):
    comp_tags.append(f'<div id="{c["id"]}" data-composition-id="{c["id"]}" data-composition-src="compositions/{c["id"]}.html" data-start="{c["start"]}" data-duration="{c["dur"]}" data-track-index="{1+(k%2)}" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{2+k}"></div>')
sfx = []
for k, c in enumerate(chs):
    sfx.append(f'<audio id="sfx-whoosh-{c["id"]}" src="assets/audio/{"whoosh1" if k%2==0 else "whoosh2"}.mp3" data-start="{r3(c["start"]-0.15)}" data-duration="1.2" data-track-index="6" data-volume="0.55"></audio>')
# aplausos: início das premiações, foto de todos com os quadros (Escola Ouro) e final
c3 = chs[2]; c4 = chs[3]
claps = [r3(c3["start"] + 1.2), 0, r3(FINALE_ABS + 0.4)]
# posição da foto 222 (último item do cap. 4) = 4 batidas antes do fim do capítulo
claps[1] = r3(beat(c4["end_beat"] - 6) + 0.1)
for i, t in enumerate(claps):
    sfx.append(f'<audio id="sfx-aplausos-{i+1}" src="assets/audio/applause.mp3" data-start="{t}" data-duration="6" data-track-index="{7+i%2}" data-volume="0.5" data-fade-in="0.6" data-fade-out="1.5"></audio>')
sfx.append(f'<audio id="sfx-whoosh-final" src="assets/audio/whoosh2.mp3" data-start="{r3(FINALE_ABS-0.25)}" data-duration="1.2" data-track-index="6" data-volume="0.55"></audio>')
sfx.append(f'<audio id="sfx-whoosh-abertura" src="assets/audio/whoosh1.mp3" data-start="{r3(beat(9)-0.45)}" data-duration="1.2" data-track-index="9" data-volume="0.55"></audio>')

root = f"""<!doctype html>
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
      {chr(10).join("      " + t for t in comp_tags)}
      <div id="finale" data-composition-id="finale" data-composition-src="compositions/finale.html" data-start="{FINALE_ABS}" data-duration="{FD}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:20"></div>
      <audio id="musica" src="assets/audio/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="1"></audio>
      {chr(10).join("      " + s for s in sfx)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(P + "/index.html", "w").write(root)
for c in chs: print(c["id"], "início", c["start"], "duração", c["dur"], "fotos", len(c["photos"]))
print("fotos no total:", len(all_photos), "| final em", FINALE_ABS, "| duração total", TOTAL)
