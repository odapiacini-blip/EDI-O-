#!/usr/bin/env python3
"""Primeira leitura de um clipe: dados tecnicos, cortes, volume, pausas e folha de quadros.

Uso: python3 ferramentas/analisar.py video.mp4 [pasta_saida]
Gera <nome>_folha.jpg (um quadro por segundo, com o tempo marcado) e imprime o resumo.
"""
import json, os, re, subprocess, sys
v = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(v))
nome = os.path.splitext(os.path.basename(v))[0]
def sh(c): return subprocess.run(c, capture_output=True, text=True)
p = json.loads(sh(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', v]).stdout)
vs = next(s for s in p['streams'] if s['codec_type'] == 'video'); d = float(p['format']['duration'])
print(f"{nome}: {vs['width']}x{vs['height']}  {d:.1f} s  {vs.get('codec_name')}  cor={vs.get('color_transfer')}"
      + ("  <- HDR: a cor sera convertida; confira o rosto (referencias/ferramentas.md)" if vs.get('color_transfer') == 'arib-std-b67' else ''))
e = sh(['ffmpeg', '-hide_banner', '-i', v, '-vf', "select='gt(scene,0.25)',showinfo", '-an', '-f', 'null', '-']).stderr
cortes = re.findall(r'pts_time:([0-9.]+)', e); print(f"cortes detectados: {len(cortes)}  {' '.join(cortes[:40])}")
e = sh(['ffmpeg', '-hide_banner', '-i', v, '-af', 'loudnorm=print_format=summary', '-vn', '-f', 'null', '-']).stderr
m = re.search(r'Input Integrated:\s+(-?[0-9.]+)', e); print('volume:', m.group(1) if m else '?', 'LUFS (alvo: -14)')
e = sh(['ffmpeg', '-hide_banner', '-i', v, '-af', 'silencedetect=n=-34dB:d=0.4', '-vn', '-f', 'null', '-']).stderr
ini = re.findall(r'silence_start: ([0-9.]+)', e); fim = re.findall(r'silence_end: ([0-9.]+)', e)
print('pausas (inicio-fim):', ' '.join(f"{a}-{b}" for a, b in zip(ini, fim)))
fps = 1 if d >= 40 else 2; col = 10; lin = int(d * fps / col) + 1
folha = os.path.join(out, nome + '_folha.jpg')
sh(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', v, '-vf',
    f"fps={fps},scale=180:-1,drawtext=text='%{{pts\\:hms}}':x=2:y=2:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={col}x{lin}", '-frames:v', '1', folha])
print('folha de quadros:', folha)
