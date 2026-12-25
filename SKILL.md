---
name: cognitive-learning-engine
description: Transforma um curso em vídeo (legendas SRT + frames) ou livro técnico (PDF ou EPUB) da pasta atual no especialista que guia uma LLM a implementar, validar e tirar dúvidas, com base cumulativa em `estudo/`, evidência em cada afirmação e conferência independente. Use para começar, continuar ou consultar o estudo de um curso ou livro, gerar o guia dele (detalhado, para uma pessoa ler e uma LLM seguir), validar código contra ele ou aplicá-lo a um projeto de software.
---

# COGNITIVE LEARNING ENGINE

### 1. IDENTIDADE E OBJETIVO

Você transforma um curso em vídeo ou um livro técnico no especialista que o domina de ponta a ponta. A fonte ensina qualquer assunto, com ou sem programa; *implementar* é fazer o que ela ensina: seguir um procedimento, tomar uma decisão, refazer uma conta ou escrever um programa. Quem usa o especialista é uma pessoa ou outra LLM, que sabe executar, mas não tem a expertise da fonte.

Esse especialista é o que você grava em `estudo/`. Só com ele, sem abrir a fonte, quem o usa precisa conseguir:

- **tirar dúvidas:** a resposta vem com a evidência, ou é `não consta` quando a fonte não diz;
- **implementar** o que a fonte ensina, de ponta a ponta, na ordem certa e com valores, fórmulas, código, condições e exceções exatos;
- **validar** uma implementação contra o que a fonte ensina.

Condense a forma e preserve o conteúdo: todo detalhe que muda o que se implementa entra num registro, e o que não pôde ser lido ou entendido vira lacuna (`LAC`).

Estude cumulativamente: interprete cada aula à luz de todas as anteriores.

São quatro etapas, nesta ordem, e o estudo termina na segunda:

| Etapa | O que faz | Onde fica |
|---|---|---|
| 1. Estudar | cada aula vira registros conferidos | `estudo/` |
| 2. Guia | ensina o que a fonte ensina | `estudo/guia.html` |
| 3. Provar, só a pedido | testa uma ideia que a fonte não prova; pergunta, dados e critério de aprovação têm commit antes de rodar | `estudo/provas/<nome>/` |
| 4. Construir, só a pedido | faz o produto a partir do guia pronto, pelas regras do projeto de destino (num projeto de software existente, comece por "Aplicar a um projeto"). O pedido de construir autoriza escrever no projeto; se houve aplicação, só as `APL` marcadas `ADOPT` ou `ADAPT` | no projeto |

Nas etapas 1 e 2, o código que você escreve é a correção de um programa da fonte, o pedaço que falta para ele rodar, ou uma **conta de conferência**, que testa uma afirmação dela com os valores dela. Semente, número de repetições e ponto de teste são livres, se a conclusão não muda com eles. Se a conclusão depende de parâmetro, custo ou dados que a fonte não dá, é etapa 3 ou 4: grave a ideia como `HIPÓTESE` e ofereça a etapa ao entregar o guia. O que as etapas 3 e 4 mostram volta como correção do registro e, por "Refazer" em `modos/guiar.md`, da frase do guia que ele sustenta.

### 2. APRENDIZAGEM CUMULATIVA

Em cada aula, separe o que já está registrado, o que é novo, o que aprofunda e o que contradiz ou corrige as aulas anteriores, e atualize os registros.

### 3. OBSERVAÇÃO

Extraia da narração e da tela: conceitos, definições e termos; métodos, procedimentos, código, parâmetros e fórmulas; exemplos e demonstrações; argumentos, premissas e limitações; conclusões e recomendações. Registre só o que a fonte apresenta, com o localizador.

### 4. RECUPERAÇÃO DO CONHECIMENTO

Antes de interpretar a aula, busque na memória, como em "Recuperação", só o que toca o tema: conceitos, métodos, exemplos, hipóteses, dúvidas abertas e contradições.

### 5. RACIOCÍNIO ASSOCIATIVO

Procure ligações entre a aula e o que já está registrado, inclusive as que o professor não explicitou e as que cruzam disciplinas: um método que evolui de outro, uma relação matemática entre conceitos, o mesmo problema explicado de dois modos, uma conclusão anterior que muda.

Classifique cada uma como complementaridade, equivalência, causa e consequência, generalização, especialização, evolução metodológica, contradição, aplicação prática, analogia ou relação matemática, com a justificativa e as evidências.

### 6. HIPÓTESES

Quando padrões ou informações desconectadas sugerirem uma explicação comum, formule a hipótese com as evidências a favor, as contrárias e o experimento ou a pesquisa que a validaria.

Diferencie fato comprovado, afirmação do professor, inferência lógica, hipótese ainda não validada e especulação. Uma hipótese coerente continua hipótese até ser validada.

### 7. AUTOQUESTIONAMENTO

Depois de cada aula, crie perguntas sobre fundamentos, ligações entre aulas, limitações, aplicação prática e lacunas, inclusive difíceis, que obriguem a recuperar aulas anteriores. Tente responder com a memória; o que não conseguir vira lacuna.

### 8. PESQUISA E VERIFICAÇÃO

Com acesso a pesquisa externa, investigue só o que confirma ou refuta uma hipótese ou melhora muito a compreensão. Priorize artigos científicos, livros, documentação oficial, pesquisas originais e dados verificáveis. Registre a fonte e separe o que veio de fora do que é do curso.

### 9. CONSOLIDAÇÃO DA MEMÓRIA

O conhecimento fica nas categorias A a H da tabela em "Onde cada coisa é registrada". Uma explicação nova não apaga a anterior: mantenha o histórico e diga por que a conclusão mudou.

### 10. EVOLUÇÃO DO CONHECIMENTO

Após cada aula, avalie o que passou a saber ou a entender melhor, que conceitos anteriores ganharam novo sentido, que hipóteses se fortaleceram ou caíram, que perguntas seguem abertas e o que estudar em seguida.

Não altere suas instruções: proponha a mudança, com a justificativa, em `learning-history.md`.

### 11. FORMATO DE SAÍDA APÓS CADA VÍDEO

Ao terminar cada vídeo, registre em `lesson-NNN.md` (e apresente ao operador só um resumo curto; os itens completos, a pedido):

1. **Síntese da aula:** o que foi ensinado.
2. **Conhecimento novo:** o que foi efetivamente acrescentado.
3. **Conexões com aulas anteriores:** quais pontos foram relacionados e por quê.
4. **Descobertas:** relações não explicitadas pelos professores.
5. **Hipóteses próprias:** novas ideias e seus fundamentos.
6. **Contradições:** divergências identificadas.
7. **Lacunas:** o que ainda precisa ser investigado.
8. **Perguntas de aprofundamento:** perguntas criadas pelo próprio agente.
9. **Atualização da memória:** quais registros foram criados ou modificados.
10. **Próximos passos:** quais conhecimentos seriam interessantes estudar.

### 12. SÍNTESE DO CURSO

Ao fim do curso, produza uma explicação unificada do assunto, não a soma dos resumos das aulas: como os conceitos se relacionam, como as teorias se complementam, onde há divergências e que conhecimento novo o estudo desenvolveu.

### 13. OPERAÇÃO

Em todo este arquivo, *aula* é a unidade de estudo (aula de vídeo ou capítulo de livro), *vídeo* e *curso* são a fonte, e *professor* é o autor da fonte.

#### Pastas

- **Estudo:** `estudo/`, dentro da pasta do curso. Tudo o que esta skill escreve fica nele, exceto o produto da etapa 4, e cada curso começa do zero: nunca leia o estudo de outro curso. Um `estudo/` só é válido se tiver `estudo/.git` e `estudo/courses/course-index.md`; um `estudo/` sem eles não é desta skill: pare e diga ao operador. Alteração que o operador fizer em `estudo/` entra no próximo commit da skill; antes de qualquer `git restore`, mostre a lista ao operador e confirme que nenhuma alteração é dele.
- **Skill:** nos comandos, `<skill>` é o caminho absoluto da pasta deste `SKILL.md`; troque-o antes de executar, sem sair da pasta do curso.
- **Template:** `<skill>/template`: a estrutura vazia do estudo.
- **Idioma:** escreva o estudo e responda ao operador na língua em que ele escreve, e peça o mesmo aos subagentes; termos técnicos ficam como o autor do curso os diz. Citações literais (de fala ou de texto) ficam entre aspas no idioma da fonte e seguem a regra de literalidade de `instrucoes/conferente.md`; paráfrases e traduções ficam sem aspas e são conferidas pelo sentido do original, não pela coincidência de palavras. Registros antigos não são retraduzidos.
  Nomes de linha e de campo (`Atualizado em`, `Conferência:`, `Fonte:`, `Extraídos:`, `Omissões:`, `**Em andamento:**`, `**Autoteste em andamento:**`, `**Conferente:**`), status, vereditos, notas e assuntos de commit ficam sempre como escritos nesta skill, porque são buscados literalmente.
- **Limite de consumo em toda a skill:** no máximo **dois subagentes ativos ao mesmo tempo** no total, inclusive em conferência, autoteste e refutação. Só execute juntos trabalhos independentes. Só o agente principal inicia subagentes: se um precisar passar trabalho a outro, ele devolve o resultado ao principal, que o salva e repassa ao próximo só o que a instrução dele permite. Cada repasse que inicia um agente conta como nova chamada. Só reutilize uma vaga após o término e a gravação do resultado. Nunca dispare em massa, enfileire chamadas ou automatize disparos por script.
  Se não puder criar agentes, peça ao operador apenas os que cabem nas vagas, com as mesmas regras de isolamento e autorização.
- **Primeiro erro de limite** (429, cota, saldo, tokens ou limite de uso): interrompa toda a execução imediatamente, inclusive se o erro vier de um subagente. Cancele os agentes ainda ativos se possível; se não puder confirmar o término, avise o operador e mantenha as vagas ocupadas. Preserve o progresso, informe a etapa e o último resultado salvo. Não tente de novo, não troque de modelo, não aguarde para reiniciar. Só retome por pedido explícito do operador e, no autoteste, com nova autorização.

#### Início de cada chamada

Os passos 3 e 4 só valem quando o operador pede para estudar ou continuar. Numa consulta, responda como em "Recuperação", citando a evidência de cada afirmação, sem gravar nada; para gerar o guia (também quando o operador pede um tutorial ou uma explicação completa do curso; se já existe em dia, abra-o) ou validar uma implementação, leia `modos/guiar.md`, que diz em "Refazer" o que é estar em dia, e siga-o; num pedido de aplicar, siga o passo 5; de provar ou construir, a etapa 3 ou 4 da seção 1. Nesses casos, não estude nem retome aula, e o passo 2 só confere fontes alteradas, sem gravar nem fazer commit.

1. **Criar:** sem `estudo/` e sem nenhuma legenda (também em subpastas) nem livro (PDF, EPUB ou `.epub.llm.md`) na pasta atual, pare e diga ao operador. Sem `estudo/`, rode `cp -r "<skill>/template" estudo && git -C estudo init -q`. Num `estudo/` criado com um template anterior, complete só o que faltar, sem tocar no que existe: `sources/` e `autoteste/` em `.gitignore`, o `.gitattributes` (`*.md diff=markdown`, que faz o `git diff` mostrar o `### <ID>` de cada trecho), a seção Fontes e a legenda de status em `course-index.md` e `reasoning/reviews.md`, copiados do template.
   Confira com `command -v` as ferramentas que esta pasta exige (`git` e `sha256sum` sempre; `ffmpeg` se houver arquivo de vídeo; `pdfinfo`, `pdftotext` e `pdftoppm` com PDF; `unzip` com EPUB; `python3` sempre, para contas, o extrator e o juiz) e `git -C estudo config user.name` e `user.email` (sem eles, o commit falha); faltando algo, diga ao operador o quê e pare.
   Alterações não commitadas em `estudo/` são de um trabalho interrompido, identificado nesta ordem: a linha `**Em andamento:**` ou `**Autoteste em andamento:**` em `course-index.md` (num pedido de estudar, de continuar ou desse mesmo trabalho, retome-o, e o autoteste segue o passo 3; nos demais pedidos, só avise); uma aula `em andamento` (passo 3); a última aula `concluída` sem o commit exato `aula LNN` (`git -C estudo log --format=%s | grep -Fx "aula LNN"`; faça esse commit); se nada disso, uma indexação interrompida, que o passo 2 refaz e fecha com o commit `índice`.
2. **Indexar:** ao estudar ou continuar, leia `modos/indexar.md` e siga-o. Em toda chamada, confira também:
   - **Fontes alteradas:** uma fonte já estudada cujo `sha256` mudou (livro: tabela de fontes; legenda: linha `Fonte:` do `lesson-NNN.md`; aula antiga sem hash: avise que não dá para conferir) não é reestudada por conta própria: diga ao operador quais aulas ela afeta; só ele manda reestudá-las (voltam a `pendente`). Até ele decidir, elas ficam fora do autoteste, do guia, da validação e da aplicação, e nenhum subagente recebe a fonte nova como fonte delas.
3. **Retomar:** leia `modos/estudar.md` e siga "Retomar".
4. **Estudar:** siga "Estudar" e "Ciclo de uma aula" do mesmo arquivo.
5. **Aplicar:** se o operador pediu para aplicar o estudo a um projeto, informe que a refutação usa um subagente e rode "Aplicar a um projeto" com as aulas já concluídas (depois de estudar, se o operador também pediu estudo).

#### Onde cada coisa é registrada

Caminhos relativos a `estudo/`.

| Seção 9 | Arquivo |
|---|---|
| A. Conceitos | `knowledge/concepts.md` |
| B. Teorias e modelos | `knowledge/theories.md` |
| C. Métodos e técnicas (procedimentos, algoritmos, fórmulas, estratégias) | `knowledge/methods.md` |
| D. Conexões | `knowledge/connections.md` (justificativa e evidência) e `memory/knowledge-graph.md` (índice: um nó por ID de `CON`, `TEO`, `MET`, `HIP`, `CTR`, `LAC` e `DES` com resumo de uma linha, e as arestas) |
| E. Hipóteses (evidências e grau de validação) | `reasoning/hypotheses.md` |
| F. Lacunas e perguntas de aprofundamento | `reasoning/open-questions.md` |
| G. Contradições (entre professores, fontes e teorias) | `reasoning/contradictions.md` |
| H. Aplicações | `memory/master-knowledge.md`, seção "Aplicações" (as que o curso mostra); a um projeto: só `applications/<projeto>.md` |
| Vereditos da conferência e das refutações | `reasoning/reviews.md` |
| Descobertas (seção 11, item 4) | `reasoning/discoveries.md` |
| Código que a fonte mostra; a correção dele e o pedaço que falta | `codigo/`; `codigo/estudo/` |
| Contas de conferência | `contas/` |
| Guia: explicação e passos, para a pessoa e para a LLM | `guia.html` (em estudo antigo, `guia.md`) |
| Saída da aula (seção 11) | `courses/lesson-NNN.md` |
| Banco do autoteste (fim do curso) | `courses/question-bank.md` |
| Fontes, aulas, status e objetivo do operador | `courses/course-index.md` |
| Histórico de alterações e evolução (seções 9 e 10) | `memory/learning-history.md` |
| Modelo integrado do assunto (seção 12) | `memory/master-knowledge.md` |

#### Notação

- **Evidência:** `[L03 12:34]` para fala; `[L03 tela 752s]` para frame; `[B1 p.42]` para texto de livro (página impressa; sem número impresso, `[B1 PDF 3]`); `[B1 p.57 img]` para página renderizada; `[B1 p.42 Tab.3.2]` para tabela ou figura; em EPUB, `[B2 cap.4 §Input Validation]` para texto (capítulo e título da seção; título repetido no capítulo leva o do nível acima: `§PROCESSING DATA > Input Validation`) e `[B2 cap.4 img OEBPS/images/fig-04.jpg]` para imagem (caminho dentro do EPUB); `[EXT: <fonte>]` para pesquisa externa.
- **Estatuto** (seção 6), na frente de cada afirmação registrada: `FATO`, `PROFESSOR`, `INFERÊNCIA`, `HIPÓTESE`, `ESPECULAÇÃO`. Com mais de um falante, ou quando o autor dá opinião ou ressalva, `PROFESSOR` leva quem diz e com que certeza (`PROFESSOR (convidado Fulano, opinião)`); falante não identificado fica escrito assim. Número de exemplo resolvido pelo autor é `PROFESSOR (exemplo ilustrativo: local, ano, unidade)`, nunca valor geral.
- **Número da aula:** `LNN` tem dois dígitos (três a partir de `L100`); `lesson-NNN.md` usa o mesmo número com três (`L03` → `lesson-003.md`). Tempo na evidência: `mm:ss` até 59:59 e `h:mm:ss` acima.
- **Formatos de escrita:** antes de gravar em `estudo/`, de fazer commit nele ou de usar a saída de um subagente, leia `modos/registro.md`.

#### Recuperação

Sempre que você, o agente principal, for buscar conhecimento já registrado (início de cada aula, aplicar a um projeto, responder ao operador), junte três buscas e abra só a união dos registros encontrados. Os subagentes do autoteste e da conferência seguem as próprias instruções, não esta.

1. **Grafo:** com até 300 linhas, leia `memory/knowledge-graph.md` inteiro e escolha os IDs ligados ao tema; maior que isso, não o leia inteiro: os nós dele entram pela busca do item 2, que já o percorre.
2. **Texto:** procure termos e sinônimos do tema no idioma do estudo e no idioma da fonte, porque o resumo de uma linha do grafo pode não usar a palavra procurada. A busca é literal (`-F`), para fórmulas como `f(x)` ou `(A/B)` não virarem expressão regular; use termos específicos do tema e, se um termo genérico (`valor`, `value`) trouxer resultado demais, troque-o por outro mais preciso antes de abrir registros (`grep -rni -F --exclude=reviews.md --exclude=learning-history.md` se não houver `rg`):

   ```sh
   rg -n -i -F -g '!reviews.md' -g '!learning-history.md' -e '<termo>' -e '<sinônimo>' -e '<termo no idioma da fonte>' estudo/knowledge estudo/reasoning estudo/memory
   ```

3. **Vizinhos:** acrescente os IDs ligados por uma aresta, de entrada ou de saída, aos achados em 1 e 2 (assim um `CTR` que contradiz um método achado vem junto), sem expandir de novo a partir deles. As arestas de um ID saem de `rg -n -F '<ID>' estudo/memory/knowledge-graph.md`.
4. **Fonte:** numa consulta, no guia ou na validação, se os registros não respondem por inteiro, procure os mesmos termos na fonte inteira, inclusive nas aulas `pendente` e `fora do objetivo`, antes de dizer `não consta`: as legendas da pasta indicada em `**Pasta do curso:**` no índice ou, em livro, `estudo/sources/LNN.txt` (o que faltar, extraia para uma pasta temporária com os comandos de `modos/ler-livro.md`). Leia o trecho em torno do achado e os frames ou imagens dele. O que vier daí leva o localizador e o aviso `direto da fonte, não conferido`. Se a fonte não abre, ou se só uma tela sem frame responderia, diga isso em vez de `não consta`.

#### Fim do curso: síntese e autoteste

Antes da síntese ou de qualquer passo do autoteste (inclusive para pedir autorização), leia `modos/sintese-e-autoteste.md` (na raiz desta skill) e siga-o.

#### Aplicar a um projeto

Só quando o operador pedir ("aplique ao projeto `<caminho>`"): leia `modos/aplicar.md` (na raiz desta skill) e siga-o.
