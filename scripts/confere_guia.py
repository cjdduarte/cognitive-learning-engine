#!/usr/bin/env python3
"""Confere a forma do `guia.html` de um estudo: partes, índice, fontes, quadros, código, caixas e lacunas.

Uso: python3 confere_guia.py <pasta estudo> [--html <arquivo>] [--registros | --leitor] [--texto [<id>…]]
Uma linha por problema (`erro: …` ou `aviso: …`); sai com 1 se houver erro. Só lê.
--texto imprime a página em texto, uma unidade por parte e por quadro, com registros e localizadores: serve ao
conjunto.md do conferente e a quem segue ou valida pelo guia; com ids (`G04 p3`), só essas unidades.
--registros, junto de --texto, lista no fim o nome e os localizadores dos registros citados nessas unidades.
--leitor, junto de --texto, tira os códigos dos registros e a marca `(conferir)`, que só servem ao conferente.
Não confere o sentido: se a frase diz o que a fonte diz é trabalho do conferente.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

from valida_estudo import CONFERENCIA, ID, TITULO, linhas

ORDEM = re.compile(r"resumo( caso)?(( p\d+)+)( rotina)? aberto( fora)? glossario")
VAZIAS = {"meta", "link", "br", "img", "wbr", "hr", "input"}
MARCAS = ("fonte", "fazer", "precisa", "pronto")
BLOCO = {"p", "h1", "header", "summary", "li", "pre", "h2", "h3", "tr", "dt", "dd", "aside", "figcaption", "caption"}


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pilha, self.partes, self.indice, self.ids, self.links = [], [], [], set(), []
        self.colunas, self.itens, self.caixas, self.passos, self.codigo, self.citados = 0, [], [], [], [], set()
        self.unidades, self.listas = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        self.citados.update(re.findall(ID, (a.get("data-ids") or "") + " " + (a.get("data-id") or "")))
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if k in a:
                self.links.append(a[k])
        if tag == "section":
            self.partes.append({"id": a.get("id", ""), "ids": a.get("data-ids"), "evs": [], "larga": 0})
            self.unidade(a.get("id", ""), a.get("data-ids"))
        if tag == "header":
            self.unidade("topo", None)
        parte = self.partes[-1] if "section" in self.pilha or tag == "section" else None
        if tag == "a" and "nav" in self.pilha:
            self.indice.append(a.get("href", "")[1:])
        if tag in ("ol", "ul"):
            self.listas.append(0 if tag == "ol" else None)
        if tag in BLOCO:
            self.diz("\n")
        if tag == "li" and self.listas:
            n = self.listas[-1]
            if n is not None:
                self.listas[-1] = n = n + 1
            self.diz(f"{n}. " if n else "- ")
            if "nossa" in classes:
                self.diz("<nossa> ")
        if parte:
            if tag == "pre":
                self.codigo.append("")
            if tag == "tr":
                self.colunas = 0
            if tag in ("td", "th"):
                self.colunas += int(a.get("colspan") or 1)
                parte["larga"] = max(parte["larga"], self.colunas)
                self.diz(" | " if self.colunas > 1 else "")
            if "fonte" in classes:
                evs = [e.strip() for e in (a.get("data-ev") or "").split(";") if e.strip()]
                parte["evs"].append((self.aberta, evs))
                self.diz("".join(f" [{e}]" for e in evs))
            if tag == "aside":
                self.caixas.append((parte["id"], classes))
                self.diz(f"<caixa {' '.join(classes)}> ")
            if "fazer" in classes:
                self.passos.append((a.get("id") or "", re.findall(ID, a.get("data-ids") or ""), set(), []))
                self.diz(f"\n→ quadro {a.get('id')}\n")
                self.unidade(a.get("id") or "sem id", a.get("data-ids"))
            if "fazer" in self.pilha:
                self.passos[-1][2].update([tag, *classes])
                if tag == "li" and self.pilha[-1] == "ol":
                    self.passos[-1][3].append("nossa" in classes)
                elif "fonte" in classes and self.passos[-1][3] and "li" in self.pilha:
                    self.passos[-1][3][-1] = True
            if tag == "li" and parte["id"] == "aberto":
                self.itens.append((re.findall(ID, a.get("data-id") or ""), []))
            if tag == "li" and "data-id" in a:
                self.diz(f"({a['data-id']}) ")
        if tag not in VAZIAS:
            self.pilha.append(next((m for m in MARCAS if m in classes), tag))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VAZIAS:
            self.pilha.pop()

    def handle_endtag(self, tag):
        if tag in VAZIAS or not self.pilha:
            return
        if tag == "aside":
            self.diz(" </caixa>")
        if tag in ("ol", "ul") and self.listas:
            self.listas.pop()
        if self.pilha.pop() == "fazer":  # o que vem depois do quadro volta para a parte
            self.aberta = self.partes[-1]["id"]

    def unidade(self, nome, ids):
        self.unidades.append([nome, ids or "", []])
        self.aberta = nome

    def texto(self, nome):
        corpo = "".join("".join(u[2]) for u in self.unidades if u[0] == nome)
        return re.sub(r"[ \t]*\n(?:[ \t]*\n)*", "\n", corpo).strip("\n")

    def diz(self, texto):
        if self.unidades and "nav" not in self.pilha:
            next(u for u in reversed(self.unidades) if u[0] == self.aberta)[2].append(texto)

    def handle_data(self, dado):
        if not {"section", "header"} & set(self.pilha) or {"fonte", "svg", "script"} & set(self.pilha):
            return
        self.diz(dado if "pre" in self.pilha else re.sub(r"\s+", " ", dado))
        if "section" not in self.pilha:
            return
        if "pre" in self.pilha:
            self.codigo[-1] += dado
        if "li" in self.pilha and self.partes[-1]["id"] == "aberto":
            self.itens[-1][1].append(dado)


def limpo(codigo):
    return "\n".join(l.rstrip() for l in codigo.strip("\n").splitlines())


def registros(estudo):
    """Devolve {ID: (localizadores, tem linha Conferência:, título)}."""
    regs = {}
    for pasta in ("knowledge", "reasoning"):
        for arq in sorted((estudo / pasta).glob("*.md")):
            atual = None
            for l in linhas(arq) if arq.name != "reviews.md" else ():
                if m := TITULO.match(l):
                    atual = regs.setdefault(m[1], [set(), False, l.lstrip("# ").strip()])
                elif atual:
                    atual[0].update(re.findall(r"\[((?:L\d|B\d|EXT)[^\]]*)\]", l))
                    atual[1] |= bool(CONFERENCIA.match(l))
    return regs


def confere(html, estudo, base):
    """Devolve (problemas, página)."""
    saida, pag = [], Pagina()
    erro, aviso = (lambda m: saida.append("erro: " + m)), (lambda m: saida.append("aviso: " + m))
    pag.feed(html)
    regs = registros(estudo)
    fora_do_codigo = re.sub(r"<(pre|code)\b[\s\S]*?</\1>", "", html)  # `{{1,2}…` de código não conta
    if sobra := fora_do_codigo.count("{{"):
        erro(f"{sobra} campo(s) do modelo por preencher")
    ids = [p["id"] for p in pag.partes]
    if not ORDEM.fullmatch(" ".join(ids)):
        erro(f"partes fora do padrão: {' '.join(ids)}")
    if pag.indice != ids:
        erro("o índice não lista as partes na ordem")
    for l in sorted(set(pag.links)):
        alvo = unquote(l.split("#")[0])
        if l.startswith("#") and l[1:] not in pag.ids:
            erro(f"âncora sem destino: {l}")
        elif alvo and not re.match(r"[a-z]+:", alvo) and not (base / alvo).exists():
            erro(f"arquivo que não existe: {alvo}")
    limpos = {e for evs, conf, _ in regs.values() if not conf for e in evs}
    todos = {e for evs, _, _ in regs.values() for e in evs}
    for p in pag.partes:
        for onde, evs in p["evs"]:  # a parte, ou o quadro dela em que a fonte está
            if not evs:
                erro(f"{onde}: fonte sem data-ev")
            for e in evs:
                if e not in todos:
                    erro(f"{onde}: [{e}] não está em nenhum registro")
                elif e not in limpos and "não conferido" not in pag.texto(onde):
                    aviso(f"{onde}: [{e}] só está em registro com linha Conferência:")
        if not p["evs"] and p["id"] not in ("rotina", "aberto", "fora", "glossario"):
            erro(f"{p['id']}: nenhuma fonte citada")
        if re.fullmatch(r"p\d+", p["id"]) and not p["ids"]:
            erro(f"{p['id']}: parte sem data-ids")
        if p["larga"] > 3:
            aviso(f"{p['id']}: tabela com {p['larga']} colunas")
    for onde, classes in pag.caixas:
        if not {"nossa", "fora"} & set(classes):
            erro(f"{onde}: caixa sem dizer se é `nossa` ou `fora`")
    for achados, texto in pag.itens:
        nome = " ".join("".join(texto).split())[:60]
        if not achados:
            erro(f"aberto: item sem data-id: {nome}")
        for i in achados:
            if i[:3] not in ("LAC", "CTR"):
                erro(f"aberto: {i} não é LAC nem CTR: {nome}")
    if [p[0] for p in pag.passos] != [f"G{n:02d}" for n in range(1, len(pag.passos) + 1)]:
        erro(f"quadros fora da sequência G01, G02…: {' '.join(p[0] or '(sem id)' for p in pag.passos)}")
    for g, ids_dele, tem, com_fonte in pag.passos:
        for falta in sorted({"precisa", "ol", "pronto"} - tem):
            erro(f"{g}: quadro sem `{falta}`")
        if not ids_dele:
            erro(f"{g}: quadro sem data-ids")
        if not any(com_fonte):
            aviso(f"{g}: nenhum passo com fonte nem `nossa`; valor, condição ou decisão tem de dizer de onde vem")
        pendentes = [i for i in ids_dele if i in regs and regs[i][1]]
        if pendentes and "não conferido" not in pag.texto(g):
            aviso(f"{g}: usa {' '.join(pendentes)}, com linha Conferência:, e não diz `não conferido`")
    if not pag.passos and any(i.startswith("MET") for i in regs):
        erro("nenhum quadro `class=\"fazer\"`")
    for i in sorted(pag.citados - set(regs)):
        erro(f"cita {i}, que não existe")
    if soltos := sorted(i for i in regs if i.startswith("MET") and i not in pag.citados):
        erro(f"{len(soltos)} MET em nenhum quadro ou parte nem em `fora`: {' '.join(soltos)}")
    if soltos := sorted(i for i in regs if i.startswith(("CON", "TEO")) and i not in pag.citados):
        aviso(f"{len(soltos)} CON ou TEO em nenhum quadro ou parte nem em `fora`: {' '.join(soltos)}")
    blocos = [limpo(c) for c in pag.codigo]
    for arq in sorted(a for a in (estudo / "codigo").rglob("*") if a.is_file()):
        nosso = "estudo" in arq.relative_to(estudo / "codigo").parts[:-1]
        try:
            codigo = limpo(arq.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            erro(f"codigo/{arq.relative_to(estudo / 'codigo')}: não é texto UTF-8")
            continue
        if codigo not in blocos:
            (erro if nosso or arq.name in html else aviso)(f"codigo/{arq.relative_to(estudo / 'codigo')}: nenhum <pre> é igual ao arquivo inteiro")
    fontes = {unquote(urlparse(l).path) for l in pag.links if l.startswith("file://")}
    if quebrados := sum(not Path(f).exists() for f in fontes):
        aviso(f"{quebrados} de {len(fontes)} arquivos de fonte não abrem agora (disco desmontado?)")
    return saida, pag


def main(argv):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8")
    arq = None
    if "--html" in argv[:-1]:
        i = argv.index("--html")
        arq = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    lista, leitor = "--registros" in argv, "--leitor" in argv
    argv = [a for a in argv if a not in ("--registros", "--leitor")]
    texto = "--texto" in argv
    pedidas = argv[argv.index("--texto") + 1:] if texto else []
    argv = argv[:argv.index("--texto")] if texto else argv
    if len(argv) != 1:
        sys.exit(__doc__)
    estudo = Path(argv[0])
    arq = arq or estudo / "guia.html"
    if not arq.is_file():
        sys.exit(f"não existe: {arq}")
    saida, pag = confere(arq.read_text(encoding="utf-8"), estudo, arq.parent)
    if texto:
        print("Legenda: `[L01 …]` fonte; `<nossa>` e `<caixa nossa>` conclusão do estudo; `<caixa fora>` pesquisa ou teste à parte;\n"
              "`→ quadro G01` lugar do quadro, que vem em bloco próprio.\n")
        nomes = [u[0] for u in pag.unidades]
        if fora := set(pedidas) - set(nomes):
            sys.exit(f"não existe na página: {' '.join(sorted(fora))}")
        for nome, ids, _ in pag.unidades:
            if pedidas and nome not in pedidas:
                continue
            if leitor:
                print(f"### {nome}\n{re.sub(rf'^- [(]{ID}(?: {ID})*[)] ', '- ', pag.texto(nome), flags=re.M)}\n")
            else:
                print(f"### {nome} (conferir){' — registros: ' + ids if ids else ''}\n{pag.texto(nome)}\n")
        if lista:
            regs = registros(estudo)
            citados = {i for nome, ids, _ in pag.unidades if not pedidas or nome in pedidas for i in re.findall(ID, ids)}
            print("## Registros citados (só leitura)\n")
            for i in sorted(citados & set(regs)):
                print(regs[i][2] + "".join(f" [{e}]" for e in sorted(regs[i][0])))
        return
    print("\n".join(saida) or "ok")
    sys.exit(any(l.startswith("erro") for l in saida))


if __name__ == "__main__":
    main(sys.argv[1:])
