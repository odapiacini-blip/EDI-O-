#!/usr/bin/env python3
"""Monta um video da Piacini a partir de um arquivo de projeto (JSON).

Uso: python3 ferramentas/montar.py projetos/meu-video.json [--trabalho pasta]

Dois formatos:
  "reel"    1080x1920: fala para a camera, com gancho escrito, legenda, rotulos e cartela final.
  "tribuna" 1080x1350: corte de sustentacao oral dentro da moldura navy da casa.
O formato do arquivo esta em referencias/projeto.md; o modelo, em projetos/modelo-reel.json.
"""
import json, os, re, subprocess, sys, hashlib, itertools, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = os.path.join(RAIZ, 'recursos', 'fontes')
FPS = 30
PLANOS_PADRAO = {'medio': {'zoom': 1.0, 'centro_x': 0.5, 'topo_y': 0.0},
                 'close': {'zoom': 1.3, 'centro_x': 0.5, 'topo_y': 0.06}}


def ffp(p):
    """Caminho para usar dentro de um filtro do ffmpeg, valido tambem no Windows."""
    try:
        r = os.path.relpath(p)
    except ValueError:
        r = os.path.abspath(p)
    return "'" + r.replace('\\', '/').replace(':', '\\:') + "'"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg falhou:\n' + r.stderr[-2000:])


def sonda(arq):
    if not os.path.isfile(arq):
        sys.exit(f'nao achei o clipe: {arq}')
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=codec_type,width,height,color_transfer:stream_side_data=rotation', '-of', 'json', arq],
                       capture_output=True, text=True)
    ss = json.loads(r.stdout)['streams']
    s = next(x for x in ss if x['codec_type'] == 'video')
    w, h = s['width'], s['height']; rot = 0
    for sd in s.get('side_data_list', []):
        rot = abs(int(sd.get('rotation', 0)))
    if rot in (90, 270): w, h = h, w
    return w, h, s.get('color_transfer') in ('arib-std-b67', 'smpte2084'), any(x['codec_type'] == 'audio' for x in ss)


def cadeia_cor(hdr):
    """HDR (iPhone com Video HDR ligado) -> cor normal. Conversao generica: confira o rosto no resultado."""
    if not hdr:
        return ''
    return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")


def quebra(txt, n=30):
    """Ate duas linhas de tamanho parecido, sem palavra sozinha embaixo."""
    ws = txt.split()
    if len(txt) <= n or len(ws) < 2:
        return txt
    k = min(math.ceil(len(txt) / n), len(ws)); melhor = None
    for cortes in itertools.combinations(range(1, len(ws)), k - 1):
        ps, i = [], 0
        for c in list(cortes) + [len(ws)]:
            ps.append(' '.join(ws[i:c])); i = c
        m = max(map(len, ps)); nota = max(0, m - n) * 100 + (m - min(map(len, ps))) + m * 0.01
        if melhor is None or nota < melhor[0]:
            melhor = (nota, ps)
    return '\\N'.join(melhor[1])


def ts(x):
    return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proj_arq = sys.argv[1]
    P = json.load(open(proj_arq, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(proj_arq))
    midia = os.path.join(base, P.get('pasta_midia', '.'))
    nome = os.path.splitext(os.path.basename(proj_arq))[0]
    trab = sys.argv[sys.argv.index('--trabalho') + 1] if '--trabalho' in sys.argv else os.path.join(base, '_trabalho_' + nome)
    os.makedirs(trab, exist_ok=True)
    caminho = lambda a: a if os.path.isabs(a) else os.path.join(midia, a)

    tribuna = P.get('formato', 'reel') == 'tribuna'
    W, H = (1080, 1350) if tribuna else (1080, 1920)
    VW, VH, VY = (1080, 608, 390) if tribuna else (W, H, 0)      # janela do video dentro do quadro
    planos = dict(PLANOS_PADRAO, **P.get('planos', {}))

    clipes = {k: dict(v, arq=caminho(v['arquivo'])) for k, v in P['clipes'].items()}
    for c in clipes.values():
        c['w'], c['h'], c['hdr'], c['som'] = sonda(c['arq'])
        if c['hdr']:
            print(f"aviso: {os.path.basename(c['arq'])} esta em HDR; a cor foi convertida de forma generica. Confira o rosto.")

    ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', str(FPS),
           '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2']
    arqs, leg, rot = [], [], []
    t = 0.0
    for i, s in enumerate(P['segmentos']):
        c = clipes[s['clipe']]; ini, fim = s['ini'], s['fim']; d = fim - ini; n = round(d * FPS)
        e = s.get('enquadramento') or planos[s.get('plano', 'medio')]
        z = e.get('zoom', 1.0)
        # maior recorte na proporcao da janela que cabe no clipe, dividido pelo zoom
        bw = min(c['w'], c['h'] * VW / VH); bh = bw * VH / VW
        w = int(bw / z) // 2 * 2; h = int(bh / z) // 2 * 2
        x = int(max(0, min(c['w'] - w, e.get('centro_x', 0.5) * c['w'] - w / 2))) // 2 * 2
        y = int(max(0, min(c['h'] - h, e.get('topo_y', 0) * c['h']))) // 2 * 2
        vf = f"fps={FPS},crop={w}:{h}:{x}:{y}," + cadeia_cor(c['hdr'])
        zc = s.get('zoom_continuo')
        if zc:                                                        # aproximacao lenta e suavizada; use pouco (ate 0.04)
            p = zc['quanto']; fy = zc.get('foco_y', 0.3)
            expr = f"1+{p}*(3*pow(on/{n},2)-2*pow(on/{n},3))"
            vf += f"scale={VW*2}:{VH*2}:flags=lanczos,zoompan=z='{expr}':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*{fy}':d=1:s={VW}x{VH}:fps={FPS}"
        else:
            vf += f"scale={VW}:{VH}:flags=lanczos"
        vf += ",setsar=1,format=yuv420p"
        g = 'volume=0' if s.get('mudo') else f"volume={c.get('ganho_db', 0)}dB"
        af = f"aresample=48000,aformat=channel_layouts=stereo,{g},afade=t=in:d=0.03,afade=t=out:st={max(d-0.04,0):.3f}:d=0.04"
        chave = hashlib.md5(json.dumps([c['arq'], os.path.getmtime(c['arq']), ini, fim, vf, af]).encode()).hexdigest()[:12]
        out = os.path.join(trab, f"s{i:02d}_{chave}.mov")
        pronto = os.path.exists(out) and os.path.getsize(out) > 50000
        print(f"trecho {i+1}/{len(P['segmentos'])}" + (' (ja pronto)' if pronto else ''), flush=True)
        if not pronto:
            ent = ['-ss', str(ini), '-i', c['arq']]
            if c['som']:
                mapa = ['-map', '0:v:0', '-map', '0:a:0']
            else:
                ent += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']; mapa = ['-map', '0:v:0', '-map', '1:a:0']
            run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-threads', '4'] + ent + mapa +
                ['-t', f'{d:.3f}', '-vf', vf, '-af', af] + ENC + [out])
        arqs.append(out)
        if not s.get('sem_legenda'):
            for a, b, txt in s.get('legendas', []):
                a2, b2 = max(a, ini), min(b, fim)
                if b2 > a2: leg.append((t + a2 - ini, t + b2 - ini, txt))
        for a, b, txt in s.get('rotulos', []):
            rot.append((t + max(a, ini) - ini, t + min(b, fim) - ini, txt))
        t += d
    fala = t

    # ---- cartelas (imagem parada com silencio), antes e depois da fala
    def cartela(img, dur, nome_arq):
        png = os.path.join(trab, nome_arq + '.png'); img.convert('RGB').save(png)
        out = os.path.join(trab, nome_arq + f'_{dur}.mov')
        run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-loop', '1', '-t', str(dur), '-i', png,
             '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo',
             '-vf', f"fps={FPS},scale={W}:{H},setsar=1,format=yuv420p,fade=t=in:d=0.25"] + ENC + [out])
        return out

    desloc = 0.0
    antes, depois = [], []
    tb = P.get('tribuna', {})
    if tribuna and tb.get('abertura', 2) > 0:
        desloc = float(tb.get('abertura', 2))
        antes.append(cartela(arte.moldura_tribuna(W, H, tb.get('kicker', 'Tribuna'), tb.get('titulo', ''), VY, VH, abertura=True), desloc, 'cartela_abertura'))
    cf = P.get('cartela_final', {})
    dfim = float(cf.get('duracao', 2.5)) if cf is not False else 0
    if dfim > 0:
        kw = {'linha': cf.get('linha')}
        if 'aviso' in cf: kw['aviso'] = cf['aviso']
        depois.append(cartela(arte.cartela_final(W, H, **kw), dfim, 'cartela_final'))
    total = desloc + fala + dfim

    # ---- legenda queimada: Inter branca, contorno preto, sombra, base a 300 px do fim do quadro
    est = P.get('estilo', {})
    tam = est.get('legenda_tamanho', 64 if not tribuna else 50)
    ybase = H - est.get('legenda_base_px', 300) if not tribuna else VY + VH + 70
    an = 2 if not tribuna else 8
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,Inter,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,2.6,1.5,{an},90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    gan = P.get('gancho') if not tribuna else None
    g_ate = float(gan.get('ate', 3.0)) if gan else 0
    if P.get('com_legenda', True):
        for a, b, txt in leg:
            if gan and not gan.get('com_legenda') and a < g_ate - 0.05:      # a frase do gancho ja esta escrita na placa
                if b <= g_ate + 0.3: continue
                a = g_ate
            ass += f"Dialogue: 0,{ts(a + desloc)},{ts(b + desloc)},Leg,,0,0,0,,{{\\an{an}\\pos({W//2},{ybase})}}{quebra(txt)}\n"
    assf = os.path.join(trab, 'texto.ass'); open(assf, 'w', encoding='utf-8').write(ass)

    # ---- montagem final
    todos = antes + arqs + depois
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
    fc = []; k = 0
    if tribuna:                                                       # fala dentro da moldura; cartelas em quadro cheio
        mold = os.path.join(trab, 'moldura.png')
        arte.moldura_tribuna(W, H, tb.get('kicker', 'Tribuna'), tb.get('titulo', ''), VY, VH).convert('RGB').save(mold)
        for f in arqs: cmd += ['-i', f]
        n = len(arqs); k = n
        fc.append(''.join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vf][af]")
        cmd += ['-loop', '1', '-framerate', str(FPS), '-t', f'{fala:.3f}', '-i', mold]
        fc.append(f"[{k}:v]format=yuv420p,setsar=1[bg];[bg][vf]overlay=0:{VY}:shortest=1[vm]"); k += 1
        partes = []
        for j, f in enumerate(antes):
            cmd += ['-i', f]; partes.append(f"[{k}:v][{k}:a]"); k += 1
        partes.append('[vm][af]')
        for j, f in enumerate(depois):
            cmd += ['-i', f]; partes.append(f"[{k}:v][{k}:a]"); k += 1
        fc.append(''.join(partes) + f"concat=n={len(partes)}:v=1:a=1[vc][ac]")
    else:
        for f in todos: cmd += ['-i', f]
        n = len(todos); k = n
        fc.append(''.join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    v = 'vc'

    def camada(img, a, b, nome_arq, fade_in=0.0, fade_out=0.25):
        nonlocal v, k
        png = os.path.join(trab, nome_arq + '.png'); img.save(png)
        dur = b - a
        cmd.extend(['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', png])
        f = f"[{k}:v]format=rgba"
        if fade_in: f += f",fade=t=in:st=0:d={fade_in}:alpha=1"
        if fade_out: f += f",fade=t=out:st={max(dur - fade_out, 0):.3f}:d={fade_out}:alpha=1"
        f += f",setpts=PTS+{a + desloc:.3f}/TB[c{k}]"
        fc.append(f); fc.append(f"[{v}][c{k}]overlay=0:0:eof_action=pass[v{k}]"); v = f'v{k}'; k += 1

    if gan:                                                           # presente desde o primeiro quadro
        camada(arte.gancho(W, H, gan['texto'], gan.get('posicao', 'peito'))[0], 0, min(g_ate, fala), 'gancho')
    for j, (a, b, txt) in enumerate(rot):
        camada(arte.rotulo(W, H, txt, y_base=(H - est.get('legenda_base_px', 300) - 2 * tam - 60) if not tribuna else VY + VH - 24),
               a, b, f'rotulo_{j:02d}', fade_in=0.15, fade_out=0.15)
    fc.append(f"[{v}]ass={ffp(assf)}:fontsdir={ffp(FONTES)},trim=0:{total:.3f},fade=t=out:st={total-0.2:.3f}:d=0.2[vout]")
    mix = ['[ac]']
    for j, x in enumerate(P.get('sons', [])):                        # voz gravada a parte (lapela, gravador)
        cmd += ['-ss', str(x.get('ini', 0))] + (['-t', str(x['dur'])] if 'dur' in x else []) + ['-i', caminho(x['arquivo'])]
        ms = int((x.get('t', 0) + desloc) * 1000)
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={x.get('ganho_db', 0)}dB,adelay={ms}|{ms}[sx{j}]"); mix.append(f'[sx{j}]'); k += 1
    if len(mix) > 1:
        fc.append(''.join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[am]"); a = 'am'
    else:
        a = 'ac'
    fc.append(f"[{a}]highpass=f=80,afftdn=nr=8:nf=-45,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
              f"loudnorm=I={P.get('alvo_lufs', -13.4)}:TP=-1.5:LRA=9,aresample=48000[aout]")
    saida = os.path.join(base, P['saida'])
    print('montagem final...', flush=True)
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
            '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida]
    run(cmd)
    ncart = len([1 for l in leg])
    print(f"pronto: {saida}  ({total:.2f} s; fala {fala:.2f} s; {ncart} cartelas de legenda)")


if __name__ == '__main__':
    main()
