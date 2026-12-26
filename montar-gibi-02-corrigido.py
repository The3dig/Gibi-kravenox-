#!/usr/bin/env python3
"""Gibi Kravenox nº1 EXPANDIDO: quadros + balões de conversa (PIL)."""
import os, glob, math
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('/home/hatch/workspace/kravenox-gibi-02-corrigido')
ARTES=[os.path.expanduser('~/workspace/kravenox-gibi-02/arte'),os.path.expanduser('~/workspace/kravenox-gibi-v2/arte')]; PAG = os.path.join(BASE, 'paginas')
os.makedirs(PAG, exist_ok=True)
W, H = 1240, 1754
F = {'titulo':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
 'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
 'sans_b':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}
def font(k,s): return ImageFont.truetype(F[k],s)
def arte(nome):
    for d in ARTES:
        hits=[h for h in sorted(glob.glob(os.path.join(d,f'*{nome}*'))) if not h.endswith('.json')]
        if hits: return hits[-1]
    raise FileNotFoundError(nome)
def cover(path,w,h,cx=0.5,cy=0.5):
    im=Image.open(path).convert('RGB'); s=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=int((im.width-w)*cx); y=int((im.height-h)*cy)
    return im.crop((x,y,x+w,y+h))
def wrap(d,t,f,maxw):
    out=[]
    for par in t.split('\n'):
        linha=''
        for p in par.split():
            teste=(linha+' '+p).strip()
            if d.textlength(teste,font=f)<=maxw: linha=teste
            else: out.append(linha); linha=p
        out.append(linha)
    return out

def _geom(texto,maxw,tipo='fala',fsize=36):
    d=ImageDraw.Draw(Image.new('RGB',(10,10))); f=font('sans_b',fsize)
    pad=96 if tipo=='grito' else 72
    linhas=wrap(d,texto,f,maxw-pad); lh=int(fsize*1.3)
    bw=min(maxw,max(int(d.textlength(l,font=f)) for l in linhas)+pad)
    bh=lh*len(linhas)+(64 if tipo=='grito' else 48)
    if tipo=='grito': bh=max(bh,150)
    return linhas,lh,bw,bh

def balao(im,texto,x,y,maxw=520,tail=None,tipo='fala',fsize=37,fase='tudo'):
    f=font('sans_b',fsize); d=ImageDraw.Draw(im,'RGBA')
    linhas,lh,bw,bh=_geom(texto,maxw,tipo,fsize)
    if fase in ('tudo','rabo') and tail:
        tx,ty=tail; bx=min(max(tx,x+56),x+bw-56)
        by=y+bh-4 if ty>y+bh else y+4
        if tipo=='pensamento':
            for i in range(1,4):
                px=bx+(tx-bx)*i/4; py=by+(ty-by)*i/4; r=16-3*i
                d.ellipse([px-r,py-r,px+r,py+r],fill=(250,247,238,255),outline=(20,20,24,255),width=3)
        else:
            cor=(255,236,180,255) if tipo=='grito' else (250,247,238,255)
            d.polygon([(bx-22,by),(bx+22,by),(tx,ty)],fill=cor)
            d.line([(bx-22,by),(tx,ty),(bx+22,by)],fill=(20,20,24,255),width=4)
    if fase in ('tudo','corpo'):
        if tipo=='grito':
            cx,cy=x+bw//2,y+bh//2; pts=[]
            for i in range(28):
                ang=math.pi*i/14; r=1.10 if i%2 else 0.97
                pts.append((cx+math.cos(ang)*bw/2*r,cy+math.sin(ang)*bh/2*r))
            d.polygon(pts,fill=(255,236,180,255),outline=(20,16,10,255),width=4)
        else:
            d.rounded_rectangle([x,y,x+bw,y+bh],42,fill=(250,247,238,255),outline=(20,20,24,255),width=4)
    if fase in ('tudo','texto'):
        ty=y+(bh-lh*len(linhas))//2
        for l in linhas:
            d.text((x+(bw-d.textlength(l,font=f))/2,ty),l,font=f,fill=(22,20,26)); ty+=lh
    return (x,y,bw,bh)
def narracao(im,texto,x,y,maxw=760,fsize=38,fase='tudo'):
    f=font('serif',fsize); d=ImageDraw.Draw(im,'RGBA')
    linhas=wrap(d,texto,f,maxw-64); lh=int(fsize*1.32); th=lh*len(linhas)
    bw=min(maxw,max(int(d.textlength(l,font=f)) for l in linhas)+64)
    if fase in ('tudo','corpo'):
        d.rounded_rectangle([x,y,x+bw,y+th+44],18,fill=(12,14,18,235),outline=(201,162,75,255),width=3)
    if fase in ('tudo','texto'):
        ty=y+22
        for l in linhas: d.text((x+32,ty),l,font=f,fill=(245,238,220)); ty+=lh
    return (x,y,bw,th+44)
def ono(im,texto,x,y,tam=96,cor=(255,214,90),ang=-6):
    c=Image.new('RGBA',(900,280),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.text((450,140),texto,font=font('sans_b',tam),fill=cor+(255,),
           stroke_width=9,stroke_fill=(15,10,8,255),anchor='mm')
    c=c.rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(c,(x-c.width//2,y-c.height//2),c)

# layouts: listas de (x,y,w,h) em frações da página
M=0.035; G=0.018
def L(*rows):
    """rows: alturas fracionárias; cada item int=nº colunas ou lista de larguras"""
    out=[]; y=M; total=sum(r[0] for r in rows)
    for altura,cols in rows:
        h=(1-2*M-G*(len(rows)-1))*altura/total
        if isinstance(cols,int): cols=[1/cols]*cols
        x=M
        for cw in cols:
            w=(1-2*M-G*(len(cols)-1))*cw
            out.append((x,y,w,h)); x+=w+G
        y+=h+G
    return out
LAYOUTS={
 'splash':L((1,1)),
 '2v':L((1,1),(1,1)),
 'grande+2':L((1.5,1),(1,2)),
 '2+grande':L((1,2),(1.5,1)),
 '3v':L((1,1),(1,1),(1,1)),
 '4q':L((1,2),(1,2)),
 '5q':L((1.2,1),(1,2),(1,2)),
 '6q':L((1,2),(1,2),(1,2)),
 'lado':L((1,[0.58,0.42]),(1,1)),
}

paginas=[]; quadros_total=0

def _medir(texto,maxw,fsize=36,tipo='fala'):
    if tipo=='narra':
        d=ImageDraw.Draw(Image.new('RGB',(10,10))); f=font('serif',fsize)
        linhas=wrap(d,texto,f,maxw-64)
        bw=min(maxw,max(int(d.textlength(l,font=f)) for l in linhas)+64)
        return bw,int(fsize*1.32)*len(linhas)+44
    _,_,bw,bh=_geom(texto,maxw,tipo,fsize)
    return bw,bh
def pagina(layout,quadros,numero):
    """V3: faixa de conversa reservada ACIMA da arte de cada quadro.
    Nenhum balão/narração/onomatopeia sobrepõe a arte: rosto sempre livre.
    Balões empilhados na ordem da conversa, alinhados pro lado de quem fala,
    rabinho descendo até perto de quem fala."""
    global quadros_total
    im=Image.new('RGB',(W,H),(10,10,14)); rects=LAYOUTS[layout]
    assert len(rects)==len(quadros),(numero,layout,len(rects),len(quadros))
    for (fx,fy,fw,fh),q in zip(rects,quadros):
        x,y,w,h=int(fx*W),int(fy*H),int(fw*W),int(fh*H)
        falas=q.get('fala',[]); narras=q.get('narra',[]); onos=q.get('ono',[])
        # altura da faixa
        itens=[]  # (tipo, dados, altura)
        for n in narras:
            bw,bh=_medir(n[0],int(w*.94),36,'narra'); itens.append(('narra',n,bh+14))
        for o in onos:
            itens.append(('ono',o,86))
        for b in falas:
            tb=b[6] if len(b)>6 else 'fala'; mw=int(w*.86) if tb=='grito' else int(w*.92)
            bw,bh=_medir(b[0],mw,32 if tb=='grito' else 36,tb); itens.append(('fala',b,bh+18))
        banda=sum(i[2] for i in itens)+ (16 if itens else 0)
        banda=min(banda,int(h*.62))
        arte_y=y+banda; arte_h=h-banda
        # fundo da faixa: degradê escuro quente
        if banda:
            faixa=Image.new('RGB',(w,banda),(24,20,18))
            im.paste(faixa,(x,y))
        cy=q.get('cy',.5)
        # enquadramento mais alto pra manter rostos no recorte mais baixo
        cy=min(cy,.30)
        im.paste(cover(arte(q['arte']),w,arte_h,q.get('cx',.5),cy),(x,arte_y))
        d=ImageDraw.Draw(im); d.rectangle([x,y,x+w-1,y+h-1],outline=(0,0,0),width=7)
        if banda:
            d.line([(x,arte_y),(x+w,arte_y)],fill=(201,162,75),width=3)
        quadros_total+=1
        # posições primeiro; desenho em 3 passadas: rabinhos, corpos, textos
        posicoes=[]; cy_cursor=y+10
        for tipo,dados,altura in itens:
            if tipo=='narra':
                bw,bh=_medir(dados[0],int(w*.94),36,'narra')
                posicoes.append(('narra',dados,x+(w-bw)//2,cy_cursor))
            elif tipo=='ono':
                posicoes.append(('ono',dados,x+w//2,cy_cursor+46))
            else:
                texto,bx,by,mw,tx,ty=dados[:6]
                tipo_b=dados[6] if len(dados)>6 else 'fala'
                fs=32 if tipo_b=='grito' else 36
                mw2=int(w*.86) if tipo_b=='grito' else int(w*.92)
                bw,bh=_medir(texto,mw2,fs,tipo_b)
                if tx<.38: bx_px=x+14
                elif tx>.62: bx_px=x+w-bw-14
                else: bx_px=x+(w-bw)//2
                bx_px=min(max(bx_px,x+8),x+w-bw-8)
                tail=(x+int(tx*w), arte_y+int(.055*arte_h))
                posicoes.append(('fala',(texto,mw2,tail,tipo_b,fs),bx_px,cy_cursor))
            cy_cursor+=altura
        for fase in ('rabo','corpo','texto'):
            for tipo,dados,px,py in posicoes:
                if tipo=='narra':
                    narracao(im,dados[0],px,py,int(w*.94),36,fase)
                elif tipo=='ono':
                    if fase=='corpo':
                        ono(im,dados[0],px,py,min(60,max(38,int(w/12))),
                            dados[4] if len(dados)>4 else (255,214,90))
                else:
                    texto,mw2,tail,tipo_b,fs=dados
                    balao(im,texto,px,py,mw2,tail,tipo_b,fs,fase)
    d=ImageDraw.Draw(im,'RGBA')
    d.ellipse([W-104,H-104,W-36,H-36],fill=(12,14,18,225),outline=(201,162,75,255),width=3)
    d.text((W-70,H-70),str(numero),font=font('sans_b',34),fill=(245,238,220),anchor='mm')
    paginas.append(im)


def FL(texto,tx=.5,tipo='fala'): return (texto,0,0,.9,tx,.6,tipo)
def N(texto): return (texto,0,0,.9)
def O(texto,cor=(255,214,90)): return (texto,.5,.3,80,cor)
CAP=.28; ECO=.75  # lados padrão: Capitão esquerda, Eco direita

# ---------- CAPA ----------
im=cover(arte('capa02'),W,H,0.5,0.35)
for (y0,hh,inv) in [(0,560,True),(H-460,460,False)]:
    grad=Image.new('L',(1,hh))
    for i in range(hh): grad.putpixel((0,i),int(235*((1-i/hh) if inv else i/hh)))
    im.paste(Image.new('RGB',(W,hh),(5,6,10)),(0,y0),grad.resize((W,hh)))
d=ImageDraw.Draw(im,'RGBA')
d.text((W//2,92),'REINO QUEBRADO',font=font('sans_b',44),fill=(201,162,75),anchor='mm')
d.text((W//2,212),'KRAVENOX',font=font('titulo',168),fill=(245,238,220),stroke_width=6,stroke_fill=(40,8,60),anchor='mm')
d.text((W//2,332),'GIBI  Nº 2',font=font('sans_b',58),fill=(200,150,255),anchor='mm')
d.text((W//2,414),'EDIÇÃO EXPANDIDA · BALÕES LIVRES',font=font('sans_b',42),fill=(245,238,220),anchor='mm')
d.text((W//2,H-268),'AS SENTINELAS',font=font('titulo',104),fill=(245,238,220),anchor='mm')
d.text((W//2,H-156),'DO VAZIO',font=font('titulo',104),fill=(200,150,255),anchor='mm')
d.text((W//2,H-52),'Uma história que não está nos livros',font=font('serif',38),fill=(220,214,196),anchor='mm')
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

# ---------- CRÉDITOS ----------
im=Image.new('RGB',(W,H),(16,14,24)); d=ImageDraw.Draw(im)
d.text((W//2,150),'KRAVENOX',font=font('titulo',110),fill=(245,238,220),anchor='mm')
d.text((W//2,240),'GIBI Nº 2 EXPANDIDO — AS SENTINELAS DO VAZIO',font=font('sans_b',38),fill=(200,150,255),anchor='mm')
im.paste(cover(arte('patrulha-nevoa'),W-160,500,0.5,0.22),(80,320)); d=ImageDraw.Draw(im)
d.rectangle([80,320,W-80,820],outline=(150,100,220),width=4)
texto=("NESTA EDIÇÃO\n\n"
 "Na nº 1, a Velha esperou séculos. Mas ela não era a única esperando: "
 "na estrada de névoa, duas Sentinelas do Vazio patrulhavam o mesmo tempo "
 "inteiro — procurando a luz que ela escondia.\n\n"
 "O Capitão, alto, impaciente e de poucas palavras. Eco, menor, de elmo "
 "torto e conversa sem fim. Vilões que conversam, colecionam colheres e "
 "talvez — só talvez — já tenham sido gente.\n\n"
 "Universo e personagens: Rone Ignacio da Silva\n"
 "Edição, roteiro e arte: Muse")
y=880
for par in texto.split('\n'):
    if not par: y+=20; continue
    f=font('sans_b',42) if par=='NESTA EDIÇÃO' else font('serif',39)
    cor=(200,150,255) if par=='NESTA EDIÇÃO' else (232,226,210)
    for l in wrap(d,par,f,W-200): d.text((100,y),l,font=f,fill=cor); y+=54
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

SENT='sentinelas-conversa'; P10='p10-sentinelas'; FINAL='p16-final'
VILA='p03-vila'; CASA='p04-casa'; EST='p07-estatua'; ANOS='p08-anos'
MUDA='p11-muda'; SINO='p12-sino'; SOMBRA='p14-sombra'; FRAG='fragmento-conversa'

# 3 — patrulha hoje (Eco esquerda, Capitão direita nesta arte)
pagina('grande+2',[
 {'arte':'patrulha-nevoa','cy':.3,'narra':[N('Estrada de névoa. A mesma patrulha, há séculos.')],
  'fala':[FL('...e foi aí que eu percebi: a gente nunca viu o mar, Capitão.',.25),
          FL('Eco.',.78)]},
 {'arte':'patrulha-nevoa','cx':.28,'fala':[FL('Dizem que o mar faz barulho de sino molhado.',.5)]},
 {'arte':'patrulha-nevoa','cx':.78,'fala':[FL('Sentinela não vai à praia.',.5),
   FL('Mas e se a luz dourada estiver na praia?',.5)]},
],3)
# 4 — acampamento, nomes
pagina('4q',[
 {'arte':'acampamento','fala':[FL('Capitão, qual era seu nome? Antes.',ECO)]},
 {'arte':'acampamento','cx':.3,'fala':[FL('Capitão.',CAP)]},
 {'arte':'acampamento','cx':.72,'cy':.6,'fala':[FL('Isso é cargo, não nome.',ECO),
   FL('É o que sobrou. Serve.',CAP)]},
 {'arte':'acampamento','cx':.5,'cy':.35,'fala':[FL('Eco também não é nome. É o que eu faço: repito, repito...',ECO)]},
],4)
# 5 — a ordem
pagina('grande+2',[
 {'arte':'voz-vazio','narra':[N('Muito antes. Quando o Vazio ainda falava com eles.')],
  'fala':[FL('ENCONTREM A LUZ!',.5,'grito')]},
 {'arte':'voz-vazio','cx':.3,'cy':.65,'fala':[FL('Sim, senhor. E se ela estiver escondida?',CAP)]},
 {'arte':'voz-vazio','cx':.75,'cy':.65,'fala':[FL('ESPEREM. ELA VAI ACENDER DE NOVO.',.5,'grito'),
   FL('Esperar é com a gente mesmo.',ECO)]},
],5)
# 6 — séculos de patrulha
pagina('4q',[
 {'arte':'patrulha-nevoa','cx':.3,'cy':.2,'narra':[N('Primavera. Verão.')],
  'fala':[FL('Hoje a névoa tá mais névoa, né?',ECO)]},
 {'arte':'acampamento','cx':.35,'cy':.2,'narra':[N('Outono. Inverno.')],
  'fala':[FL('Eco.',CAP)]},
 {'arte':'patrulha-nevoa','cx':.5,'narra':[N('Séculos.')],
  'fala':[FL('Você já disse meu nome umas dez mil vezes.',.25),
          FL('E você já fez dez mil perguntas.',.78)]},
 {'arte':'acampamento','cx':.6,'cy':.6,'fala':[FL('Então tá empatado!',ECO)]},
],6)
# 7 — coleção do Eco (Eco esquerda, Capitão direita)
pagina('grande+2',[
 {'arte':'colecao-eco','cy':.22,'cx':.45,'fala':[FL('Olha minha coleção, Capitão! Colher, botão, sininho...',.25),
   FL('Isso é lixo de gente morta, Eco.',.78)]},
 {'arte':'colecao-eco','cx':.3,'cy':.65,'fala':[FL('É tesouro! Gente usava isso todo dia!',.5)]},
 {'arte':'colecao-eco','cx':.75,'cy':.4,'fala':[FL('Sentinela não guarda tesouro.',.5),
   FL('Então guarda pra mim. Na sua capa tem bolso?',.5)]},
],7)
# 8 — vila viva observando
pagina('grande+2',[
 {'arte':SENT,'narra':[N('A Vila sem Nome, quando ainda tinha gente, pão e festa.')],
  'fala':[FL('Capitão... eles estão rindo de novo.',ECO),
          FL('Não olha, Eco.',CAP)]},
 {'arte':'vila-mercado','cx':.3,'cy':.5,'fala':[FL('A moça do lenço amarelo fez pão de mel!',ECO)]},
 {'arte':SENT,'cx':.6,'fala':[FL('A luz pode estar entre eles. Vigia.',CAP),
   FL('Vigiando. Com fome, mas vigiando.',ECO)]},
],8)
# 9 — porta da Velha (outro lado da nº1)
pagina('5q',[
 {'arte':SENT,'ono':[O('TOC. TOC.',(240,238,230))],
  'fala':[FL('Abre, velha. Procuramos uma luz dourada.',CAP)]},
 {'arte':CASA,'cx':.4,'fala':[FL('Luz? Aqui só tem vela e teimosia.',.5)]},
 {'arte':SENT,'cx':.6,'fala':[FL('Capitão... ela ofereceu chá.',ECO)]},
 {'arte':P10,'cx':.7,'cy':.6,'fala':[FL('Recuar. A raiz dessa casa... olha pra gente.',CAP)]},
 {'arte':FRAG,'fala':[FL('Raiz que olha, chá que chama... essa casa é viva, Capitão.',ECO)]},
],9)
# 10 — recuo, discussão
pagina('grande+2',[
 {'arte':SENT,'fala':[FL('A gente recuou por causa de uma RAIZ?',ECO),
   FL('A gente recuou porque eu mandei.',CAP)]},
 {'arte':SENT,'cx':.72,'cy':.45,'fala':[FL('E se a luz estiver lá dentro?',ECO)]},
 {'arte':SENT,'cx':.3,'cy':.45,'fala':[FL('Se estivesse, o Vazio tinha gritado.',CAP),
   FL('O Vazio não grita há séculos, Capitão.',ECO)]},
],10)
# 11 — Eco volta sozinho, gato
pagina('4q',[
 {'arte':'eco-sozinho','cy':.32,'narra':[N('Naquela noite, Eco fez o que Sentinela não faz: voltou sozinho.')],
  'fala':[FL('Só vou olhar a janela. Só olhar.',.5,'pensamento')]},
 {'arte':'cha-soleira','fala':[FL('Você de novo, elmo torto?',.7),
   FL('Eu... eu vim pelo chá. Quer dizer, pela luz! PELA LUZ!',.35)]},
 {'arte':'cha-soleira','cx':.7,'cy':.6,'fala':[FL('Miau.',.75)]},
 {'arte':'velha-e-gato','cx':.5,'fala':[FL('O gato aprovou você. Senta, menino de lata.',.4)]},
],11)
# 12 — Capitão descobre
pagina('grande+2',[
 {'arte':'patrulha-nevoa','cy':.3,'ono':[O('ECO!',(200,150,255))],
  'fala':[FL('Onde você estava?!',.78),FL('Patrulhando! Longe! Bem longe da casa do chá!',.25)]},
 {'arte':'patrulha-nevoa','cx':.78,'fala':[FL('Você cheira a chá e a raiz.',.5)]},
 {'arte':'patrulha-nevoa','cx':.28,'fala':[FL('É meu defeito favorito, lembra?',.5),
   FL('Um dia esse defeito mata você.',.5)]},
],12)
# 13 — larvas
pagina('4q',[
 {'arte':'larvas-ataque','cy':.2,'ono':[O('SSSSSH!',(255,214,90))],
  'fala':[FL('Larvas da Essência! Costas comigo, Eco!',CAP)]},
 {'arte':'larvas-ataque','cx':.72,'cy':.55,'fala':[FL('Tô nas suas costas! Literalmente!',ECO)]},
 {'arte':'larvas-ataque','cx':.35,'cy':.65,'ono':[O('CLANG!',(240,238,230))],
  'fala':[FL('Essa quase pegou seu elmo torto!',CAP)]},
 {'arte':'larvas-ataque','cx':.6,'cy':.4,'fala':[FL('Meu elmo já é torto, Capitão. Ela ia consertar!',ECO)]},
],13)
# 14 — Eco rachado, Capitão remenda
pagina('grande+2',[
 {'arte':'acampamento','fala':[FL('Ai. Minha rachadura abriu mais um pouquinho.',ECO),
   FL('Senta. Não se mexe.',CAP)]},
 {'arte':'acampamento','cx':.35,'cy':.6,'fala':[FL('Você tá me remendando com fio de capa?',ECO)]},
 {'arte':'acampamento','cx':.7,'cy':.45,'fala':[FL('Sentinela não deixa Sentinela pra trás.',CAP),
   FL('...Isso foi quase um carinho, Capitão.',ECO)]},
],14)
# 15 — rio espelho
pagina('grande+2',[
 {'arte':'rio-espelho','cy':.2,'narra':[N('Num rio que não devia refletir nada...')],
  'fala':[FL('Capitão. CAPITÃO. Vem ver isso.',ECO)]},
 {'arte':'rio-espelho','cx':.45,'cy':.7,'fala':[FL('No reflexo... eu tenho rosto. Rosto de gente.',ECO)]},
 {'arte':'rio-espelho','cx':.5,'cy':.35,'fala':[FL('Não olha pra isso, Eco.',CAP),
   FL('Você também tem um aí dentro, né?',ECO)]},
],15)
# 16 — sino do Vazio
pagina('5q',[
 {'arte':'voz-vazio','cy':.2,'ono':[O('DONG...',(200,150,255))],
  'narra':[N('Então, depois de séculos de silêncio...')]},
 {'arte':SENT,'cx':.6,'fala':[FL('Você ouviu isso?!',ECO,'grito')]},
 {'arte':SENT,'cx':.35,'fala':[FL('O Sino do Vazio. Ele só toca quando...',CAP)]},
 {'arte':FRAG,'fala':[FL('...quando a luz acende de novo.',ECO)]},
 {'arte':SOMBRA,'cx':.6,'fala':[FL('Posições. E Eco... sem chá dessa vez.',CAP)]},
],16)

# 17 — Sera cruza a estrada
pagina('grande+2',[
 {'arte':'sera-mapa','cy':.24,'cx':.58,'ono':[O('TOC. TOC. TOC.',(240,238,230))],
  'fala':[FL('Alto! Quem cruza a estrada da névoa?',CAP),
          FL('Sera, cartógrafa. Desenho lugares que somem.',.75)]},
 {'arte':'sera-mapa','fala':[FL('E vocês dois? Estão no mapa de alguém?',.8),
   FL('A gente é o que apaga os lugares do mapa, moça.',.55)]},
 {'arte':'sera-mapa','cx':.65,'cy':.6,'fala':[FL('Então senta aí, apagador. Quero desenhar vocês.',.8)]},
],17)
# 18 — desenho / coleção
pagina('4q',[
 {'arte':'sera-mapa','cx':.4,'cy':.55,'fala':[FL('Ninguém nunca desenhou a gente...',ECO)]},
 {'arte':'colecao-eco','cx':.35,'cy':.6,'fala':[FL('Olha, Sera! Minha coleção! Colher, botão, sininho!',.3)]},
 {'arte':'sera-mapa','cx':.7,'cy':.65,'fala':[FL('Você guarda o mundo em pedacinhos, Eco.',.8)]},
 {'arte':'acampamento','cx':.5,'cy':.5,'fala':[FL('Alguém tem que guardar. O resto a gente apaga.',CAP)]},
],18)
# 19 — a voz cobra, Capitão mente
pagina('grande+2',[
 {'arte':'voz-vazio','narra':[N('Naquela noite, a fenda abriu de novo.')],
  'fala':[FL('RELATÓRIO!',.5,'grito')]},
 {'arte':'voz-vazio','cx':.3,'cy':.65,'fala':[FL('Nada encontrado, senhor. Só névoa e raiz.',CAP)]},
 {'arte':'voz-vazio','cx':.75,'cy':.65,'fala':[FL('...CONTINUEM ESPERANDO.',.5,'grito'),
   FL('Capitão... você mentiu pro Vazio?',ECO)]},
],19)
# 20 — discussão
pagina('4q',[
 {'arte':SENT,'fala':[FL('Você sabe da casa. Sabe do chá. Sabe de tudo!',ECO)]},
 {'arte':SENT,'cx':.3,'cy':.45,'fala':[FL('Eu sei que se eu contar, ele manda queimar a vila.',CAP)]},
 {'arte':SENT,'cx':.72,'cy':.45,'fala':[FL('E desde quando você se importa com vila?!',ECO)]},
 {'arte':'patrulha-nevoa','cx':.78,'fala':[FL('Desde que meu soldado começou a colecionar colher.',.78)]},
],20)
# 21 — separação
pagina('grande+2',[
 {'arte':'eco-sozinho','cy':.32,'narra':[N('Eco foi embora antes do amanhecer. Sem fazer barulho. Quase.')],
  'fala':[FL('Sentinela que mente, que coleciona, que toma chá... quem sou eu?',.5,'pensamento')]},
 {'arte':'acampamento','cx':.35,'fala':[FL('Eco? ...Eco!',CAP,'grito')]},
 {'arte':'acampamento','cx':.7,'cy':.6,'narra':[N('Só a coleção ficou. E o sininho, tocando sozinho no vento.')],
  'fala':[FL('Ele deixou o tesouro dele...',CAP)]},
],21)
# 22 — Capitão sozinho
pagina('grande+2',[
 {'arte':'acampamento','cx':.3,'cy':.2,'narra':[N('A patrulha continuou. Sem perguntas.')],
  'fala':[FL('...',.5)]},
 {'arte':'rio-espelho','cx':.5,'cy':.35,'fala':[FL('Você também tem um aí dentro, né?',.5,'pensamento')]},
 {'arte':'rio-espelho','cx':.45,'cy':.7,'fala':[FL('Tenho, Eco. E ele tá com saudade de você.',CAP)]},
],22)
# 23 — Eco na soleira
pagina('4q',[
 {'arte':'cha-soleira','fala':[FL('Voltei, senhora. Mas não pela luz.',.35)]},
 {'arte':'velha-e-gato','cx':.5,'fala':[FL('Eu sei, menino de lata. Entra. O chá esfria.',.4)]},
 {'arte':'cha-soleira','cx':.65,'cy':.6,'fala':[FL('A senhora espera alguém há séculos, né? Eu conheço esse olhar.',.35)]},
 {'arte':FRAG,'fala':[FL('E você, Eco? Espera quem?',.5),
   FL('...Um capitão teimoso reconhecer que tem coração.',.5)]},
],23)
# 24 — fragmento acende
pagina('grande+2',[
 {'arte':FRAG,'ono':[O('✦ ✦ ✦',(255,230,150))],
  'fala':[FL('Sua luz tá acendendo!',.68,'grito')]},
 {'arte':'velha-e-gato','cx':.5,'narra':[N('Na Vila sem Nome, uma janela brilhou mais forte que em séculos.')],
  'fala':[FL('Ele acordou, Eco. O menino dos espinhos acordou.',.5)]},
 {'arte':SENT,'cx':.6,'ono':[O('DONG! DONG!',(200,150,255))],
  'fala':[FL('O sino! O Capitão vai vir pra cá!',ECO)]},
],24)
# 25 — reconciliação
pagina('grande+2',[
 {'arte':'patrulha-nevoa','cy':.2,'fala':[FL('ECO!',.78,'grito'),FL('CAPITÃO!',.25,'grito')]},
 {'arte':'colecao-eco','cx':.35,'cy':.6,'fala':[FL('Trouxe sua coleção. Não perdi nada. Nem o sininho.',.78)]},
 {'arte':'patrulha-nevoa','cx':.5,'fala':[FL('A luz acendeu. Ele tá vindo. O que a gente faz?',.25),
   FL('O que a gente sempre fez: espera. Juntos.',.78)]},
],25)
# 26 — escolha
pagina('4q',[
 {'arte':'voz-vazio','cx':.5,'cy':.5,'fala':[FL('A LUZ ACENDEU. TRAGAM ELA. E O MENINO.',.5,'grito')]},
 {'arte':SENT,'cx':.35,'fala':[FL('Ordens são ordens, Eco.',CAP)]},
 {'arte':SENT,'cx':.72,'fala':[FL('E se a gente conversar com ele antes?',ECO)]},
 {'arte':SENT,'cx':.5,'cy':.6,'fala':[FL('Eco. Nós SOMOS o antes.',CAP),
   FL('Então o antes pode ser gentil, ué.',ECO)]},
],26)
# 27 — Kravenox chega
pagina('grande+2',[
 {'arte':'kravenox-chega','cy':.2,'cx':.55,'narra':[N('Naquela noite, olhos vermelhos entraram na Vila sem Nome.')],
  'fala':[FL('Capitão... é ele. É ELE!',ECO)]},
 {'arte':'kravenox-chega','cx':.35,'cy':.55,'fala':[FL('Silêncio, Eco. Posições.',CAP)]},
 {'arte':SOMBRA,'cx':.6,'fala':[FL('Ele tá batendo na porta dela... igual eu bati.',ECO)]},
],27)
# 28 — a espera acaba
pagina('2+grande',[
 {'arte':SENT,'cx':.6,'fala':[FL('Ela abriu a porta pra ele, Capitão!',ECO)]},
 {'arte':SENT,'cx':.65,'fala':[FL('Ela esperou séculos por esse momento.',CAP)]},
 {'arte':'kravenox-chega','cy':.2,'cx':.55,'narra':[N('Armaduras negras surgiram entre a névoa. A espera tinha acabado. A história, não.')],
  'fala':[FL('FIM — continua no Livro I.',.5)]},
],28)
# 29 — epílogo: nome escolhido
pagina('2v',[
 {'arte':'acampamento','cy':.2,'fala':[FL('Capitão... se um dia a gente puder escolher nome...',ECO),
   FL('Eco já é nome. Você escolheu ele todo dia.',CAP)]},
 {'arte':'colecao-eco','cx':.5,'cy':.55,'narra':[N('E na coleção do Eco, entre a colher e o sininho, entrou um desenho: duas Sentinelas, desenhadas por alguém que não teve medo.')],
  'fala':[FL('Esse é meu tesouro favorito.',.3)]},
],29)
# 30 — mundo expandido: relatórios
pagina('4q',[
 {'arte':SENT,'cx':.5,'cy':.5,'narra':[N('Relatórios oficiais do Eco:')],
  'fala':[FL('A velha ofereceu chá. Repito: CHÁ.',ECO)]},
 {'arte':'colecao-eco','cx':.5,'cy':.55,'narra':[N('Inventário da coleção:')],
  'fala':[FL('Colher, botão, sininho, desenho. E um capitão.',.3)]},
 {'arte':'rio-espelho','cx':.5,'cy':.55,'narra':[N('Coisas que o Capitão nunca relatou:')],
  'fala':[FL('O rosto no rio. A mentira. A saudade.',CAP)]},
 {'arte':'cha-soleira','cx':.5,'cy':.5,'narra':[N('Boatos da Vila sem Nome:')],
  'fala':[FL('Dizem que até Sentinela aprende a esperar com o coração.',.4)]},
],30)

# ---------- PRÓXIMA EDIÇÃO ----------
im=cover(arte('proxima-talia'),W,H,0.5,0.3)
grad=Image.new('L',(1,520))
for i in range(520): grad.putpixel((0,i),int(235*(1-i/520)))
im.paste(Image.new('RGB',(W,520),(5,6,10)),(0,0),grad.resize((W,520)))
d=ImageDraw.Draw(im,'RGBA')
d.text((W//2,128),'NA PRÓXIMA EDIÇÃO',font=font('sans_b',52),fill=(201,162,75),anchor='mm')
d.text((W//2,256),'A PORTA QUE',font=font('titulo',104),fill=(245,238,220),anchor='mm')
d.text((W//2,370),'ELA SEGUROU',font=font('titulo',104),fill=(255,214,90),anchor='mm')
balao(im,'Vai, Trança! Eu seguro a porta, você guarda o mundo!',90,H-520,640,(300,H-260))
balao(im,'Combinado?',W-560,H-340,480,(W-300,H-120))
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

# ---------- CONTRACAPA ----------
im=Image.new('RGB',(W,H),(14,12,22))
im.paste(cover(arte('capa02'),W-200,880,0.5,0.3),(100,130)); d=ImageDraw.Draw(im)
d.rectangle([100,130,W-100,1010],outline=(150,100,220),width=4)
d.text((W//2,1120),'“Sentinela não sente cheiro.”',font=font('serif',52),fill=(245,238,220),anchor='mm')
d.text((W//2,1200),'“Eu sinto. É meu defeito favorito.”',font=font('serif',52),fill=(245,238,220),anchor='mm')
d.text((W//2,1310),'— CAPITÃO E ECO',font=font('sans_b',40),fill=(200,150,255),anchor='mm')
d.text((W//2,1480),'KRAVENOX · GIBI Nº 2 EXPANDIDO',font=font('sans_b',44),fill=(220,214,196),anchor='mm')
d.text((W//2,1550),'Histórias complementares do Reino Quebrado',font=font('serif',38),fill=(170,164,148),anchor='mm')
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

for i,p in enumerate(paginas,1): p.save(os.path.join(PAG,f'pagina-{i:02d}.png'))
paginas[0].save(os.path.join(BASE,'capa-02.png'))
pdf=os.path.join(BASE,'Kravenox-Gibi-02-Expandido-v2-CORRIGIDA-As-Sentinelas-do-Vazio.pdf')
paginas[0].save(pdf,'PDF',resolution=200.0,save_all=True,append_images=paginas[1:])
print('páginas:',len(paginas),'quadros de história:',quadros_total,'pdf:',pdf,os.path.getsize(pdf))
