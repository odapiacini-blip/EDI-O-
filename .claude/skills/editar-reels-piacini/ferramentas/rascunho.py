#!/usr/bin/env python3
"""Primeiro rascunho de projeto a partir de UMA gravacao: tira as pausas, alterna plano medio e close
entre as frases, escreve o gancho com a primeira frase e ja reparte a legenda.

Uso: python3 ferramentas/rascunho.py video.mp4 [projeto.json]
Precisa do <video>_fala.json (rode transcrever.py antes). O resultado e ponto de partida:
tomada repetida, frase errada e enquadramento sao decididos por quem edita, olhando a folha de quadros.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legendar

PAUSA, ANTES, DEPOIS, TROCA_MIN = 0.45, 0.06, 0.12, 4.0


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    v = os.path.abspath(sys.argv[1]); nome = os.path.splitext(os.path.basename(v))[0]
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(v), nome + '.json')
    ws = [w for w in legendar.palavras_do_clipe(v) if w['word'].strip()]
    if not ws: sys.exit('a transcricao nao tem palavras: confira o audio do clipe')
    gl = legendar.glossario()
    blocos, atual = [], [ws[0]]
    for a, b in zip(ws, ws[1:]):
        if b['start'] - a['end'] >= PAUSA: blocos.append(atual); atual = []
        atual.append(b)
    blocos.append(atual)
    segs, plano, desde = [], 'medio', 0.0
    for i, bl in enumerate(blocos):
        ini = max(bl[0]['start'] - ANTES, blocos[i - 1][-1]['end'] + 0.02 if i else 0)
        fim = bl[-1]['end'] + DEPOIS
        if i + 1 < len(blocos): fim = min(fim, blocos[i + 1][0]['start'] - 0.02)
        if i and blocos[i - 1][-1]['word'].strip()[-1:] in '.?!' and desde >= TROCA_MIN:
            plano = 'close' if plano == 'medio' else 'medio'; desde = 0.0
        desde += fim - ini
        segs.append({'clipe': 'a', 'ini': round(ini, 2), 'fim': round(fim, 2), 'plano': plano,
                     '_fala': legendar.corrige(' '.join(w['word'].strip() for w in bl), gl),
                     'legendas': legendar.cartelas(bl, gl)})
    # gancho: a primeira frase, ate 3,5 s
    prim = []
    for w in ws:
        prim.append(w)
        if w['word'].strip()[-1:] in '.?!' or w['end'] - ws[0]['start'] > 3.5: break
    g_txt = legendar.corrige(' '.join(w['word'].strip() for w in prim), gl)
    g_ate = round(prim[-1]['end'] - segs[0]['ini'] + 0.25, 2)
    P = {'_sobre': f'Rascunho automatico de {nome}. Revise cortes, planos, gancho e o texto de cada cartela.',
         'formato': 'reel', 'saida': nome + '_editado.mp4', 'pasta_midia': os.path.dirname(v), 'alvo_lufs': -13.4,
         'clipes': {'a': {'arquivo': os.path.basename(v), 'ganho_db': 0}},
         'planos': {'medio': {'zoom': 1.0, 'centro_x': 0.5, 'topo_y': 0.0}, 'close': {'zoom': 1.3, 'centro_x': 0.5, 'topo_y': 0.06}},
         'gancho': {'texto': g_txt, 'ate': g_ate, 'posicao': 'peito'},
         'segmentos': segs,
         'cartela_final': {'duracao': 2.5},
         'legenda_post': ''}
    json.dump(P, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tot = sum(s['fim'] - s['ini'] for s in segs)
    print(f"{len(segs)} trechos, {tot:.1f} s de fala (bruto: {ws[-1]['end']:.1f} s) -> {saida}\n")
    vistos = {}
    for i, s in enumerate(segs):
        chave = ' '.join(re.sub(r'[^\wÀ-ú ]', '', s['_fala'].lower()).split()[:4])
        rep = f"   <- comeca igual ao trecho {vistos[chave] + 1}: tomada repetida? fique com a melhor" if chave in vistos and len(chave.split()) >= 3 else ''
        vistos.setdefault(chave, i)
        print(f"{i+1:2d}. {s['ini']:6.2f}-{s['fim']:6.2f} [{s['plano']:5s}] {s['_fala']}{rep}")
    print(f"\ngancho: \"{g_txt}\" (ate {g_ate} s). Quebre as linhas com | e confira contra o roteiro aprovado.")


if __name__ == '__main__':
    main()
