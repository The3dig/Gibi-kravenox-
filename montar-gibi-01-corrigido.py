#!/usr/bin/env python3
"""Gibi Kravenox nº1 EXPANDIDO: quadros + balões de conversa (PIL)."""
import os, glob, math
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('/home/hatch/workspace/kravenox-gibi-v3-corrigido')
ARTE = os.path.expanduser('~/workspace/kravenox-gibi-v2/arte'); PAG = os.path.join(BASE, 'paginas')
os.makedirs(PAG, exist_ok=True)
W, H = 1240, 1754
F = {'titulo':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
 'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
 'sans_b':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}
def font(k,s): return ImageFont.truetype(F[k],s)
def arte(nome):
    hits=[h for h in sorted(glob.glob(os.path.join(ARTE,f'*{nome}*'))) if not h.endswith('.json')]
    if not hits: raise FileNotFoundError(nome)
    return hits[-1]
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
            tb=b[6] if len(b)>6 else 'fala'; mw=int(w*.86) if tb=='grito' else int(w*.92); bw,bh=_medir(b[0],mw,32 if tb=='grito' else 36,tb); itens.append(('fala',b,bh+18))
        banda=sum(i[2] for i in itens)+ (16 if itens else 0)
        banda=min(banda,int(h*.62))
        arte_y=y+banda; arte_h=h-banda
        # fundo da faixa: degradê escuro quente
        if banda:
            faixa=Image.new('RGB',(w,banda),(24,20,18))
            im.paste(faixa,(x,y))
        cy=q.get('cy',.5)
        # enquadramento mais alto pra manter rostos no recorte mais baixo
        cy=min(cy,.42)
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

# ---------- CAPA ----------
im=cover(arte('capa'),W,H)
for (y0,hh,inv) in [(0,560,True),(H-460,460,False)]:
    grad=Image.new('L',(1,hh))
    for i in range(hh): grad.putpixel((0,i),int(235*((1-i/hh) if inv else i/hh)))
    im.paste(Image.new('RGB',(W,hh),(5,6,10)),(0,y0),grad.resize((W,hh)))
d=ImageDraw.Draw(im,'RGBA')
d.text((W//2,92),'REINO QUEBRADO',font=font('sans_b',44),fill=(201,162,75),anchor='mm')
d.text((W//2,212),'KRAVENOX',font=font('titulo',168),fill=(245,238,220),stroke_width=6,stroke_fill=(60,8,8),anchor='mm')
d.text((W//2,332),'GIBI  Nº 1',font=font('sans_b',58),fill=(255,214,90),anchor='mm')
d.text((W//2,414),'EDIÇÃO EXPANDIDA · BALÕES LIVRES',font=font('sans_b',42),fill=(245,238,220),anchor='mm')
d.text((W//2,H-268),'A MULHER',font=font('titulo',104),fill=(245,238,220),anchor='mm')
d.text((W//2,H-156),'QUE ESPEROU',font=font('titulo',104),fill=(255,214,90),anchor='mm')
d.text((W//2,H-52),'Uma história que não está nos livros',font=font('serif',38),fill=(220,214,196),anchor='mm')
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

# ---------- CRÉDITOS ----------
im=Image.new('RGB',(W,H),(16,18,24)); d=ImageDraw.Draw(im)
d.text((W//2,150),'KRAVENOX',font=font('titulo',110),fill=(245,238,220),anchor='mm')
d.text((W//2,240),'GIBI Nº 1 EXPANDIDO — A MULHER QUE ESPEROU',font=font('sans_b',38),fill=(201,162,75),anchor='mm')
im.paste(cover(arte('ficha-velha'),W-160,500,0.5,0.08),(80,320)); d=ImageDraw.Draw(im)
d.rectangle([80,320,W-80,820],outline=(201,162,75),width=4)
texto=("NESTA EDIÇÃO\n\n"
 "Os gibis de Kravenox contam as histórias que não estão nos livros: "
 "complementos do Reino Quebrado, vividos pelos outros personagens.\n\n"
 "Conheça Tália, a amiga de boca grande; a Mestra Véspera; Dona Mirta e "
 "seus pães e boatos; Bram, o ferreiro; Lume, o menino do chapéu grande; "
 "Sera, a cartógrafa; o Capitão e Eco, Sentinelas que conversam demais; "
 "e o Gato Sem Nome.\n\n"
 "Universo e personagens: Rone Ignacio da Silva\n"
 "Edição, roteiro e arte: Muse")
y=880
for par in texto.split('\n'):
    if not par: y+=20; continue
    f=font('sans_b',42) if par=='NESTA EDIÇÃO' else font('serif',39)
    cor=(201,162,75) if par=='NESTA EDIÇÃO' else (232,226,210)
    for l in wrap(d,par,f,W-200): d.text((100,y),l,font=f,fill=cor); y+=54
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

V='p03-vila'; CASA='p04-casa'; TEMPLO='p05-templo'; CISMA='p06-cisma'
EST='p07-estatua'; ANOS='p08-anos'; ROSTOS='p09-rostos'; SENT='p10-sentinelas'
MUDA='p11-muda'; SINO='p12-sino'; PREP='p13-prepara'; SOMBRA='p14-sombra'
PORTA='p15-porta'; FINAL='p16-final'; PROX='p17-proxima'

# 3 — hoje: vila morta, gato
pagina('grande+2',[
 {'arte':V,'narra':[('A Vila sem Nome. Séculos depois do Grande Cisma.',.05,.06,.8)],
  'fala':[('Miau.',.68,.62,.24,.8,.85)]},
 {'arte':'velha-e-gato','cx':.4,
  'fala':[('Eu sei. Também ouvi o silêncio mudar.',.05,.06,.62,.35,.55)]},
 {'arte':'fragmento-conversa','cx':.5,
  'fala':[('Calma, velho amigo. Se fosse ele, você brilhava diferente.',.05,.05,.9,.5,.6)]},
],3)
# 4 — casa: conversa com fragmento e gato
pagina('4q',[
 {'arte':CASA,'fala':[('Chá?',.06,.06,.34,.4,.6),('Miau.',.6,.3,.3,.75,.7)]},
 {'arte':'fragmento-conversa','fala':[('Você já foi uma estrela, sabia?',.05,.05,.9,.5,.62)]},
 {'arte':'velha-e-gato','cx':.65,'fala':[('Ele também já foi só um menino.',.05,.06,.9,.45,.55)]},
 {'arte':CASA,'cx':.7,'cy':.7,'fala':[('Séculos, e eu ainda ensaio o que dizer.',.05,.05,.9,.5,.6,'pensamento')]},
],4)
# 5 — flashback refeitorio
pagina('grande+2',[
 {'arte':'ordem-refeitorio','narra':[('Muito antes. Templo da Ordem da Essência.',.05,.05,.75)],
  'fala':[('Você comeu meu pão de mel outra vez, Trança!',.04,.58,.58,.78,.42),
          ('Era oferenda. A Essência mandou dividir.',.55,.36,.42,.28,.42)]},
 {'arte':'ordem-refeitorio','cx':.25,'cy':.4,
  'fala':[('A Essência mandou, foi?',.05,.06,.9,.78,.45)]},
 {'arte':'ordem-refeitorio','cx':.75,'cy':.45,
  'fala':[('Ela fala comigo. Você que não escuta.',.05,.06,.9,.25,.45)]},
],5)
# 6 — treino
pagina('5q',[
 {'arte':'ordem-treino','fala':[('Hoje eu te derrubo, Trança!',.04,.06,.55,.3,.6)]},
 {'arte':'ordem-treino','cx':.3,'ono':[('PAF!',.5,.3,84,(255,160,80))]},
 {'arte':'ordem-treino','cx':.75,'cy':.6,'fala':[('Ai! Meu orgulho!',.08,.06,.84,.5,.6,'grito')]},
 {'arte':'ordem-treino','cx':.5,'cy':.35,'fala':[('Seu orgulho cai toda terça.',.05,.05,.9,.5,.6)]},
 {'arte':TEMPLO,'cx':.6,'fala':[('Um dia você guarda o mundo. Eu guardo você.',.05,.05,.9,.5,.62)]},
],6)
# 7 — biblioteca segredo
pagina('2+grande',[
 {'arte':'ordem-biblioteca','cx':.35,'fala':[('Isso aqui é proibido, Tália.',.05,.05,.9,.45,.6)]},
 {'arte':'ordem-biblioteca','cx':.7,'fala':[('Por isso mesmo é bom.',.05,.05,.9,.5,.6)]},
 {'arte':'ordem-biblioteca','narra':[('“Se o céu rachar, os fragmentos procurarão mãos que saibam esperar.”',.06,.05,.88)],
  'fala':[('Mãos que saibam esperar... Que mãos são essas?',.04,.62,.6,.3,.9),
          ('As suas, sua boba. Você espera até a sopa esfriar.',.5,.4,.47,.72,.75)]},
],7)
# 8 — mestra
pagina('grande+2',[
 {'arte':'ordem-mestra','fala':[('Quem entrou na biblioteca proibida?',.04,.05,.6,.35,.5),
   ('A Essência?',.66,.3,.32,.8,.65)]},
 {'arte':'ordem-mestra','cx':.3,'cy':.45,'fala':[('Não ria, Tália.',.06,.05,.88,.5,.6)]},
 {'arte':'ordem-mestra','cx':.72,'cy':.4,
  'fala':[('E você, Guardiã: quando o céu rachar, corra. Não lute. Guarde.',.05,.05,.9,.5,.62)]},
],8)
# 9 — cisma fuga
pagina('5q',[
 {'arte':CISMA,'ono':[('CRAAAASH!',.5,.32,110,(255,120,70))],
  'narra':[('A noite em que o céu se abriu.',.05,.05,.7)]},
 {'arte':'cisma-fuga-amigas','cx':.35,'fala':[('O fragmento! Pega o fragmento!',.05,.05,.9,.45,.6,'grito')]},
 {'arte':'cisma-fuga-amigas','cx':.72,'fala':[('E você?!',.08,.05,.7,.5,.6,'grito')]},
 {'arte':'cisma-fuga-amigas','cx':.55,'cy':.65,'fala':[('Eu seguro a porta. Você guarda o mundo. Combinado?',.05,.05,.9,.5,.65)]},
 {'arte':CISMA,'cx':.6,'cy':.7,'fala':[('TÁLIA!',.25,.08,.5,.5,.6,'grito')]},
],9)
# 10 — chegada vila mercado
pagina('grande+2',[
 {'arte':'vila-mercado','narra':[('Ela correu até onde o mapa acabava: a Vila sem Nome.',.05,.05,.85)],
  'fala':[('Moça! Você tem cara de quem fugiu do fim do mundo!',.03,.55,.6,.8,.88),
          ('...foi só impressão?',.62,.34,.36,.3,.7)]},
 {'arte':'vila-mercado','cx':.3,'cy':.45,'fala':[('Senta. Pão primeiro, fim do mundo depois.',.05,.05,.9,.5,.6)]},
 {'arte':'vila-mercado','cx':.75,'cy':.4,'fala':[('Eu sou Mirta. Aqui ninguém tem nome, mas todo mundo tem fome.',.05,.05,.9,.5,.62)]},
],10)
# 11 — ferreiro
pagina('4q',[
 {'arte':'vila-ferreiro','fala':[('Uma fechadura que ninguém abre?',.05,.05,.9,.45,.6)]},
 {'arte':'vila-ferreiro','cx':.7,'fala':[('Bram faz. Bram é o melhor. Bram sou eu.',.05,.05,.9,.5,.6)]},
 {'arte':'vila-ferreiro','cx':.35,'cy':.7,'ono':[('TÉN! TÉN!',.5,.25,76)],
  'fala':[('Pra guardar o quê, moça?',.05,.55,.9,.5,.85)]},
 {'arte':'vila-ferreiro','cx':.6,'cy':.55,'fala':[('Uma promessa.',.08,.06,.8,.5,.6),
   ('Então faço duas chaves. Promessa boa tem reserva.',.05,.42,.9,.55,.8)]},
],11)
# 12 — festa
pagina('grande+2',[
 {'arte':'vila-festa','fala':[('Dança comigo, tia Trança!',.04,.08,.52,.86,.65),
   ('Eu não danço, Lume.',.58,.3,.4,.52,.7)]},
 {'arte':'vila-festa','cx':.35,'cy':.6,'fala':[('Todo mundo dança. Uns só demoram séculos.',.05,.05,.9,.5,.62)]},
 {'arte':'vila-festa','cx':.75,'cy':.5,'ono':[('♪ ♪ ♪',.5,.3,80,(255,230,150))],
  'fala':[('Viu? A Essência aprovou.',.05,.58,.9,.5,.88)]},
],12)
# 13 — estátua e boatos
pagina('2v',[
 {'arte':EST,'fala':[('Dizem que os irmãos da estátua voltam um dia.',.04,.06,.58,.3,.7),
   ('Dizem muita coisa, Mirta.',.56,.36,.42,.74,.75)]},
 {'arte':ROSTOS,'fala':[('E se um deles bater na sua porta, hein?',.04,.06,.6,.32,.7),
   ('Aí eu ofereço chá. E cobro a demora.',.5,.42,.48,.72,.8)]},
],13)
# 14 — anos, Lume cresce, despedida
pagina('5q',[
 {'arte':ANOS,'cy':.02,'narra':[('Os anos passaram. A vila foi ficando quieta.',.05,.05,.85)]},
 {'arte':'vila-despedida','cx':.3,'fala':[('Vem com a gente, Trança.',.05,.05,.9,.45,.6)]},
 {'arte':'vila-despedida','cx':.72,'fala':[('Meu lugar é aqui, Mirta.',.05,.05,.9,.5,.6)]},
 {'arte':'vila-despedida','cx':.5,'cy':.65,'fala':[('Então fica com minha muda. Planta ela por mim.',.05,.05,.9,.5,.65)]},
 {'arte':ANOS,'cx':.65,'cy':.7,'fala':[('Planto, Lume. E espero por todos vocês também.',.05,.05,.9,.5,.65)]},
],14)
# 15 — estações
pagina('2+grande',[
 {'arte':'seculos-estacoes','cx':.25,'narra':[('Primavera. Verão.',.06,.06,.88)]},
 {'arte':'seculos-estacoes','cx':.75,'narra':[('Outono. Inverno. Séculos.',.06,.06,.88)]},
 {'arte':'velha-e-gato','fala':[('Você é o mesmo gato ou o neto dele?',.04,.06,.6,.32,.7),
   ('Miau.',.7,.34,.26,.82,.72)]},
],15)
# 16 — sentinelas conversa
pagina('grande+2',[
 {'arte':'sentinelas-conversa','narra':[('Enquanto isso, na estrada de névoa...',.05,.05,.8)],
  'fala':[('Capitão, a gente procura esse fragmento há séculos.',.03,.55,.62,.8,.45),
          ('Ordens são ordens, Eco.',.62,.34,.36,.3,.38)]},
 {'arte':'sentinelas-conversa','cx':.72,'cy':.45,'fala':[('E se ele estiver numa casa com cheiro de chá?',.05,.05,.9,.5,.62)]},
 {'arte':'sentinelas-conversa','cx':.3,'cy':.45,'fala':[('Sentinela não sente cheiro.',.05,.05,.9,.28,.6),
   ('Eu sinto. É meu defeito favorito.',.05,.48,.9,.78,.85)]},
],16)
# 17 — sentinelas na porta, despista
pagina('5q',[
 {'arte':SENT,'cy':.05,'ono':[('TOC. TOC.',.5,.25,88,(240,238,230))],
  'fala':[('Abre, velha. Procuramos uma luz dourada.',.04,.55,.62,.3,.9)]},
 {'arte':CASA,'cx':.4,'fala':[('Luz? Aqui só tem vela e teimosia.',.05,.05,.9,.45,.6)]},
 {'arte':'sentinelas-conversa','cx':.6,'fala':[('Capitão... ela ofereceu chá.',.05,.05,.9,.5,.6)]},
 {'arte':SENT,'cx':.7,'cy':.6,'fala':[('Recuar. A raiz dessa casa... olha pra gente.',.05,.05,.9,.5,.65)]},
 {'arte':'fragmento-conversa','fala':[('Viu? Raiz também sabe guardar segredo.',.05,.05,.9,.5,.62)]},
],17)
# 18 — Sera chega
pagina('grande+2',[
 {'arte':'viajante-cartografa','ono':[('TOC. TOC. TOC.',.5,.2,80,(240,238,230))],
  'fala':[('Desculpa, senhora... meu mapa diz que aqui não tem nada.',.03,.55,.64,.3,.9),
          ('Seu mapa está certo. Entra, nada tem chá.',.6,.32,.38,.78,.7)]},
 {'arte':'viajante-cartografa','cx':.7,'cy':.45,'fala':[('Sou Sera. Desenho lugares que somem.',.05,.05,.9,.5,.62)]},
 {'arte':'viajante-cartografa','cx':.3,'cy':.5,'fala':[('Então desenha devagar. Este aqui demorou séculos.',.05,.05,.9,.5,.62)]},
],18)
# 19 — fogueira conversa
pagina('4q',[
 {'arte':'viajante-fogueira','fala':[('Lá fora, falam de um irmão que voltou da morte.',.05,.05,.9,.45,.62)]},
 {'arte':'viajante-fogueira','cx':.72,'fala':[('Falam? Ou torcem?',.08,.06,.84,.5,.6)]},
 {'arte':'viajante-fogueira','cx':.35,'cy':.65,'fala':[('A senhora conheceu ele?',.05,.05,.9,.5,.62)]},
 {'arte':'fragmento-conversa','fala':[('Conheci o mundo quando ele ainda era lenda viva, menina.',.05,.05,.9,.5,.65)]},
],19)
# 20 — Sera parte
pagina('2v',[
 {'arte':'viajante-cartografa','cx':.6,'cy':.6,
  'fala':[('Deixo meu mapa. Um dia volto pra conferir.',.04,.06,.6,.32,.7),
          ('Volta. Eu espero. É meu talento.',.54,.4,.44,.74,.8)]},
 {'arte':V,'cx':.6,'cy':.65,'narra':[('Ela não voltou. Ou voltou numa geração que a Velha confundiu com sonho.',.05,.05,.9)],
  'fala':[('Miau.',.68,.6,.26,.8,.85)]},
],20)
# 21 — dúvida séculos
pagina('grande+2',[
 {'arte':'fragmento-conversa','fala':[('E se ele não vier, hein?',.05,.06,.55,.35,.65),
   ('...',.72,.3,.24,.82,.6)]},
 {'arte':MUDA,'fala':[('Você cresceu, muda do Lume. Ele ia rir.',.05,.05,.9,.5,.62)]},
 {'arte':'velha-e-gato','cx':.6,'fala':[('Não me olha assim. Esperar também é um jeito de lutar.',.05,.05,.9,.5,.65)]},
],21)
# 22 — sino / cristal racha
pagina('5q',[
 {'arte':SINO,'cy':.02,'ono':[('DONG...',.5,.3,104)],
  'narra':[('Numa noite sem lua...',.05,.05,.7)]},
 {'arte':SINO,'cx':.7,'cy':.6,'ono':[('CREC!',.5,.3,92,(255,150,90))]},
 {'arte':'fragmento-conversa','fala':[('Você sentiu isso?',.06,.06,.84,.5,.6)]},
 {'arte':CASA,'cx':.6,'fala':[('Ele acordou.',.12,.08,.7,.5,.62)]},
 {'arte':'velha-e-gato','cx':.4,'fala':[('Acorda, Gato Sem Nome. Hoje a espera acaba.',.05,.05,.9,.5,.65)]},
],22)
# 23 — prepara casa
pagina('4q',[
 {'arte':PREP,'fala':[('Dois lugares na mesa. Um pra mim...',.05,.05,.9,.45,.62)]},
 {'arte':PREP,'cx':.72,'fala':[('...e um pra quem deve séculos de visita.',.05,.05,.9,.5,.62)]},
 {'arte':'fragmento-conversa','fala':[('Você fica à vista hoje. Sem esconderijo.',.05,.05,.9,.5,.62)]},
 {'arte':'velha-e-gato','cx':.65,'fala':[('E você, comporte-se. Ele morde.',.05,.05,.9,.5,.62),
   ('Miau.',.62,.5,.3,.76,.85)]},
],23)
# 24 — sentinelas lá fora
pagina('grande+2',[
 {'arte':'sentinelas-conversa','fala':[('Capitão... a luz acendeu de novo.',.04,.06,.58,.8,.7),
   ('Então ele está vindo. Posições.',.56,.36,.42,.3,.75)]},
 {'arte':SOMBRA,'fala':[('Passos...',.08,.06,.6,.4,.6,'pensamento')]},
 {'arte':SOMBRA,'cx':.7,'cy':.65,'ono':[('TOC. TOC. TOC.',.5,.3,72,(240,238,230))]},
],24)
# 25 — porta, conversa
pagina('2v',[
 {'arte':'porta-conversa','fala':[('Você demorou.',.05,.06,.44,.78,.62)]},
 {'arte':'porta-conversa','cx':.65,'cy':.6,
  'fala':[('...Você guardou.',.05,.06,.52,.35,.62),
          ('Séculos, menino. Entra. O chá esfria.',.42,.42,.55,.7,.8)]},
],25)
# 26 — dentro, conversa
pagina('4q',[
 {'arte':PORTA,'fala':[('A Tália...?',.06,.06,.7,.4,.6)]},
 {'arte':'fragmento-conversa','fala':[('Segurou a porta pra eu fugir. Nunca esqueci.',.05,.05,.9,.5,.65)]},
 {'arte':CASA,'cx':.65,'fala':[('E a vila?',.08,.06,.7,.45,.6),
   ('Viveu. Riu. Partiu. Eu fiquei por todos.',.05,.44,.9,.5,.85)]},
 {'arte':'velha-e-gato','cx':.45,'fala':[('Ele não morde, Gato. Só o mundo morde ele.',.05,.05,.9,.5,.65)]},
],26)
# 27 — fragmento reage
pagina('grande+2',[
 {'arte':'fragmento-conversa','ono':[('✦ ✦ ✦',.5,.28,84,(255,230,150))],
  'fala':[('Ele reconheceu você.',.05,.58,.55,.35,.88)]},
 {'arte':'porta-conversa','cx':.4,'cy':.45,'fala':[('Então ainda há o que recuperar.',.05,.05,.9,.5,.62)]},
 {'arte':FINAL,'cx':.6,'fala':[('Há. Mas primeiro... eles encontraram você.',.05,.05,.9,.5,.65)]},
],27)
# 28 — final névoa
pagina('2+grande',[
 {'arte':FINAL,'cx':.35,'fala':[('Capitão, é ele. É ELE!',.1,.1,.8,.5,.65,'grito')]},
 {'arte':'sentinelas-conversa','cx':.65,'fala':[('Eco. Silêncio. E... tragam a escuridão.',.05,.05,.9,.5,.65)]},
 {'arte':FINAL,'cy':.0,'narra':[('Lá fora, armaduras negras surgiam entre a névoa. A espera tinha acabado. A história, não.',.05,.05,.9)],
  'fala':[('FIM — continua no Livro I.',.24,.72,.52,.5,.95)]},
],28)
# 29 — epílogo conversa gato
pagina('2v',[
 {'arte':'velha-e-gato','fala':[('Viu, Gato? Eu disse que ele vinha.',.04,.06,.6,.32,.7),
   ('Miau.',.7,.36,.26,.82,.75)]},
 {'arte':V,'cx':.55,'cy':.6,'narra':[('E a janela da Vila sem Nome, enfim, pôde apagar a luz — porque a luz tinha voltado pra casa.',.05,.05,.9)]},
],29)
# 30 — mundo expandido: cartas/boatos (página de respiro)
pagina('4q',[
 {'arte':'vila-mercado','cx':.4,'cy':.5,'narra':[('Boatos que a Mirta contava:',.06,.06,.88)],
  'fala':[('Dizem que a Trança conversa com pedra!',.05,.5,.9,.5,.85)]},
 {'arte':'ordem-refeitorio','cx':.6,'cy':.5,'narra':[('Lendas que a Tália espalhava:',.06,.06,.88)],
  'fala':[('Ela derrubou a Mestra uma vez. UMA vez.',.05,.5,.9,.5,.85)]},
 {'arte':'viajante-fogueira','cx':.5,'cy':.55,'narra':[('Mapas que a Sera desenhava:',.06,.06,.88)],
  'fala':[('Aqui não tem nada. Só uma senhora e séculos.',.05,.5,.9,.5,.85)]},
 {'arte':'sentinelas-conversa','cx':.5,'cy':.5,'narra':[('Relatórios do Eco:',.06,.06,.88)],
  'fala':[('A velha ofereceu chá. Repito: CHÁ.',.05,.5,.9,.5,.85)]},
],30)

# ---------- PRÓXIMA EDIÇÃO ----------
im=cover(arte(PROX),W,H)
grad=Image.new('L',(1,520))
for i in range(520): grad.putpixel((0,i),int(235*(1-i/520)))
im.paste(Image.new('RGB',(W,520),(5,6,10)),(0,0),grad.resize((W,520)))
d=ImageDraw.Draw(im,'RGBA')
d.text((W//2,128),'NA PRÓXIMA EDIÇÃO',font=font('sans_b',52),fill=(201,162,75),anchor='mm')
d.text((W//2,256),'AS SENTINELAS',font=font('titulo',104),fill=(245,238,220),anchor='mm')
d.text((W//2,370),'DO VAZIO',font=font('titulo',104),fill=(255,214,90),anchor='mm')
balao(im,'Capitão... a gente pode conversar com eles antes?',90,H-520,620,(300,H-260))
balao(im,'Eco. Nós SOMOS o antes.',W-640,H-360,560,(W-300,H-120))
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

# ---------- CONTRACAPA ----------
im=Image.new('RGB',(W,H),(13,15,20))
im.paste(cover(arte('capa'),W-200,880),(100,130)); d=ImageDraw.Draw(im)
d.rectangle([100,130,W-100,1010],outline=(201,162,75),width=4)
d.text((W//2,1120),'“Não há luz sem sombra...',font=font('serif',52),fill=(245,238,220),anchor='mm')
d.text((W//2,1200),'E tudo que foi tomado, eu vou recuperar.”',font=font('serif',52),fill=(245,238,220),anchor='mm')
d.text((W//2,1310),'— KRAVENOX',font=font('sans_b',40),fill=(201,162,75),anchor='mm')
d.text((W//2,1480),'KRAVENOX · GIBI Nº 1 EXPANDIDO',font=font('sans_b',44),fill=(220,214,196),anchor='mm')
d.text((W//2,1550),'Histórias complementares do Reino Quebrado',font=font('serif',38),fill=(170,164,148),anchor='mm')
d.rectangle([10,10,W-11,H-11],outline=(0,0,0),width=20); paginas.append(im)

for i,p in enumerate(paginas,1): p.save(os.path.join(PAG,f'pagina-{i:02d}.png'))
paginas[0].save(os.path.join(BASE,'capa-01.png'))
pdf=os.path.join(BASE,'Kravenox-Gibi-01-Expandido-v3-CORRIGIDA-A-Mulher-que-Esperou.pdf')
paginas[0].save(pdf,'PDF',resolution=200.0,save_all=True,append_images=paginas[1:])
print('páginas:',len(paginas),'quadros de história:',quadros_total,'pdf:',pdf,os.path.getsize(pdf))
