# Diretrizes de edição dos Reels da Piacini

Versão 1, de 05/12/2026. Origem de cada regra, entre colchetes:

- **[R]** Roteiro Instagram de retomada do @piaciniadvocacia (dezembro de 2026), seções 2, 3 e 8.
- **[C]** Regras de vídeo já fixadas pelo escritório na skill `conteudo-piacini` (seções 3, 11, 17 e 19).
- **[P]** Proposta desta versão, ainda sem vídeo real aprovado. Vale até o advogado decidir outra coisa.

Onde [R] e [C] divergem, vale [R], que é mais recente e foi escrito para esta conta. As divergências estão listadas na seção 8.

## Sumário
1. Padrão fixo
2. Texto na tela
3. Montagem e enquadramento
4. Som
5. Conformidade (Provimento 205/2021)
6. Corte de sustentação oral
7. Checklist antes de entregar
8. Divergências resolvidas e pontos em aberto
9. Decisões e recusas (registro)

## 1. Padrão fixo

1. **Formato.** 1080×1920, 30 quadros por segundo, cor normal (não HDR), sem trilha. [R]
2. **Duração.** 45 a 60 s no reel de roteiro; 30 s em "um erro por reel" e "bastidor"; 45 s em "pergunta de colega". Piso de 45 s para tema técnico; o critério é a matéria. [R][C]
3. **Primeiro quadro completo.** Rosto visível e gancho já escrito. Sem vinheta, sem tela de abertura, sem logotipo, sem apresentação pessoal: o problema entra nos três primeiros segundos. [R][C]
4. **Legenda queimada do começo ao fim.** Boa parte do público assiste sem som. [R]
5. **Zona segura.** Nada de texto nos 220 px do topo, nos 290 px da base nem na faixa de 130 px à direita onde ficam os botões. A base da legenda fica a 300 px do fim do quadro. [C] O `conferir.py` desenha essas faixas sobre o vídeo.
6. **Marca só no fim.** Cartela final de 2,5 s com o navy da casa, o Ponto Piacini, o logotipo, o aviso informativo e `piacini.adv.br`. [C]
7. **Só imagem real.** Fotos e vídeos do escritório, da equipe ou de Brasília. Nenhuma imagem gerada como se fosse fotografia de tribunal. Sem encenação de tribunal. [R]
8. **Revisão antes de publicar.** Toda peça passa por revisão técnica e de conformidade; publica-se só o que foi aprovado, e qualquer mudança pede nova aprovação. [R]

## 2. Texto na tela

Paleta: navy em gradiente (#002569, #001A4D, #001238), marfim #F7F5EF, ouro #CFAD63, azul-claro #93A3C8. Duas fontes: EB Garamond para título editorial e Inter para todo o resto. [C]

- **A. Gancho.** A primeira frase do roteiro, escrita, desde o primeiro quadro até o fim da frase falada (cerca de 3 s, nunca mais de 4,5 s). [R] Placa navy com fio de ouro à esquerda, EB Garamond marfim, na altura do peito, à esquerda; a última linha pode sair em itálico e ouro quando for a pergunta ou a virada da frase. Sai com esmaecimento curto. [P] Enquanto o gancho está na tela, a legenda dessa frase não aparece, para não escrever a mesma coisa duas vezes. [P]
- **B. Legenda.** Inter em negrito, branca, contorno preto de 2,6 px e sombra. No máximo 5 palavras por cartela, duas linhas de até 30 caracteres, troca a cada 1 a 1,5 s; um vídeo de 60 s rende de 40 a 60 cartelas. Mesma posição em todos os planos. Proibido: palavra saltitante, realce colorido palavra a palavra, caixa alta, emoji. [C] Cartela não termina em artigo ou preposição e não deixa palavra sozinha na segunda linha. [P]
- **C. A legenda escreve o termo técnico certo.** "REsp", "AREsp", "prequestionamento", "Súmula 7", "art. 1.025 do CPC", "STJ", "TRF1". A fala não muda; a grafia é a do escritório. Correções recorrentes ficam em `recursos/glossario.json`. [C]
- **D. Rótulo técnico.** Etiqueta pequena, navy, em caixa alta com o Ponto Piacini em ouro, acima da legenda, à esquerda. Entra quando a fala cita um dispositivo, uma súmula ou uma etapa ("SÚMULA 7 DO STJ", "ART. 1.030, § 2º, DO CPC", "EXAME DE ADMISSIBILIDADE") e fica de 2,5 a 4 s. Um por vez, no máximo um a cada 8 a 10 s. Texto de até 30 caracteres, conferido contra o roteiro. [P] É a "camada de texto na tela" que o escritório pediu como antídoto ao vídeo parado. [C]
- **E. Nada mais.** Sem emoji, sem seta, sem ícone, sem barra de progresso, sem contagem, sem moldura decorativa. Um elemento de texto por vez além da legenda. [R][P]
- **F. Cartela final.** Sem chamada de venda. O aviso é "Conteúdo informativo. Não substitui a análise do caso concreto." Uma linha opcional em itálico pode remeter ao guia do link da bio ou ao próximo post, se o roteiro previr. [R]

## 3. Montagem e enquadramento

- **G. Um take, dois planos.** Gravação em 4K vertical; o plano médio (quadro inteiro) e o close (aproximação de cerca de 1,3 vez, com os olhos no terço de cima) saem da mesma gravação. [C]
- **H. O plano muda quando a ideia muda.** Troca seca entre médio e close na virada de frase ou de bloco do roteiro, nunca no meio da frase. Nenhum plano parado por mais de cerca de 10 s; nenhuma troca com menos de 3 s. [P]
- **I. Sem efeito.** Corte seco sempre. Sem transição animada, sem tremor, sem zoom rápido. A aproximação lenta e contínua (até 4%) existe, mas fica desligada por padrão e só entra em fala longa sem corte. [C][P]
- **J. Cortes limpos.** Sai respiro, tropeço, tomada repetida e pausa longa. Corte sem comer sílaba: começar um instante antes da palavra e terminar um instante depois. A pausa de ênfase antes de uma conclusão pode ficar. [P]
- **K. A fala não é reescrita na edição.** Não se emenda meia frase de uma tomada com meia de outra para "consertar" conteúdo jurídico. Se a fala divergiu do roteiro em número, prazo ou dispositivo, avise e peça regravação. [P]
- **L. Final.** O vídeo de fala termina logo depois da última palavra e corta para a cartela. Nunca encerrar em queda; o fecho aponta ação ou remete ao post seguinte, como está no roteiro. [C]
- **M. Imagem de apoio.** Só material próprio: fachada, mesa de trabalho, Brasília, tela do sistema do tribunal sem dado de cliente. Entra em corte seco, sobre a palavra que ilustra, por 1,5 a 4 s. Nunca documento de cliente, nunca sessão, servidor ou magistrado. [R]
- **N. Retoque.** Nada de borrar, apagar ou "limpar" imagem quadro a quadro. Problema de gravação se resolve com enquadramento ou regravação. [P]

## 4. Som

- **O. Só voz.** Sem música em tendência e sem música nenhuma embutida. Sem efeito sonoro. [R]
- **P. Voz limpa e nivelada.** Perto de −14 LUFS, redução leve de ruído, faixa contínua, sem subir e descer o volume a cada emenda. [P]
- **Q. Você não ouve.** Tudo o que se sabe do som é medida. Alguém do escritório assiste com som antes de publicar. [P]

## 5. Conformidade (Provimento 205/2021)

Vale para fala, gancho, rótulo, legenda, cartela, capa e legenda do post. O `conferir.py` aponta os casos óbvios; a decisão é do advogado.

1. Caráter informativo, discreto e sóbrio. Sem mercantilização. [R]
2. **Sem promessa de resultado.** Nada de "garanta a admissão", "aumente suas chances", percentual de êxito. [R]
3. **Sem placar.** Nada de "ganhamos" ou "vitória". O valor exibido é o método. Checar capa, título, legenda do post e fala, os quatro. [C]
4. **Sem caso identificável.** Sem nome de parte, número de processo de cliente, valor ou data que identifique. Exemplo é hipotético e dito como exemplo. [R]
5. **Sem captação direta.** Nada de "entre em contato", "contrate", "agende". A chamada admitida é informativa: salvar, acessar o guia pelo link da bio, acompanhar a série. [R]
6. **Sem acesso privilegiado.** Presença em Brasília é método e acompanhamento processual; nunca sugerir influência sobre julgador. [R]
7. **Sem expor terceiros.** Não filmar sessões, servidores, magistrados nem documentos. [R]
8. **Sem aconselhamento para caso concreto;** a legenda do post fecha com o aviso informativo. [R]
9. **Legenda do post:** a do roteiro aprovado, com no máximo um emoji e de três a cinco hashtags de nicho no fim. [R]
10. **Sem autopromoção por currículo** ("há doze anos atuo no STJ") e sem comparação com outros escritórios. [C]

## 6. Corte de sustentação oral

Formato próprio: 1080×1350 (4:5), a gravação da sessão centralizada na moldura navy, sem recortar para vertical; título de uma linha com o ponto técnico; legenda obrigatória abaixo; cartela de abertura de 2 s com o tema e cartela final. Duração de 45 a 75 s, um argumento só. [C]

Travas eliminatórias. Sem a confirmação expressa do advogado em cada uma, não edite:

- caso **encerrado**, nunca pendente;
- **nenhuma identificação**: sem número, parte ou resultado; se a legenda da sessão aparecer na imagem, o trecho é descartado ou coberto pela moldura;
- **autorização escrita do cliente** se houver qualquer chance de reidentificação;
- **magistrado não é exposto**: sem nome, sem a fala do julgador, sem o colegiado em destaque; o corte é da fala do advogado;
- **nada de placar**, inclusive na capa e no título;
- condições de uso do canal que transmitiu a sessão verificadas.

Trecho bom: o advogado respondendo a questionamento ou enfrentando o óbice, compreensível fora do contexto. Descartar leitura de peça, áudio irrecuperável e fala que dependa do que o relator disse antes. Até dois por mês, nunca em semanas seguidas. [C]

## 7. Checklist antes de entregar

- Rosto e gancho no primeiro quadro; gancho igual ao roteiro; sai até 4,5 s.
- Legenda do começo ao fim, até 5 palavras, na mesma posição, fora das faixas vermelhas da imagem de zona segura.
- Cada termo técnico, número de súmula e de artigo da legenda e dos rótulos conferido contra o roteiro.
- Planos alternando na virada de ideia; nenhum com mais de 10 s.
- Nada sobre o rosto; nada além de um elemento de texto por vez.
- Voz entre −15 e −13 LUFS; sem música e sem efeito.
- Termina na última palavra e corta para a cartela final.
- Apontamentos de conformidade lidos e resolvidos ou levados ao advogado.
- Legenda do post copiada do roteiro aprovado.
- Relato do que não foi possível verificar e lista do que o advogado precisa conferir.

## 8. Divergências resolvidas e pontos em aberto

| Ponto | Roteiro de dezembro [R] | conteudo-piacini [C] | O que vale aqui |
|---|---|---|---|
| Pessoa do discurso | "nós" | primeira do singular (perfil pessoal no LinkedIn) | "nós": a conta é a do escritório. A edição não muda a fala; serve para conferir texto de tela |
| Hashtags na legenda | 3 a 5 | 5 a 8 no Instagram | 3 a 5 |
| Duração | 45 a 60 s | piso de 45 s, sem teto | 45 a 60 s, salvo roteiro que diga outra coisa |
| Onde queimar a legenda | não diz | Clipchamp, a partir do .SRT | Esta skill monta e queima direto, com as mesmas medidas |
| Tema do vídeo | etapa do recurso, em abstrato | ancorado em caso real em curso | Decisão de roteiro, fora da edição. Avise se o roteiro não disser |

Em aberto, para decidir no primeiro vídeo real: posição do gancho (peito ou acima da cabeça), tamanho da legenda, uso do rótulo técnico, duração da cartela final, e o logotipo em alta para a cartela.

## 9. Decisões e recusas (registro)

Ainda vazio. A cada versão recusada ou aprovada, anote aqui a tentativa, a reação nas palavras de quem decidiu, a data e a regra que nasceu. É este registro que evita repetir erro.
