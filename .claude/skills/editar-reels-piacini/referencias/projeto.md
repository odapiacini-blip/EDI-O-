# Arquivo de projeto

`ferramentas/montar.py` lê um JSON e gera o vídeo. Modelos: `projetos/modelo-reel.json` e `projetos/modelo-tribuna.json`. O `rascunho.py` escreve um primeiro projeto a partir de uma gravação.

## Campos gerais

| Campo | O que é |
|---|---|
| `formato` | `reel` (1080×1920, padrão) ou `tribuna` (1080×1350, corte de sustentação na moldura) |
| `saida` | Nome do arquivo final, ao lado do projeto |
| `pasta_midia` | Onde estão os clipes: caminho absoluto ou relativo à pasta do projeto |
| `clipes` | Apelido de cada clipe: `{"arquivo": "...", "ganho_db": 1.5}`. O ganho iguala o volume entre clipes |
| `planos` | Enquadramentos com nome, para usar em vários trechos. Padrão: `medio` (quadro inteiro) e `close` (zoom 1,3) |
| `gancho` | `{"texto": "linha 1|linha 2|*linha em itálico*", "ate": 3.2, "posicao": "peito"}`. `ate` é o segundo em que sai. `posicao`: `peito` ou `topo` |
| `com_legenda` | `false` desliga a legenda (não recomendado) |
| `cartela_final` | `{"duracao": 2.5, "linha": "O guia completo está no link da bio.", "aviso": "..."}`. `linha` é opcional. `false` tira a cartela |
| `tribuna` | Só no formato tribuna: `{"kicker": "Tribuna · Processo Civil", "titulo": "...", "abertura": 2}` |
| `sons` | Voz gravada à parte: `{"arquivo", "t" (quando entra no vídeo), "ini", "dur", "ganho_db"}` |
| `alvo_lufs` | Alvo do nivelador de volume. Use −13,4 para a medida final ficar perto de −14 |
| `estilo` | Ajustes finos: `legenda_tamanho` (padrão 64), `legenda_base_px` (padrão 300) |
| `legenda_post` | A legenda do post, copiada do roteiro aprovado. Não entra no vídeo; serve para a conferência |

## Cada item de `segmentos` (na ordem final)

| Campo | O que é |
|---|---|
| `clipe`, `ini`, `fim` | De qual clipe e de quando a quando, em segundos do clipe original |
| `plano` | Nome de um plano de `planos`: `medio` ou `close` |
| `enquadramento` | Em vez de `plano`, um recorte só deste trecho: `{"zoom": 1.4, "centro_x": 0.5, "topo_y": 0.1}`. `centro_x` e `topo_y` são frações do quadro original: onde fica o centro na horizontal e onde começa o topo do recorte |
| `legendas` | Lista de `[ini, fim, "texto"]`, em tempo do clipe original. O `legendar.py` preenche; você corrige o texto |
| `rotulos` | Lista de `[ini, fim, "Súmula 7 do STJ"]`, em tempo do clipe original. Sai em caixa alta |
| `sem_legenda` | `true` num trecho sem fala |
| `mudo` | `true` quando o som do trecho vem de `sons` (narração) |
| `zoom_continuo` | `{"quanto": 0.03, "foco_y": 0.3}`. Aproximação lenta. Desligada por padrão; use só em fala longa sem corte |
| `_fala` | Anotação do rascunho com o que é dito no trecho. Não entra no vídeo |

## Como escolher os números

- **Cortes:** use as pausas de `analisar.py` e os tempos por palavra da transcrição. Comece 0,05 s antes da palavra e termine 0,1 s depois. O `rascunho.py` já faz isso para cada bloco de fala separado por pausa de 0,45 s ou mais.
- **Close:** olhe a folha de quadros. Com a pessoa enquadrada da cintura para cima, `zoom` de 1,25 a 1,35 e `topo_y` de 0,04 a 0,10 deixam os olhos no terço de cima. Ajuste `centro_x` se ela não estiver no centro. Defina uma vez em `planos` e reutilize.
- **Gravação deitada (16:9) num reel:** o programa recorta o centro na vertical; mova com `centro_x`. Perde-se muita imagem: prefira regravar em pé.
- **Gancho:** de duas a três linhas de até 24 caracteres. `ate` é o fim da frase falada mais um quarto de segundo.
- **Rótulo:** entra quando a palavra é dita e fica de 2,5 a 4 s, sem atravessar troca de plano.

## Onde ficam os arquivos

O projeto fica em qualquer pasta, fora da skill. O vídeo e a pasta de trabalho `_trabalho_<nome>` nascem ao lado do JSON. O programa guarda os trechos já renderizados: mudar só texto, gancho ou rótulo refaz apenas a montagem final. Um vídeo de 85 s levou cerca de 2 minutos e meio no teste.
