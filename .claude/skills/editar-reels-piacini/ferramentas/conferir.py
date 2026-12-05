#!/usr/bin/env python3
"""Conferencia antes de entregar: quadros, zona segura, volume, cadencia da legenda e travas de texto.

Uso: python3 ferramentas/conferir.py video_final.mp4 [projeto.json]
Gera <nome>_conferencia.jpg (um quadro a cada 2 s + os 3 ultimos) e <nome>_zona.jpg (tres quadros com as
faixas que o Instagram cobre marcadas em vermelho). Com o projeto, le todo texto que vai a publico
(gancho, rotulos, legendas, legenda do post) e aponta o que fere o padrao da casa e o Provimento 205/2021.
Os avisos sao para uma pessoa decidir: o programa nao aprova nem reprova conteudo juridico.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw
if len(sys.argv) < 2: sys.exit(__doc__)
v = sys.argv[1]; nome = os.path.splitext(v)[0]
def sh(c): return subprocess.run(c, capture_output=True, text=True)
def quadro(t, larg=270):
    o = f"{nome}_tmp_{int(t*1000)}.png"
    for recuo in (0, 0.1, 0.2, 0.4, 0.8):
        sh(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{max(t - recuo, 0):.3f}', '-i', v, '-frames:v', '1', '-vf', f'scale={larg}:-1', o])
        if os.path.exists(o): break
    else:
        sys.exit(f'nao consegui tirar o quadro de {t:.2f} s')
    im = Image.open(o).convert('RGB'); os.remove(o); return im

p = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer', '-of', 'json', v]).stdout)
d = float(p['format']['duration']); vs = next(s for s in p['streams'] if s['codec_type'] == 'video')
e = sh(['ffmpeg', '-hide_banner', '-i', v, '-af', 'loudnorm=print_format=summary', '-vn', '-f', 'null', '-']).stderr
lu = re.search(r'Input Integrated:\s+(-?[0-9.]+)', e); pk = re.search(r'Input True Peak:\s+([-+]?[0-9.]+)', e)
print(f"{vs['width']}x{vs['height']}  {vs['r_frame_rate']} qps  {d:.2f} s  |  volume {lu.group(1) if lu else '?'} LUFS (alvo -15 a -13)  |  pico {pk.group(1) if pk else '?'} dB")
avisos = []
if (vs['width'], vs['height']) not in ((1080, 1920), (1080, 1350)): avisos.append('tamanho fora do padrao (1080x1920 no reel, 1080x1350 na tribuna)')
if lu and not -15.5 <= float(lu.group(1)) <= -12.5: avisos.append('volume fora da faixa de -15 a -13 LUFS')
if vs.get('color_transfer') in ('arib-std-b67', 'smpte2084'): avisos.append('o arquivo final esta em HDR; tem de sair em cor normal')

ts = [x for x in [i * 2.0 + 0.5 for i in range(int(d // 2) + 1)] if x < d - 0.3] + [d - 0.30, d - 0.15, d - 0.04]
fr = [quadro(t) for t in ts]; col = 8; lin = (len(fr) + col - 1) // col; h = fr[0].height
S = Image.new('RGB', (270 * col, h * lin), 'black')
for i, im in enumerate(fr): S.paste(im, (270 * (i % col), h * (i // col)))
S.save(nome + '_conferencia.jpg', quality=85); print('quadros:', nome + '_conferencia.jpg  (os 3 ultimos sao o fim do video)')

if vs['height'] == 1920:                                      # o que a tela do Instagram cobre num reel
    zs = []
    for t in (1.0, d * 0.4, d * 0.75):
        im = quadro(t, 540).convert('RGBA'); k = im.width / 1080
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        dr.rectangle([0, 0, im.width, 220 * k], fill=(255, 0, 0, 70))                       # topo: titulo e camera
        dr.rectangle([0, im.height - 290 * k, im.width, im.height], fill=(255, 0, 0, 70))   # base: nome, legenda do post, audio
        dr.rectangle([im.width - 130 * k, im.height - 900 * k, im.width, im.height - 290 * k], fill=(255, 0, 0, 70))  # botoes
        dr.rectangle([0, 285 * k, im.width - 1, 1635 * k], outline=(255, 220, 0, 255), width=2)  # recorte 4:5 da grade
        zs.append(Image.alpha_composite(im, ov).convert('RGB'))
    Z = Image.new('RGB', (540 * 3 + 20, zs[0].height), 'white')
    for i, im in enumerate(zs): Z.paste(im, (i * 550, 0))
    Z.save(nome + '_zona.jpg', quality=88); print('zona segura:', nome + '_zona.jpg  (vermelho: coberto pelo Instagram; amarelo: o que aparece na grade do perfil)')

if len(sys.argv) > 2:
    P = json.load(open(sys.argv[2], encoding='utf-8'))
    tela = []                                                 # (onde, texto) de tudo o que aparece escrito
    if P.get('gancho'): tela.append(('gancho', P['gancho']['texto'].replace('|', ' ').replace('*', '')))
    if P.get('tribuna'): tela += [('titulo da tribuna', P['tribuna'].get('titulo', '')), ('kicker', P['tribuna'].get('kicker', ''))]
    legs = []
    for i, s in enumerate(P['segmentos']):
        for a, b, t in s.get('rotulos', []): tela.append((f'rotulo do trecho {i+1}', t))
        if not s.get('sem_legenda'):
            for a, b, t in s.get('legendas', []): tela.append((f'legenda {a:.1f} s', t)); legs.append((a, b, t))
    post = P.get('legenda_post', '') or ''
    REGRAS = [
        (r'\b(ganhamos|vencemos|vit[oó]ria|derrotamos|conquistamos)\b', 'placar: resultado nao se anuncia (Prov. 205/2021)'),
        (r'\b(garant\w+|100 ?%|\d+ ?% de (êxito|sucesso|chance)|taxa de (êxito|sucesso)|aumente suas chances|resultado certo)\b', 'promessa de resultado'),
        (r'\b(entre em contato|fale conosco|contrate|agende (sua|uma)|consulta gratuita|chame no (whats|direct)|whatsapp|or[cç]amento)\b', 'captacao direta'),
        (r'\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b', 'numero de processo no padrao CNJ: caso identificavel?'),
        (r'[—–]', 'travessao ou meia-risca: trocar por virgula ou dois-pontos'),
        (r'[\U0001F300-\U0001FAFF☀-➿]', 'emoji em texto de tela'),
        (r'\b(melhor(es)? advogad\w+|n[uú]mero 1|l[ií]der(es)? em|refer[eê]ncia em|especialistas? em)\b', 'autopromocao: autoridade se demonstra, nao se declara'),
        (r'\b(acesso (direto|privilegiado)|influ[eê]ncia|amigo do (ministro|relator)|tr[aâ]nsito (livre|no gabinete))\b', 'sugere acesso privilegiado a julgador'),
    ]
    COLOQ = r'\b(pra|pro|pras|pros|t[aá]|n[eé]|t[oô]|a gente)\b'
    n = 0
    for onde, t in tela + [('legenda do post', post)]:
        for rx, motivo in REGRAS:
            if onde == 'legenda do post' and 'emoji' in motivo: continue
            m = re.search(rx, t, re.I)
            if m: print(f"  ! {onde}: \"{m.group(0)}\" -> {motivo}"); n += 1
    col = sorted({m.group(0).lower() for _, t in tela for m in re.finditer(COLOQ, t, re.I)})
    if col: print(f"  ! fala coloquial na legenda ({', '.join(col)}): o padrao da casa pede registro tecnico; decidir se regrava ou se a legenda acompanha a fala"); n += 1
    if legs:
        pal = [len(t.split()) for _, _, t in legs]; dur = [b - a for a, b, _ in legs]
        fala = sum(s['fim'] - s['ini'] for s in P['segmentos'])
        print(f"legenda: {len(legs)} cartelas em {fala:.0f} s de fala ({len(legs)/fala*60:.0f} por minuto; alvo 40 a 60), media de {sum(dur)/len(dur):.2f} s, ate {max(pal)} palavras")
        if max(pal) > 5: avisos.append(f'{sum(1 for x in pal if x > 5)} cartela(s) com mais de 5 palavras')
        if max(dur) > 2.2: avisos.append(f'cartela parada por {max(dur):.1f} s (alvo: 1 a 1,5 s)')
    if P.get('formato', 'reel') == 'reel':
        if not P.get('gancho'): avisos.append('sem gancho escrito: o roteiro pede a frase tambem em texto nos 3 primeiros segundos')
        elif P['gancho'].get('ate', 3) > 4.5: avisos.append('gancho na tela por mais de 4,5 s')
    if post:
        hs = re.findall(r'#\w+', post)
        if not 3 <= len(hs) <= 5: avisos.append(f'legenda do post com {len(hs)} hashtags (padrao: 3 a 5, de nicho, no fim)')
        if 'informativo' not in post.lower(): avisos.append('legenda do post sem o aviso "Conteúdo informativo"')
        if len(re.findall(r'[\U0001F300-\U0001FAFF☀-➿]', post)) > 1: avisos.append('legenda do post com mais de um emoji')
    else:
        avisos.append('projeto sem "legenda_post": copie a legenda aprovada do roteiro')
    print(f"travas de texto: {n} apontamento(s)" if n else 'travas de texto: nada apontado (isto nao substitui a revisao do advogado)')
for a in avisos: print('  ! ' + a)
print('Olhe as imagens: texto sobre o rosto, legenda dentro do vermelho, palavra sozinha na segunda linha, corte no meio de gesto, quadro final.')
