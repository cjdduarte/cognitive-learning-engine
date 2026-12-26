# Cognitive Learning Engine

Skill para agentes de IA que estuda um curso em vídeo ou um livro técnico e escreve um guia detalhado, que você lê para entender e uma IA segue para construir o que ele ensina. Depois, o agente segue o guia, confere o seu projeto e tira dúvidas, citando a fonte.

**Versão beta.** As instruções estão em português; o estudo é escrito na língua em que você fala com o agente.

## O que ela faz

![Fluxo da skill: você traz um curso em vídeo ou livro e o seu objetivo; para cada aula, ela estuda, registra, confere com outro agente e corrige; o resultado é uma base de conhecimento e um guia numa página só, conferido contra a fonte, que você lê para aprender e o agente usa para implementar, validar e tirar dúvidas.](docs/fluxo.svg)

1. **Estuda** uma aula ou capítulo por vez e registra conceitos, métodos, código, contradições e lacunas, com o tempo do vídeo ou a seção do livro.
2. **Confere** cada aula com um subagente que lê só os registros e a fonte, e procura erros e omissões.
3. **Gera o guia** (`estudo/guia.html`): uma página só, em linguagem simples, com a explicação, os passos na ordem de execução, o código (se a fonte ensina programa) e uma verificação em cada passo, testada por um agente que só tem a página e conferida contra a fonte. O estudo termina aqui.
4. **Responde dúvidas** e **valida uma implementação** contra o que a fonte ensina.
5. **Só se você pedir**, testa uma ideia que a fonte não prova ou constrói algo a partir do guia pronto.

O estudo fica todo em `estudo/`, dentro da pasta do curso, num repositório git próprio. Só o que você mandar construir vai para a pasta do seu projeto.

## Instalar

Com [Node.js](https://nodejs.org) 22.20 ou mais novo:

```sh
npx skills add cjdduarte/cognitive-learning-engine -g
```

O instalador pergunta para qual agente. Para escolher direto no comando:

| Agente | Acrescente | Onde ele lê a skill |
|---|---|---|
| Claude Code | `-a claude-code` | `~/.claude/skills/` |
| Codex | `-a codex` | `~/.agents/skills/` |
| omp | `-a codex` (o omp não está na lista, mas lê a mesma pasta) | `~/.agents/skills/` |

Sem `-g`, a skill fica só no projeto atual. Depois de instalar, abra uma sessão nova do agente.

```sh
npx skills update cognitive-learning-engine -g   # atualizar
npx skills remove cognitive-learning-engine -g   # remover
```

Para estudar, a skill também usa estas ferramentas, sem nenhum pacote Python a instalar:

| Para | Precisa de |
|---|---|
| Sempre | `git` (com `user.name` e `user.email`), `python3`, `sha256sum` |
| Vídeo | `ffmpeg` |
| PDF | `pdfinfo`, `pdftotext` e `pdftoppm` (pacote Poppler); `tesseract` só para livro escaneado |
| EPUB | `unzip` |
| Ver o guia antes de entregar (opcional) | Um navegador que o agente consiga abrir |

No Windows, use o [WSL2](https://learn.microsoft.com/pt-br/windows/wsl/install), com o agente, a skill e estas ferramentas instalados dentro dele. Ainda não foi testado.

## Usar

Crie uma pasta por curso ou assunto, com os vídeos e suas legendas (`.srt` ou `.vtt`) ou o livro (`.pdf` ou `.epub`). Vídeo sem legenda não entra no estudo. Abra o agente nessa pasta e peça:

> Use a skill cognitive-learning-engine. Meu objetivo é [o que você quer construir ou resolver]. Estude só as 2 primeiras aulas que ajudem nisso, uma por vez, e pare sem gerar o guia.

Confira o resultado e o consumo. Se gostar, abra uma sessão nova na mesma pasta e peça:

> Use a skill cognitive-learning-engine e continue o estudo. Estude todas as aulas que ajudem no meu objetivo, uma por vez, até não restar pendente, e depois gere o guia.

Se o estudo terminar sem você ter pedido o guia, a skill diz o custo e pergunta se quer gerá-lo. O guia é um arquivo HTML: abra no navegador ou entregue a outra IA.

Um guia feito numa versão anterior (`guia.md` ou `guia.html`) continua valendo. Para refazê-lo pelas regras novas, peça "gere o guia": a skill diz o custo e só refaz se você aceitar.

Outros pedidos: "continue o estudo", "gere o guia", "o que o curso diz sobre X?", "valide este projeto contra o curso", "aplique ao projeto `<caminho>`", "teste a ideia X", "construa Y a partir do guia".

Em vídeo, o agente não assiste ao arquivo inteiro: lê a legenda e tira do vídeo até 20 imagens por aula, com o `ffmpeg`. Você não precisa exportar nada. Se já tiver imagens exportadas, a skill também as usa, no formato `Aula 1/frame_001_0090.00s.jpg` (o segundo do vídeo vem no fim do nome).

## Quem conversa com quem

Os subagentes não falam entre si: o agente do seu chat chama cada um, entrega só o material necessário e recebe o resultado. Assim, quem confere trabalha sem ver a conversa de quem escreveu. Esse isolamento é uma instrução da skill, não um bloqueio técnico.

![Conversa entre os agentes: você fala com o agente principal, o único que grava no estudo. Em cada aula e, no fim, no guia, ele chama o conferente; no guia, chama antes um leitor. No autoteste, opcional, chama gerador, filtro, respondedor e juiz. Ao aplicar o estudo a um projeto, chama o refutador. Nenhum subagente fala com outro, e no máximo dois trabalham ao mesmo tempo.](docs/agentes.svg)

## Limites

- **Consumo:** cada aula usa de um a quatro subagentes, no máximo dois ao mesmo tempo. O guia usa em geral mais três (um leitor, que testa se ele basta sozinho, e duas conferências), até cinco se aparecer erro grave, e é longo: num curso grande, escrevê-lo e conferi-lo é a etapa que mais consome de uma vez. Num curso longo, comece por poucas aulas.
- **Agente:** desenvolvida e usada no omp, com um subagente chamado `task`. Não foi testada em outros agentes; sem subagentes, ela pede que você abra as conferências.
- **Modelo:** a skill não fixa nenhum. Quem estuda é o modelo do seu chat; o dos subagentes depende do seu agente (no Claude Code e no Codex, em geral, é o mesmo do chat). Escolha modelos que enxerguem imagens. Se puder, use no conferente um modelo diferente do chat (para fixá-lo sem mudar o `task`, crie no seu agente um subagente chamado `conferente-estudo` com esse modelo): se for o mesmo, a skill avisa e pergunta antes de conferir. O modelo de cada conferência fica anotado em `estudo/reasoning/reviews.md`, e a skill avisa se o seu agente trocar de modelo sozinho.
- **Testado nesta versão:** um estudo de livros em EPUB, do início ao guia. O guia em página única foi gerado e conferido em dois cursos em vídeo já estudados, de 84 e 88 aulas, e num estudo de três livros já convertidos para texto. O leitor e as conferências extras rodaram uma vez, ao refazer o guia do curso de 84 aulas; o grau de cada falha foi ajustado depois disso. A quarta conferência e a separação das contas de conferência ainda não rodaram num estudo real. PDF ainda não foi testado nesta.
- **Conferência não é garantia:** o que mudou depois dela fica marcado `não conferido`.
- **FragmentAI**, citado nas instruções, é um conversor de EPUB do autor, ainda não publicado. Você não precisa dele: a skill lê o EPUB direto.

## Direitos autorais

Use só material a que você tem acesso legal. A pasta `estudo/` contém trechos e código da fonte: não a publique sem permissão do autor.

## Para quem for modificar a skill

Quem só usa a skill pode pular esta parte. Se você alterou algum arquivo de `scripts/`, rode os testes na raiz do repositório para ver se nada quebrou:

```sh
for t in scripts/test_*.py; do python3 "$t"; done
```

O comando roda os quatro testes, um depois do outro. Cada um que passa mostra `ok`; se algum falhar, aparece o erro. Eles testam só os scripts, sem chamar nenhuma IA.

## Licença

[MIT](LICENSE)
