from PIL import Image, ImageOps
import html

RED="#e11d2e"; BRIGHT="#ff2a3c"; PINK="#ff7a85"; BG="#0d0507"; CARD="#120709"; TEXT="#f5f0f0"; MUTED="#a89a9d"
def esc(s): return html.escape(s)

# --- hero: pixel portrait + AYUSH in squares ---
img=Image.open("/home/hatch/workspace/profile-images/user-profile-reference.jpg").convert("L")
img=ImageOps.autocontrast(img)
N=44
small=img.resize((N,N))
px=small.load()
cell=7; gap=2; step=cell+gap
portrait_w=N*step
parts=[]
for y in range(N):
    for x in range(N):
        v=px[x,y]/255
        if v<0.12: continue
        # red shades by brightness
        if v<0.35: c="#5c0a12"
        elif v<0.55: c="#a30f1f"
        elif v<0.75: c=RED
        elif v<0.9: c=BRIGHT
        else: c=PINK
        delay=(x+y)*18
        parts.append(f'<rect x="{20+x*step}" y="{20+y*step}" width="{cell}" height="{cell}" rx="1.5" fill="{c}"><animate attributeName="opacity" values="0;1" dur="0.5s" begin="{delay}ms" fill="freeze"/></rect>')

FONT={
'A':["01110","10001","10001","11111","10001","10001","10001"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'S':["01111","10000","10000","01110","00001","00001","01110"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
}
name="AYUSH"; nc=11; ng=3; nstep=nc+ng; x0=20+portrait_w+36; y0=64
for i,ch in enumerate(name):
    for r,row in enumerate(FONT[ch]):
        for c,b in enumerate(row):
            if b=='1':
                delay=(i*6+c+r)*45
                parts.append(f'<rect x="{x0+i*6*nstep+c*nstep}" y="{y0+r*nstep}" width="{nc}" height="{nc}" rx="2.5" fill="{BRIGHT}"><animate attributeName="opacity" values="0;1" dur="0.4s" begin="{delay}ms" fill="freeze"/></rect>')
W=880; H=460
hero=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
{''.join(parts)}
<text x="{x0}" y="{y0+7*nstep+44}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="15" fill="{TEXT}">CSE student who builds tools he actually uses</text>
<text x="{x0}" y="{y0+7*nstep+76}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" fill="{MUTED}"><tspan fill="{BRIGHT}">■</tspan> SRM University AP, India</text>
<text x="{x0}" y="{y0+7*nstep+108}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" fill="{MUTED}">Rust · TypeScript · Python · Kotlin</text>
</svg>'''
open("/home/hatch/workspace/github-profile-squares/assets/hero.svg","w").write(hero)

# --- about: git log --graph ---
rows=[
("a1b2c3d","(HEAD → main)","building RLTC, a Rust personal cloud on my hardware","now",True),
("7f3e9a1","","Swap Society live: campus marketplace students actually use","2026",False),
("c41d8b2","","VaniRakshak: anti-scam AI for Indian phone calls, SIH 2026","2026",False),
("9e07f55","","security projects: blockchain certificate verification","2026",False),
("3d6a210","","learning Rust properly: Tauri, MTProto, WinFsp drives","2026",False),
("0000001","","init: CSE student, SRM University AP","2025",False),
]
H2=64+len(rows)*40+24
p=[f'<rect width="880" height="{H2}" rx="14" fill="{CARD}"/>',
f'<text x="28" y="42" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="19" fill="{TEXT}"><tspan fill="{BRIGHT}">■</tspan> <tspan font-weight="bold">about</tspan> <tspan fill="{MUTED}" font-size="15">git log --graph</tspan></text>',
f'<line x1="44" y1="86" x2="44" y2="{64+(len(rows)-1)*40+8}" stroke="{RED}" stroke-width="3"/>']
for i,(h,ref,msg,when,head) in enumerate(rows):
    y=64+i*40+8
    fill=BG if head else BRIGHT
    p.append(f'<rect x="36" y="{y-8}" width="16" height="16" rx="3" fill="{fill}" stroke="{BRIGHT}" stroke-width="2.5"/>')
    ref_t=f'<tspan fill="{BRIGHT}"> {esc(ref)}</tspan>' if ref else ''
    p.append(f'<text x="72" y="{y+6}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16.5" fill="{TEXT}"><tspan fill="{MUTED}">{h}</tspan>{ref_t} {esc(msg)}</text>')
    p.append(f'<text x="852" y="{y+6}" text-anchor="end" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="13" fill="{MUTED}">{when}</text>')
about=f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{H2}" viewBox="0 0 880 {H2}">' + ''.join(p) + '</svg>'
open("/home/hatch/workspace/github-profile-squares/assets/about.svg","w").write(about)

# --- stack ---
stack=["Rust","TypeScript","Python","Kotlin","Java","Next.js","React","Tauri","FastAPI","WebSockets","MTProto","PostgreSQL","Firebase","Docker","Linux","Git"]
exploring=["RAG","LLM agents","local LLMs","vector search"]
def chips(items,y,accent):
    out=[]; x=28
    for it in items:
        w=len(it)*10.5+30
        if x+w>852: x=28; y+=46
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="8" fill="{BG}" stroke="{accent}" stroke-width="1.5"/>')
        out.append(f'<rect x="{x+11}" y="{y+13}" width="10" height="10" rx="2" fill="{accent}"/>')
        out.append(f'<text x="{x+29}" y="{y+24}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="15.5" fill="{TEXT}">{esc(it)}</text>')
        x+=w+12
    return out,y+46
p=[f'<text x="28" y="42" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="19" fill="{TEXT}"><tspan fill="{BRIGHT}">■</tspan> <tspan font-weight="bold">stack</tspan> <tspan fill="{MUTED}" font-size="15">ls ~/stack | wc -l  {len(stack)}</tspan></text>']
c,y=chips(stack,62,RED); p+=c
p.append(f'<text x="28" y="{y+26}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" fill="{TEXT}"><tspan fill="{PINK}">■</tspan> <tspan font-weight="bold">currently exploring</tspan></text>')
c,y=chips(exploring,y+42,PINK); p+=c
H3=y+22
stack_svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{H3}" viewBox="0 0 880 {H3}"><rect width="880" height="{H3}" rx="14" fill="{CARD}"/>' + ''.join(p) + '</svg>'
open("/home/hatch/workspace/github-profile-squares/assets/stack.svg","w").write(stack_svg)
print("hero",len(hero),"about",len(about),"stack",len(stack_svg))
