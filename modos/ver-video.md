# Ver uma aula de vídeo

Continuação do passo 2 do ciclo em `modos/estudar.md`: lê a legenda e as telas da aula.

1. **Legenda:** leia o SRT inteiro.
2. **Frames da subpasta:** veja todos, em ordem do segundo no nome do arquivo (o número `NNN` pode não seguir o tempo). Acima de 30, use folhas de miniaturas com o nome do arquivo em cada uma, gravadas em `estudo/sources/`, e abra o original onde houver texto, código, fórmula, tabela ou gráfico com valores; frame visto na folha conta como visto.
3. **Frames extraídos:** até 20 por aula, nos tempos que nenhum frame da subpasta mostra. Primeiro, onde a fala depende da tela (o professor aponta, clica, mostra código, gráfico, fórmula, tabela ou configuração); depois, em cada pausa da legenda de 5 s ou mais e em cada intervalo de mais de 1 min ainda sem frame, porque a tela pode mudar sem a fala avisar:

   ```sh
   mkdir -p estudo/courses/frames && ffmpeg -nostdin -y -loglevel error -ss <segundos> -i "<vídeo da aula>" -frames:v 1 "estudo/courses/frames/LNN_<segundos>s.jpg"
   ```

   `courses/frames/` fica fora do git: é regenerável a partir do vídeo. Sem `.mp4`, registre como lacuna o que só a tela mostraria.
4. **Ler cada tela:** primeiro só o que está visível nela; depois, a legenda de ±10 s.
   - Cite como `tela` só o que se lê no frame. Valor que só a fala diz é citado como fala; o que está ilegível na tela é lacuna; tela e fala que divergem viram `CTR`.
   - Diga se o valor é configuração, regra ou estado do momento (contador, preço, horário).
   - Frames quase iguais viram um único registro, citando os tempos, depois de conferir no original que nenhum valor ou linha mudou.
