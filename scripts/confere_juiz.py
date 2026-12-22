#!/usr/bin/env python3
"""Confere, pergunta a pergunta, a saída de um juiz da rodada contra a memória e o respondedor.

Uso: python3 confere_juiz.py <pasta memoria> <saída do respondedor> <saída do juiz>
Uma linha por pergunta do respondedor: `<ID> ok <nota> <n> itens` ou `<ID> inválida: <motivo>`;
ID que só o juiz traz sai como `<ID> desconhecido`.
O trecho de um fato `sim` de uma nota `certa` precisa estar numa só linha `FATO`, `PROFESSOR` ou
`INFERÊNCIA` do bloco `## <ID>` ou `### <ID>` (registro citado pelo respondedor, sem `LAC` nem linha `Conferência:`).
Comparação com espaços, caixa, aspas curvas e `\\|` normalizados.
"""
import re
import sys
from pathlib import Path

ADMISSIVEIS = {"FATO", "PROFESSOR", "INFERÊNCIA"}
ID_REG = re.compile(r"\b[A-Z]{3}-\d{3,}\b")
ITEM = re.compile(r"^\s*[-*]?\s*(?P<fato>.*?)\s*→\s*(?:no enunciado|na resposta:\s*(?P<na>sim|não)\s*→\s*"
                  r"(?:sem trecho|(?P<id>[A-Z]{3}-\d{3,}):\s*\"(?P<trecho>.*)\"))\s*$")
ASPAS = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})


def norma(s):
    return re.sub(r"\s+", " ", s.replace("\\|", "|").translate(ASPAS)).strip().casefold()


def campos(linha):
    return [c.strip() for c in re.split(r"(?<!\\)\|", linha)]


def blocos(pasta):
    """{ID: (linhas do bloco, marcado)}; o bloco vai até o próximo título fora de bloco de código."""
    out = {}
    for arq in sorted(Path(pasta).rglob("*.md")):
        atual, cerca = None, False
        for l in arq.read_text(encoding="utf-8").split("\n"):
            if l.lstrip().startswith(("```", "~~~")):
                cerca = not cerca
            if not cerca and l.startswith("#"):
                m = re.match(r"#{2,3}\s+([A-Z]{3}-\d{3,})(\s|$)", l)
                atual = m.group(1) if m and m.group(1) not in out else None
                if atual:
                    out[atual] = []
            elif atual:
                out[atual].append(l)
    return {k: (v, any(re.match(r"[-*> ]*Conferência:", l) for l in v)) for k, v in out.items()}


def estatuto(linha):
    cab = re.sub(r"^[-*> ]+", "", linha).split(":", 1)
    return cab[0].split("(")[0].strip() if len(cab) == 2 else ""


def confere_trecho(memoria, ident, trecho):
    if ident.startswith("LAC-"):
        return "lacuna não sustenta"
    if ident not in memoria:
        return "registro inexistente"
    linhas, marcado = memoria[ident]
    if marcado:
        return "registro com Conferência:"
    t = norma(trecho)
    achou = [l for l in linhas if t and t in norma(l)]
    if not achou:
        return "trecho fora do registro"
    if not any(estatuto(l) in ADMISSIVEIS for l in achou):
        return "trecho em linha " + (estatuto(achou[0]) or "sem estatuto")
    return None


def confere(memoria, respondedor, juiz):
    citados = {}
    for l in respondedor.split("\n"):
        c = campos(l)
        if len(c) >= 3 and c[0] and not c[0].startswith(("ID", "`")):
            citados[c[0]] = set(ID_REG.findall(c[2]))
    perguntas, atual = {}, None
    for l in juiz.split("\n"):
        c = campos(l)
        if len(c) >= 2 and c[1] in ("certa", "errada"):
            atual = c[0]
            perguntas.setdefault(atual, []).append({"nota": c[1], "condicao": c[2] if len(c) > 2 else "", "itens": []})
        elif atual and "→" in l:
            perguntas[atual][-1]["itens"].append(ITEM.match(l))
    saida = []
    for q, cit in citados.items():
        p = perguntas.get(q)
        if not p:
            saida.append(f"{q} inválida: sem nota do juiz")
            continue
        if len(p) > 1:
            saida.append(f"{q} inválida: nota repetida")
            continue
        p = p[0]
        if not p["itens"] or None in p["itens"]:
            saida.append(f"{q} inválida: item de fato fora do formato")
            continue
        motivo = None
        faltou = any(m["na"] == "não" or (m["na"] and not m["id"]) for m in p["itens"])
        if p["nota"] == "certa":
            if faltou:
                motivo = "certa com fato faltando"
            for m in p["itens"]:
                if motivo or not m["id"]:
                    continue
                if m["id"] not in cit:
                    motivo = f"{m['id']} não citado pelo respondedor"
                else:
                    erro = confere_trecho(memoria, m["id"], m["trecho"])
                    motivo = erro and f"{m['id']}: {erro}"
        elif not faltou and not p["condicao"].strip("— -"):
            motivo = "errada sem fato faltante nem condição"
        saida.append(f"{q} inválida: {motivo}" if motivo else f"{q} ok {p['nota']} {len(p['itens'])} itens")
    saida += [f"{q} desconhecido" for q in perguntas if q not in citados]
    return saida


def main(argv):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8")  # no Windows, o padrão em pipe não é UTF-8
    if len(argv) != 3:
        sys.exit(__doc__)
    ler = lambda p: Path(p).read_text(encoding="utf-8")
    print("\n".join(confere(blocos(argv[0]), ler(argv[1]), ler(argv[2]))))


if __name__ == "__main__":
    main(sys.argv[1:])
