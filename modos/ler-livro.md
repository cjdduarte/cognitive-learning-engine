# Ler uma aula de livro (PDF ou EPUB)

Continuação do passo 2 do ciclo em `modos/estudar.md`: extrai o texto e as imagens da aula para `estudo/sources/`.

## PDF

Em PDF: extraia o texto da aula e leia-o inteiro:

```sh
# ordem de leitura (sem -layout, que intercala colunas); [p.<impressa> | PDF <página>] no início de cada página
mkdir -p estudo/sources && pdftotext -f <primeira página do PDF> -l <última> "<livro>.pdf" - | awk -v p=<primeira página do PDF> -v u=<última> -v n=<N> 'BEGIN{RS="\f"} p<=u {if (p>n) printf "[p.%d | PDF %d]\n", p-n, p; else printf "[PDF %d]\n", p; print $0; p++}' > "estudo/sources/LNN.txt"
```

Depois, as **páginas renderizadas**: onde o texto depende do que só a imagem mostra (fórmula, tabela desalinhada, figura, gráfico, símbolos soltos ou trocados, página quase sem texto), até 20 por aula, renderize a página e leia-a junto com o texto extraído dela (suba `-r` se ficar ilegível):

```sh
pdftoppm -r 70 -png -singlefile -f <página do PDF> -l <página do PDF> "<livro>.pdf" "estudo/sources/LNN_p<página impressa>"
```

Página escaneada sem texto: OCR com `tesseract`, ou lacuna. `sources/` fica fora do git: é regenerável a partir do livro.

## EPUB

Em EPUB: o texto da aula é o trecho do `.llm.md` da linha do título do capítulo (o número dela, da listagem de títulos abaixo, fica na localização da aula; assim títulos repetidos não se misturam) até a linha antes do próximo título `## ` ou `# `; título é só a linha `#` fora de bloco de código cercado, porque um `# ` dentro de código é comentário; aula que é seção de um capítulo dividido vai do seu `### ` até a linha antes do próximo `### `, `## ` ou `# `, e a primeira seção começa na linha do `## ` (leva junto o texto até o primeiro `### `). Sem título seguinte, o fim é a última linha do arquivo.
Sem `.llm.md`, o texto vai do destino da entrada do capítulo (arquivo ou âncora `#id`) até o destino da próxima entrada de capítulo ou parte ou o primeiro arquivo de material editorial da `spine` (mesmo fora do sumário), o que vier antes, ou o fim da `spine`, na ordem da `spine` do `.opf`, com os títulos como `#`; capítulo acima de 15 mil palavras se divide pelas suas subentradas do sumário ou, sem elas, pelos títulos do nível logo abaixo do título do capítulo. Aula que junta capítulos curtos vai do início do primeiro ao fim do último, pelas mesmas regras. Confira que o trecho começa no título certo e não está vazio, e leia-o inteiro:

````sh
mkdir -p estudo/sources
# com .llm.md: títulos (fora de blocos de código cercados, inclusive aninhados ou recuados), depois o trecho
awk '{l=$0; sub(/\r$/,"",l); sub(/^ ? ? ?/,"",l)} f!=""{t=l; sub(/[ \t]+$/,"",t); if (t ~ /^(`+|~+)$/ && substr(t,1,1)==substr(f,1,1) && length(t)>=length(f)) f=""; next} match(l,/^(```+|~~~+)/){f=substr(l,1,RLENGTH); next} l ~ /^#+ /{print NR": "$0}' "<livro>.epub.llm.md"
sed -n '<linha inicial>,<linha final>p' "<livro>.epub.llm.md" > "estudo/sources/LNN.txt"
# sem .llm.md: esvazie o arquivo e acrescente cada .xhtml do capítulo, em ordem;
# num .xhtml que divide com outro capítulo, passe o id da âncora desta entrada e o da próxima
# entrada de capítulo ou parte (vazio = início ou fim do arquivo). O script descarta <head>, marca <sup> e <sub>
# com ^ e _, troca MathML por [fórmula: ver original] (leia-a no .xhtml ou registre lacuna) e recua código 4 espaços
# em <caminho>, escreva [ * ? como \[ \* \? (o unzip os trata como curinga e pode extrair outro arquivo)
: > "estudo/sources/LNN.txt"
unzip -p "<livro>.epub" "<caminho>.xhtml" | python3 "<skill>/scripts/xhtml_texto.py" "<id inicial>" "<id final>" >> "estudo/sources/LNN.txt"
````

Depois, as **imagens** da aula, que o `.llm.md` não traz: liste as do capítulo (`unzip -p "<livro>.epub" "<caminho>.xhtml" | python3 "<skill>/scripts/xhtml_texto.py" --imagens "<id inicial>" "<id final>"`, que acha `src` e `href` só dentro do trecho do capítulo), resolva cada caminho a partir da pasta do `.xhtml` (`../images/x.jpg` de `OEBPS/xhtml/` é `OEBPS/images/x.jpg`), extraia as que carregam conteúdo (figura, tabela, fórmula, gráfico, formulário; não vinheta decorativa) e leia cada uma junto com o parágrafo em torno dela. Acima de 20 por aula, fique com as que o texto cita ou explica e registre as demais como lacuna:

```sh
# no caminho, escreva [ * ? como \[ \* \? (o unzip os trata como curinga)
unzip -o -q "<livro>.epub" "<caminho resolvido da imagem>" -d "estudo/sources/LNN_img"
```

Só com o `.llm.md`, sem o `.epub`, não há imagens: registre como lacuna o que só elas mostrariam.
