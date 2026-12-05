#!/usr/bin/env python3
"""Transcreve a fala com o tempo de cada palavra e lista as pausas.

Uso: python3 ferramentas/transcrever.py video.mp4 [modelo]     (modelo padrao: small; medium erra menos termo juridico)
Gera <video>_fala.json ao lado do video. Usa o faster-whisper quando esta instalado
(e o caso do computador do escritorio); senao, o openai-whisper.
O vocabulario juridico de recursos/glossario.json entra como dica para a transcricao.
A transcricao erra termo tecnico e numero de dispositivo: os tempos servem, o texto e conferido a mao.
"""
import json, os, subprocess, sys, tempfile, warnings
warnings.filterwarnings('ignore')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2: sys.exit(__doc__)
v = sys.argv[1]; modelo = sys.argv[2] if len(sys.argv) > 2 else 'small'
dica = json.load(open(os.path.join(RAIZ, 'recursos', 'glossario.json'), encoding='utf-8')).get('vocabulario', '')
wav = os.path.join(tempfile.mkdtemp(), 'a.wav')
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', v, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
segs = []
try:
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device='cpu', compute_type='int8')
    it, _ = m.transcribe(wav, language='pt', word_timestamps=True, initial_prompt=dica, vad_filter=False)
    for s in it:
        segs.append({'start': s.start, 'end': s.end, 'text': s.text,
                     'words': [{'word': w.word, 'start': w.start, 'end': w.end} for w in (s.words or [])]})
    motor = 'faster-whisper'
except Exception as e:                                           # nao instalado, ou o modelo nao pode ser baixado daqui
    import whisper
    r = whisper.load_model(modelo).transcribe(wav, language='pt', word_timestamps=True, fp16=False, initial_prompt=dica)
    segs = [{'start': s['start'], 'end': s['end'], 'text': s['text'],
             'words': [{'word': w['word'], 'start': w['start'], 'end': w['end']} for w in s.get('words', [])]} for s in r['segments']]
    motor = 'openai-whisper'
saida = os.path.splitext(v)[0] + '_fala.json'
json.dump({'motor': motor, 'modelo': modelo, 'segments': segs}, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
ant = None
for s in segs:
    if ant is not None and s['start'] - ant >= 0.6: print(f"        ... pausa de {s['start'] - ant:.1f} s")
    print(f"{s['start']:6.2f}-{s['end']:6.2f} {s['text'].strip()}"); ant = s['end']
print(f"\n{motor}/{modelo}: {sum(len(s['words']) for s in segs)} palavras -> {saida}")
