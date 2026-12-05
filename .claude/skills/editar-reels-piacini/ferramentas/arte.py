#!/usr/bin/env python3
"""Desenha as camadas fixas dos videos da Piacini: gancho, rotulo tecnico, cartelas e moldura de tribuna.

Usado pelo montar.py. Tudo sai em PNG com transparencia, nas medidas do quadro final.
Paleta e tipografia sao as da casa (conteudo-piacini, secao 11): navy em gradiente,
marfim, ouro, Inter e EB Garamond, e o Ponto Piacini desenhado como losango geometrico.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = os.path.join(RAIZ, 'recursos', 'fontes')

NAVY_A, NAVY_B, NAVY_C = (0, 37, 105), (0, 26, 77), (0, 18, 56)   # #002569 #001A4D #001238
MARFIM = (247, 245, 239)                                         # #F7F5EF
OURO = (207, 173, 99)                                            # #CFAD63
AZUL_CLARO = (147, 163, 200)                                     # #93A3C8
AZUL_RODAPE = (159, 176, 214)                                    # #9FB0D6


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(FONTES, nome), int(tam))


def gradiente(w, h):
    """Navy da casa, linear a 160 graus, de borda a borda."""
    ang = math.radians(160)
    dx, dy = math.sin(ang), -math.cos(ang)
    xs, ys = np.meshgrid(np.arange(w), np.arange(h))
    p = xs * dx + ys * dy
    p = (p - p.min()) / (p.max() - p.min())
    a, b, c = (np.array(x, dtype=float) for x in (NAVY_A, NAVY_B, NAVY_C))
    q = p[..., None]
    cor = np.where(q < 0.5, a + (b - a) * (q / 0.5), b + (c - b) * ((q - 0.5) / 0.5))
    return Image.fromarray(cor.astype('uint8'), 'RGB').convert('RGBA')


def losango(d, cx, cy, r, cor):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=cor)


def espacado(d, xy, txt, f, cor, esp, ancora='l'):
    """Texto com espacamento entre letras (caixa alta de kicker e rodape). Devolve a largura."""
    larg = sum(d.textlength(ch, font=f) for ch in txt) + esp * (len(txt) - 1)
    x, y = xy
    if ancora == 'm': x -= larg / 2
    if d is not None:
        for ch in txt:
            d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp
    return larg


def largura_espacada(txt, f, esp):
    d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    return sum(d.textlength(ch, font=f) for ch in txt) + esp * (len(txt) - 1)


def quebrar(txt, f, larg_max):
    """Quebra por largura medida, depois equilibra para nao sobrar palavra sozinha."""
    d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    ws = txt.split(); linhas = []; atual = ''
    for w in ws:
        t = (atual + ' ' + w).strip()
        if d.textlength(t, font=f) <= larg_max or not atual: atual = t
        else: linhas.append(atual); atual = w
    if atual: linhas.append(atual)
    if len(linhas) >= 2 and len(linhas[-1].split()) == 1 and len(linhas[-2].split()) > 2:
        p = linhas[-2].split(); linhas[-1] = p[-1] + ' ' + linhas[-1]; linhas[-2] = ' '.join(p[:-1])
    return linhas


def gancho(W, H, texto, posicao='peito'):
    """Frase de gancho escrita na tela nos primeiros segundos.
    Linhas separadas por |; uma linha entre *asteriscos* sai em italico e em ouro.
    Placa navy com fio de ouro a esquerda. posicao: 'peito' (padrao) ou 'topo'."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tam = 74; fr = fonte('EBGaramond-Medium.ttf', tam); fi = fonte('EBGaramond-MediumItalic.ttf', tam)
    larg_max = W - 2 * 80 - 2 * 46 - 14
    linhas = []
    for bruto in [p.strip() for p in texto.split('|') if p.strip()]:
        it = bruto.startswith('*') and bruto.endswith('*')
        limpo = bruto.strip('*')
        for l in quebrar(limpo, fi if it else fr, larg_max):
            linhas.append((l, it))
    d = ImageDraw.Draw(im)
    alt_linha = int(tam * 1.16)
    larg_txt = max(d.textlength(l, font=fi if it else fr) for l, it in linhas)
    pw, ph = int(larg_txt + 2 * 46 + 14), alt_linha * len(linhas) + 2 * 40
    x0 = 80
    y0 = 290 if posicao == 'topo' else 1420 - ph
    sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([x0, y0 + 8, x0 + pw, y0 + ph + 8], 10, fill=(0, 0, 0, 110))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], 10, fill=NAVY_B + (240,))
    d.rectangle([x0, y0, x0 + 7, y0 + ph], fill=OURO + (255,))
    y = y0 + 40 - int(tam * 0.10)
    for l, it in linhas:
        d.text((x0 + 14 + 46, y), l, font=fi if it else fr, fill=(OURO if it else MARFIM) + (255,)); y += alt_linha
    return im, (x0, y0, x0 + pw, y0 + ph)


def rotulo(W, H, texto, y_base=1390):
    """Etiqueta tecnica curta (dispositivo, sumula, etapa): placa navy pequena, a esquerda,
    logo acima da legenda. Caixa alta, Inter, com o Ponto Piacini na frente."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = fonte('Inter-SemiBold.ttf', 34); txt = texto.upper(); esp = 3
    lt = largura_espacada(txt, f, esp)
    ph = 76; pw = int(26 + 22 + 18 + lt + 30); x0 = 70; y0 = y_base - ph
    sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([x0, y0 + 6, x0 + pw, y0 + ph + 6], 8, fill=(0, 0, 0, 100))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], 8, fill=NAVY_B + (240,))
    losango(d, x0 + 26 + 11, y0 + ph // 2, 11, OURO + (255,))
    espacado(d, (x0 + 26 + 22 + 18, y0 + ph // 2 - 22), txt, f, MARFIM + (255,), esp)
    return im


def _rodape(d, W, y):
    f = fonte('Inter-Regular.ttf', 24); esp = 5
    a, b = 'PIACINI.ADV.BR', 'BRASÍLIA · DF'
    la, lb = largura_espacada(a, f, esp), largura_espacada(b, f, esp)
    vao = 26; total = la + vao + 14 + vao + lb; x = (W - total) / 2
    espacado(d, (x, y), a, f, AZUL_RODAPE + (255,), esp)
    losango(d, x + la + vao + 7, y + 15, 7, AZUL_RODAPE + (255,))
    espacado(d, (x + la + vao + 14 + vao, y), b, f, AZUL_RODAPE + (255,), esp)


def _logo(larg):
    """Logotipo claro para fundo navy, se o escritorio tiver fornecido um arquivo em alta."""
    arq = os.path.join(RAIZ, 'recursos', 'logo_piacini_claro.png')
    if not os.path.isfile(arq): return None
    lg = Image.open(arq).convert('RGBA')
    if lg.width < 800: return None                             # baixa resolucao: fica borrado no video
    return lg.resize((larg, int(lg.height * larg / lg.width)), Image.LANCZOS)


def cartela_final(W, H, aviso='Conteúdo informativo. Não substitui a análise do caso concreto.', linha=None):
    """Cartela de fechamento: navy da casa, Ponto Piacini, logotipo (quando houver arquivo em alta),
    uma linha opcional em EB Garamond, o aviso informativo e o rodape com o site."""
    im = gradiente(W, H); d = ImageDraw.Draw(im); cy = int(H * 0.44)
    lg = _logo(int(W * 0.52))
    if lg:
        im.alpha_composite(lg, ((W - lg.width) // 2, cy - lg.height // 2)); base = cy + lg.height // 2 + 70
    else:
        losango(d, W // 2, cy - 120, 20, OURO + (255,))
        f = fonte('EBGaramond-Medium.ttf', 92); t = 'PIACINI'; esp = 14
        espacado(d, (W / 2, cy - 70), t, f, MARFIM + (255,), esp, 'm')
        d.line([(W / 2 - 150, cy + 62), (W / 2 + 150, cy + 62)], fill=OURO + (255,), width=2)
        f2 = fonte('Inter-Regular.ttf', 27)
        espacado(d, (W / 2, cy + 84), 'ADVOCACIA RECURSAL', f2, AZUL_CLARO + (255,), 9, 'm'); base = cy + 190
    if linha:
        f = fonte('EBGaramond-MediumItalic.ttf', 50)
        for i, l in enumerate(quebrar(linha, f, W - 240)):
            d.text((W / 2, base + i * 62), l, font=f, fill=MARFIM + (255,), anchor='ma')
    if aviso:
        f = fonte('Inter-Regular.ttf', 27); ls = quebrar(aviso, f, W - 260)
        y = H - (330 if H > 1500 else 250) - 40 * len(ls)
        for i, l in enumerate(ls):
            d.text((W / 2, y + i * 40), l, font=f, fill=AZUL_CLARO + (255,), anchor='ma')
    _rodape(d, W, H - (260 if H > 1500 else 150))
    return im


def moldura_tribuna(W, H, kicker, titulo, vy, vh, abertura=False):
    """Fundo do corte de sustentacao oral (4:5): navy, Ponto, kicker, titulo em uma ideia so,
    janela do video e rodape. Com abertura=True, desenha a cartela de 2 s sem a janela."""
    im = gradiente(W, H); d = ImageDraw.Draw(im)
    losango(d, W // 2, 92, 10, AZUL_CLARO + (255,))
    fk = fonte('Inter-SemiBold.ttf', 20)
    espacado(d, (W / 2, 122), kicker.upper(), fk, AZUL_CLARO + (255,), 6, 'm')
    if abertura:
        f = fonte('EBGaramond-Medium.ttf', 78); ls = quebrar(titulo, f, W - 220)
        y = H / 2 - len(ls) * 45
        for i, l in enumerate(ls):
            d.text((W / 2, y + i * 90), l, font=f, fill=MARFIM + (255,), anchor='ma')
        d.line([(W / 2 - 60, y + len(ls) * 90 + 26), (W / 2 + 60, y + len(ls) * 90 + 26)], fill=OURO + (255,), width=3)
    else:
        f = fonte('EBGaramond-Medium.ttf', 54); ls = quebrar(titulo, f, W - 180)[:2]
        y = vy - 44 - 64 * len(ls)
        for i, l in enumerate(ls):
            d.text((W / 2, y + i * 64), l, font=f, fill=MARFIM + (255,), anchor='ma')
        d.rectangle([0, vy - 3, W, vy + vh + 3], fill=OURO + (255,))
        d.rectangle([0, vy, W, vy + vh], fill=(0, 0, 0, 255))
    _rodape(d, W, H - 150)
    return im


if __name__ == '__main__':
    import sys
    pasta = sys.argv[1] if len(sys.argv) > 1 else '.'
    gancho(1080, 1920, 'Seu recurso foi admitido|no tribunal de origem.|*E agora?*')[0].save(os.path.join(pasta, 'amostra_gancho.png'))
    rotulo(1080, 1920, 'Súmula 7 do STJ').save(os.path.join(pasta, 'amostra_rotulo.png'))
    cartela_final(1080, 1920).save(os.path.join(pasta, 'amostra_cartela.png'))
    moldura_tribuna(1080, 1350, 'Tribuna · Processo Civil', 'O fundamento autônomo que o recurso não atacou', 390, 608).save(os.path.join(pasta, 'amostra_tribuna.png'))
    print('amostras em', pasta)
