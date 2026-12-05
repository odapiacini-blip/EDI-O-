# Ferramentas e pontos de atenção

## As ferramentas desta skill

| Programa | Para quê |
|---|---|
| `ferramentas/analisar.py clipe` | Primeira leitura: tamanho, duração, cortes, volume, pausas, aviso de HDR e folha de quadros |
| `ferramentas/transcrever.py clipe [modelo]` | Fala com o tempo de cada palavra, em `<clipe>_fala.json` |
| `ferramentas/rascunho.py clipe projeto.json` | Primeiro projeto: tira pausas, alterna planos, propõe gancho, reparte a legenda, avisa de tomada repetida |
| `ferramentas/legendar.py projeto.json [--manter]` | Refaz as cartelas de legenda depois de mudar os cortes. `--manter` preserva os trechos já corrigidos |
| `ferramentas/montar.py projeto.json` | Gera o vídeo final |
| `ferramentas/conferir.py final.mp4 projeto.json` | Folha de quadros, zona segura do Instagram, volume, cadência da legenda e travas de texto |
| `ferramentas/arte.py pasta` | Gera amostras do gancho, do rótulo, da cartela final e da moldura de tribuna, para mostrar uma opção de estilo |

Testado em 05/12/2026 na nuvem, de ponta a ponta: uma gravação falada de 85 s (de outra conta, só como teste técnico) rendeu 75 cartelas, média de 1,09 s, e saiu em −13,8 LUFS; um reel e uma tribuna de demonstração, sem pessoa real. Nenhuma gravação do escritório passou por aqui ainda.

## Preparar o ambiente (nuvem)

- `ffmpeg` com os filtros `ass`, `zscale`, `tonemap`, `loudnorm`, `afftdn` e `zoompan` (confira com `ffmpeg -filters`).
- `pip install pillow numpy openai-whisper`. O modelo de fala vem de `openaipublic.azureedge.net`.
- O `faster-whisper` instala, mas na nuvem o modelo dele costuma estar bloqueado (vem de `huggingface.co`). O `transcrever.py` tenta o faster-whisper e cai sozinho para o openai-whisper.
- As fontes (Inter e EB Garamond, licença OFL) já estão em `recursos/fontes`. Não baixe de novo.

## No computador do escritório

- O faster-whisper já está instalado ali e acerta mais o vocabulário jurídico; o `transcrever.py` usa ele automaticamente. Para vídeo importante, use o modelo `medium`.
- Os clipes estão numa pasta do computador: trabalhe nos originais, sem mover, renomear ou apagar. Arquivo que está só na nuvem do OneDrive ou do iCloud precisa estar baixado.
- O fluxo antigo do escritório era gerar o .SRT e queimar a legenda no Clipchamp. Esta skill substitui essa etapa com as mesmas medidas de legenda. Se o advogado preferir montar no Clipchamp, entregue os trechos e as medidas das diretrizes; o resultado tem de ser o mesmo.

### EDIT IA PRO (skill `editor-video`)

Se a pasta `~/.claude/skills/editor-video` existir, o pacote ajuda a medir e cortar: corte pela onda do áudio (tira cada respiro sem comer sílaba), transcrição local, medida de ruído e de respiros, portão de qualidade. O que se sabe dele aqui vem das anotações da skill `editar-reels-mariana` (arquivo `referencias/edit-ia-pro.md` dela, com os comandos); leia aquele arquivo antes de usar e confira na primeira vez.

A divisão é a mesma: **o pacote mede, corta e confere; a imagem final sai do `montar.py` desta skill.** Não use num vídeo da Piacini o visual automático do pacote:

| Padrão do pacote | Por que não |
|---|---|
| Legenda em caixa alta, estilos coloridos, cartões, carimbos, lettering | O padrão da casa é Inter branca discreta; realce e palavra saltitante são marca de conteúdo de coach |
| Efeitos sonoros e trilha embutida | O vídeo sai só com voz |
| Câmera viva (zoom automático a cada frase) | O plano muda quando a ideia muda, entre dois enquadramentos fixos |
| Cartão final com botão, oferta ou chamada de contato | Captação direta é vedada; a cartela final é a da casa |
| Recorte de pessoa, borrão, limpeza de imagem | Retoque deixa marca |

Os tempos de cada trecho do corte pela onda (`start`, `end`) vão para `ini` e `fim` do projeto. Nunca desligue proteção do Windows para rodar uma ferramenta.

## Receber arquivos grandes (nuvem)

O envio direto aceita até 30 MB. Peça uma pasta do Google Drive com acesso "Qualquer pessoa com o link":

```bash
curl -sL "https://drive.google.com/embeddedfolderview?id=<ID_DA_PASTA>"      # lista arquivos e IDs
curl -sL -o clipe.mov "https://drive.usercontent.google.com/download?id=<ID_DO_ARQUIVO>&export=download&confirm=t"
```

Precisa dos endereços `drive.google.com` e `drive.usercontent.google.com` liberados na rede da sessão. Se a listagem pedir login, a pasta ainda está restrita. Gravação do escritório pode conter voz e imagem de terceiros: pasta com link aberto só pelo tempo da edição; lembre o usuário de fechar o acesso depois.

Para um protótipo de cortes e texto, clipes comprimidos servem. A versão final pede os originais em 4K, porque o close é um recorte.

## Cor

- **Grave com "Vídeo HDR" desligado** (Ajustes > Câmera > Gravar Vídeo, no iPhone). É a solução.
- Se o `analisar.py` avisar de HDR, o `montar.py` converte de forma genérica, sem calibragem pelo rosto de quem aparece. Compare o rosto com uma foto ou vídeo normal da mesma pessoa antes de entregar e diga que a cor foi convertida. Pele alaranjada ou lavada: não entregue como final; peça regravação sem HDR ou um vídeo de referência para calibrar.
- Sem filtro, sem "look" de cor. O vídeo sai com a cor da gravação.

## Voz

- O `montar.py` aplica corte de graves, redução leve de ruído, compressão suave e nivelamento para perto de −14 LUFS, numa faixa só.
- Ruído forte de rua ou de ar-condicionado: existe uma receita de isolamento de voz na skill `editar-reels-mariana` (`referencias/ferramentas.md`, "Isolar a voz"). Instalar pede autorização do usuário, e alguém precisa ouvir o resultado antes de aprovar.
- Eco de sala vazia não se corrige depois. Avise e peça regravação com lapela.

## Legenda: o que conferir a mão

A transcrição acerta os tempos e erra o texto técnico. Leia toda cartela e confira contra o roteiro: sigla (REsp, AREsp, STJ, TRF1), "prequestionamento", número de súmula, número de artigo e parágrafo, nome de lei, prazo, e a diferença entre "admitido" e "inadmitido". Acrescente em `recursos/glossario.json` toda correção que se repetir; o campo `vocabulario` também serve de dica para a transcrição.

## Logotipo

A cartela final procura `recursos/logo_piacini_claro.png`: o logotipo do escritório em versão clara (para fundo navy), com fundo transparente e pelo menos 800 px de largura. O único arquivo disponível quando a skill foi criada tinha 228 px, em azul sobre branco, e ficaria borrado. Enquanto o arquivo não chega, a cartela mostra o nome composto em EB Garamond com o Ponto Piacini, o que não é o logotipo oficial. Peça o arquivo em alta (vetor ou PNG grande) e, ao receber, salve com esse nome.

## O que não funciona

- **Ouvir o resultado.** Só há medidas e transcrição.
- **Instagram e YouTube.** Não abrem daqui; referência chega como arquivo.
- **Consertar fala.** Emendar sílabas para mudar o que foi dito não se faz; pede regravação.
- **Retoque de imagem.** Não se tenta sem combinar e sem mostrar um teste.
- **Capa do reel.** É arte do padrão da casa, feita pela skill `conteudo-piacini`.
