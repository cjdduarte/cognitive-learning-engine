#!/usr/bin/env python3
"""Texto ou imagens de um trecho de XHTML de EPUB, entre duas âncoras.

Uso: unzip -p livro.epub cap.xhtml | python3 xhtml_texto.py [--imagens] "<id inicial>" "<id final>"
Id vazio = início ou fim do arquivo. Âncora dentro de um título corta no início do título.
"""
import html
import re
import sys
from urllib.parse import unquote

TITULO = re.compile(r"<h[1-6]\b[^>]*>.*?</h[1-6]\s*>", re.I | re.S)
IMAGEM = re.compile(r"(?:src|href)\s*=\s*[\"'](?!https?:)([^\"'#]+?\.(?:jpe?g|png|gif|svg|webp))(?:#[^\"']*)?[\"']", re.I)
TAG = r"<(?:[^>\"']|\"[^\"]*\"|'[^']*')*>"  # aspas podem conter ">"
BLOCO = r"p|li|tr|div|blockquote|table|section|figure|figcaption|caption|dt|dd|ul|ol"


def posicao(t, ident, padrao):
    if not ident:
        return padrao
    m = re.search(r"<[^<>]*\sid\s*=\s*[\"']" + re.escape(ident) + r"[\"']", t)
    if not m:
        sys.exit(f"id não encontrado: {ident}")
    i = m.start()
    for h in TITULO.finditer(t):
        if h.start() <= i < h.end():
            return h.start()
    return i


def texto(t):
    t = re.sub(r"(?is)<(head|style|script)\b.*?</\1\s*>", "", t)
    t = re.sub(r"(?is)<(?:\w+:)?math\b.*?</(?:\w+:)?math\s*>", "[fórmula: ver original]", t)
    pres = []

    def guarda(m):
        pres.append(html.unescape(re.sub(TAG, "", m.group(1))).strip("\n"))
        return f"\x00{len(pres) - 1}\x00"

    t = re.sub(r"(?is)<pre\b[^>]*>(.*?)</pre\s*>", guarda, t)
    # título numa linha só, mesmo escrito em várias linhas ou com <br> no XHTML
    t = re.sub(r"(?is)<h([1-6])\b[^>]*>(.*?)</h\1\s*>",
               lambda m: "\n" + "\x01" * int(m.group(1)) + " " + re.sub(r"\s+", " ", re.sub(r"(?i)<br\b[^>]*>", " ", m.group(2))).strip() + "\n", t)
    t = re.sub(r"(?i)<sup\b[^>]*>", "^", t)
    t = re.sub(r"(?i)<sub\b[^>]*>", "_", t)
    t = re.sub(r"(?i)<br\b[^>]*>", "\n", t)
    t = re.sub(rf"(?i)</?({BLOCO})\b[^>]*>", "\n", t)  # abrir ou fechar bloco quebra a linha
    t = re.sub(r"(?i)</?(td|th)\b[^>]*>", " ", t)
    t = html.unescape(re.sub(TAG, "", t))  # tag inline some sem deixar espaço
    t = "\n".join(l.strip() for l in re.sub(r"[ \t]+", " ", t).split("\n"))
    t = re.sub(r"(?m)^#", r"\\#", t).replace("\x01", "#")  # só título vira "#"; "#" do texto vira "\#"
    t = re.sub(r"\n{2,}", "\n", t)
    # código recuado 4 espaços: mantém a indentação e um "# " de comentário não vira título
    t = re.sub(r"\x00(\d+)\x00", lambda m: "\n" + "\n".join("    " + l for l in pres[int(m.group(1))].split("\n")) + "\n", t)
    return re.sub(r"\n{2,}", "\n", t).lstrip("\n").rstrip() + "\n"


def imagens(t):
    vistas = []
    for caminho in IMAGEM.findall(t):
        caminho = unquote(html.unescape(caminho))
        if caminho not in vistas:
            vistas.append(caminho)
    return "".join(c + "\n" for c in vistas)


def main(argv):
    lista = argv[:1] == ["--imagens"]
    args = argv[1:] if lista else argv
    if len(args) != 2:
        sys.exit(__doc__)
    for fluxo in (sys.stdin, sys.stdout):
        fluxo.reconfigure(encoding="utf-8")  # no Windows, o padrão em pipe não é UTF-8
    t = sys.stdin.read()
    t = t[posicao(t, args[0], 0):posicao(t, args[1], len(t))]
    sys.stdout.write(imagens(t) if lista else texto(t))


if __name__ == "__main__":
    main(sys.argv[1:])
