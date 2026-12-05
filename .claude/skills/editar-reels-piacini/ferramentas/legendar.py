#!/usr/bin/env python3
"""Reparte a fala em cartelas de legenda no padrao da casa e grava no projeto.

Uso: python3 ferramentas/legendar.py projeto.json [--manter]
Le o <clipe>_fala.json de cada clipe (gerado pelo transcrever.py) e preenche "legendas" em cada trecho.
Padrao: no maximo 5 palavras por cartela, duas linhas de ate 30 caracteres, troca a cada 1 a 1,5 s,
quebra em pontuacao, sem cartela terminando em preposicao ou artigo, sem buraco dentro da mesma frase.
Com --manter, os trechos que ja tem legenda (corrigida a mao) nao sao tocados.
Depois de rodar, LEIA as cartelas impressas e corrija o texto no projeto: a transcricao erra termo tecnico.
"""
import json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_PAL, MAX_LINHA, MAX_DUR, MIN_DUR, FOLGA = 5, 30, 1.6, 0.45, 0.35
SOLTAS = {'a', 'o', 'as', 'os', 'um', 'uma', 'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na', 'nos', 'nas', 'e', 'ou',
          'que', 'para', 'por', 'com', 'ao', 'aos', 'à', 'às', 'se', 'é', 'como', 'pelo', 'pela', 'sem', 'nem', 'mas', 'art.'}


def glossario():
    g = json.load(open(os.path.join(RAIZ, 'recursos', 'glossario.json'), encoding='utf-8'))
    return [(re.compile(k, re.I), v) for k, v in g.get('correcoes', {}).items()]


def corrige(txt, gl):
    for rx, v in gl:
        txt = rx.sub(v, txt)
    return txt


def cabe(palavras):
    """Cabe em duas linhas de ate 30 caracteres?"""
    txt = ' '.join(palavras)
    if len(txt) <= MAX_LINHA: return True
    return any(len(' '.join(palavras[:i])) <= MAX_LINHA and len(' '.join(palavras[i:])) <= MAX_LINHA for i in range(1, len(palavras)))


def cartelas(words, gl=None):
    """words: [{'word','start','end'}] em ordem. Devolve [[ini, fim, texto], ...] em tempo do clipe."""
    ws = [dict(w, word=w['word'].strip()) for w in words if w['word'].strip()]
    grupos, atual = [], []
    for i, w in enumerate(ws):
        if atual:
            ant = atual[-1]; pal = [x['word'] for x in atual]
            fecha = (ant['word'][-1] in '.?!' or len(atual) >= MAX_PAL or not cabe(pal + [w['word']])
                     or w['start'] - ant['end'] > FOLGA
                     or (ant['word'][-1] in ',;:' and len(atual) >= 2)
                     or (w['end'] - atual[0]['start'] > MAX_DUR and len(atual) >= 2))
            if fecha:
                # nao deixar artigo ou preposicao pendurado no fim da cartela
                if (len(atual) >= 3 and ant['word'].lower() in SOLTAS and w['start'] - ant['end'] <= FOLGA
                        and ant['word'][-1] not in '.?!,;:'):
                    grupos.append(atual[:-1]); atual = [ant]
                else:
                    grupos.append(atual); atual = []
        atual.append(w)
    if atual: grupos.append(atual)
    out = []
    for j, g in enumerate(grupos):
        ini = g[0]['start']; fim = g[-1]['end'] + 0.12
        if j + 1 < len(grupos):
            prox = grupos[j + 1][0]['start']
            fim = prox if prox - g[-1]['end'] <= FOLGA else min(fim, prox)
        fim = max(fim, ini + MIN_DUR) if j + 1 == len(grupos) else max(fim, min(ini + MIN_DUR, grupos[j + 1][0]['start']))
        txt = ' '.join(x['word'] for x in g).rstrip(',;:')
        if gl: txt = corrige(txt, gl)
        out.append([round(ini, 2), round(fim, 2), txt])
    return out


def palavras_do_clipe(arq):
    f = os.path.splitext(arq)[0] + '_fala.json'
    if not os.path.isfile(f):
        sys.exit(f'falta a transcricao {f}: rode ferramentas/transcrever.py no clipe')
    out = []
    for s in json.load(open(f, encoding='utf-8'))['segments']:
        for w in s['words']:
            t = w['word'].strip()
            if out and (t.startswith('-') or t.startswith("'")):      # "bem" + "-estar": a transcricao parte palavra composta
                out[-1] = dict(out[-1], word=out[-1]['word'].rstrip() + t, end=w['end'])
            else:
                out.append(dict(w))
    return out


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    arq = sys.argv[1]; manter = '--manter' in sys.argv
    P = json.load(open(arq, encoding='utf-8')); base = os.path.dirname(os.path.abspath(arq))
    midia = os.path.join(base, P.get('pasta_midia', '.')); gl = glossario(); cache = {}
    n = 0; durs = []
    for s in P['segmentos']:
        if manter and s.get('legendas'): continue
        c = P['clipes'][s['clipe']]['arquivo']; c = c if os.path.isabs(c) else os.path.join(midia, c)
        if c not in cache: cache[c] = palavras_do_clipe(c)
        dentro = [w for w in cache[c] if w['start'] >= s['ini'] - 0.05 and w['end'] <= s['fim'] + 0.05]
        s['legendas'] = cartelas(dentro, gl)
        for a, b, t in s['legendas']:
            print(f"{a:7.2f}-{b:7.2f}  {t}"); n += 1; durs.append(b - a)
    json.dump(P, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if durs:
        print(f"\n{n} cartelas; media de {sum(durs)/len(durs):.2f} s cada (alvo: 1 a 1,5 s); a mais longa, {max(durs):.2f} s")
    print('Agora leia as cartelas acima e corrija no projeto o que a transcricao errou (termo tecnico, numero de artigo, nome).')


if __name__ == '__main__':
    main()
