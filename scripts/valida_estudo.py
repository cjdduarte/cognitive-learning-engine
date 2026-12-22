#!/usr/bin/env python3
"""Confere a estrutura de um `estudo/`: índice, IDs, grafo, evidências e, com LNN, a aula.

Uso: python3 valida_estudo.py <pasta estudo> [LNN]
Sem LNN: índice, registros, grafo, citações e guia do estudo inteiro.
Com LNN: em vez do guia, o formato do lesson-NNN.md, o mapa de cobertura e as conferências dessa aula.
Uma linha por problema (`erro: …` ou `aviso: …`); sai com 1 se houver erro. Só lê.
Não confere o sentido: se o registro diz o que a fonte diz é trabalho do conferente.
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from confere_juiz import campos

STATUS = {"pendente", "em andamento", "aguardando operador", "concluída", "fora do objetivo"}
LUGAR = {"CON": "knowledge/concepts.md", "TEO": "knowledge/theories.md", "MET": "knowledge/methods.md",
         "REL": "knowledge/connections.md", "HIP": "reasoning/hypotheses.md", "LAC": "reasoning/open-questions.md",
         "CTR": "reasoning/contradictions.md", "DES": "reasoning/discoveries.md", "APL": "applications/"}
VEREDITOS = {"SUSTENTA", "PARCIAL", "NÃO SUSTENTA", "LOCATOR ERRADO", "CONTA NÃO FECHA (fonte)",
             "CONTA NÃO FECHA (estudo)", "CONTA NÃO FECHA (fonte, estudo)", "SEM ACESSO"}
SECOES = ["Síntese da aula", "Conhecimento novo", "Conexões com aulas anteriores", "Descobertas", "Hipóteses próprias",
          "Contradições", "Lacunas", "Perguntas de aprofundamento", "Atualização da memória", "Próximos passos",
          "Mapa de cobertura"]
ID = r"(?:" + "|".join(LUGAR) + r")-\d{3,}"
TITULO = re.compile(rf"#{{2,3}}\s+({ID})(?:\s|$)")
ARESTA = re.compile(rf"({ID}) --[^>]+--> ({ID})(?: \(((?:REL|CTR)-\d{{3,}})\))?\s*$")
CONFERENCIA = re.compile(r"[-*> ]*Conferência:\s*(.*)")
CASOS = re.compile(r"(sem acesso \(LAC-\d{3,}\)|contestado \(CTR-\d{3,}\)|não conferido)\.?\s*$")
TEMPO = re.compile(r"(\d{1,2}):(\d{2}):(\d{2}(?:[.,]\d+)?)")
TRECHO_MAX = 300  # segundos


def segundos(texto):
    return [int(h) * 3600 + int(m) * 60 + float(s.replace(",", ".")) for h, m, s in TEMPO.findall(texto)]


def linhas(arq):
    return arq.read_text(encoding="utf-8").split("\n") if arq.is_file() else []


def tabela(ls):
    return [campos(l)[1:-1] for l in ls if l.startswith("|")]


def confere_indice(estudo, erro):
    """Devolve ({LNN: status}, {fontes de livro})."""
    ls = linhas(estudo / "courses/course-index.md")
    texto, status, fontes = "\n".join(ls), {}, set()
    for c in tabela(ls):
        if re.fullmatch(r"B\d+", c[0]):
            fontes.add(c[0])
        if not re.fullmatch(r"L\d{2,}", c[0]):
            continue
        if c[0] in status:
            erro(f"índice: {c[0]} repetida")
        status[c[0]] = c[-1]
        if c[-1] not in STATUS:
            erro(f"índice: {c[0]} com status desconhecido: {c[-1]}")
        if c[-1] == "concluída" and not aula(estudo, c[0]).is_file():
            erro(f"índice: {c[0]} concluída sem {aula(estudo, c[0]).name}")
        espera = f"**Aguardando {c[0]}:**" in texto
        if espera != (c[-1] == "aguardando operador"):
            erro(f"índice: {c[0]} {c[-1]} {'com' if espera else 'sem'} a linha **Aguardando {c[0]}:**")
    abertas = [a for a, s in status.items() if s == "em andamento"]
    if len(abertas) > 1:
        erro(f"índice: mais de uma aula em andamento: {', '.join(abertas)}")
    return status, fontes


def aula(estudo, lnn):
    return estudo / f"courses/lesson-{int(lnn[1:]):03d}.md"


def confere_registros(estudo, erro, aviso):
    """Devolve o conjunto de IDs com bloco próprio."""
    vistos = {}
    for pasta in ("knowledge", "reasoning", "applications"):
        for arq in sorted((estudo / pasta).glob("*.md")):
            rel, atual, cerca = f"{pasta}/{arq.name}", None, False
            for n, l in enumerate(linhas(arq), 1):
                if l.lstrip().startswith(("```", "~~~")):
                    cerca = not cerca
                if cerca:
                    continue
                if m := TITULO.match(l):
                    atual = m[1]
                    if atual in vistos:
                        erro(f"{rel}:{n}: {atual} já existe em {vistos[atual]}")
                    vistos.setdefault(atual, f"{rel}:{n}")
                    if not rel.startswith(LUGAR[atual[:3]]):
                        erro(f"{rel}:{n}: {atual} deveria estar em {LUGAR[atual[:3]]}")
                elif (m := CONFERENCIA.match(l)) and not CASOS.match(m[1]):
                    erro(f"{rel}:{n}: {atual}: linha Conferência: fora do formato")
                elif re.match(r"[-* ]*(FATO|PROFESSOR)\b[^:]*:\s*\S", l) and not re.search(rf"\[(L\d|B\d|EXT)|{ID}", l):
                    aviso(f"{rel}:{n}: {atual}: afirmação sem evidência na linha")
    return set(vistos)


def confere_grafo(estudo, ids, erro, aviso):
    nos, arestas_rel = Counter(), set()
    for n, l in enumerate(linhas(estudo / "memory/knowledge-graph.md"), 1):
        if m := re.match(rf"({ID}) \|", l):
            nos[m[1]] += 1
        elif re.match(ID, l):
            m = ARESTA.match(l)
            if not m:
                erro(f"grafo:{n}: aresta fora do formato")
                continue
            arestas_rel.add(m[3])
            for i in filter(None, m.groups()):
                if i not in ids:
                    erro(f"grafo:{n}: aresta cita {i}, que não existe")
    com_no = {i for i in ids if i[:3] not in ("REL", "APL")}
    for i in sorted(com_no - set(nos)):
        erro(f"grafo: {i} sem nó")
    for i in sorted(set(nos) - ids):
        erro(f"grafo: nó {i} sem registro")
    for i in sorted(i for i, q in nos.items() if q > 1):
        erro(f"grafo: nó {i} repetido")
    for i in sorted(i for i in ids if i.startswith("REL") and i not in arestas_rel):
        aviso(f"grafo: {i} sem aresta")


def confere_citacoes(estudo, ids, aulas, fontes, erro):
    arquivos = [a for p in ("knowledge", "reasoning", "applications") for a in sorted((estudo / p).glob("*.md"))
                if a.name != "reviews.md"]
    arquivos += sorted((estudo / "courses").glob("lesson-*.md")) + [estudo / "memory/master-knowledge.md", estudo / "guia.md"]
    for arq in arquivos:
        for n, l in enumerate(linhas(arq), 1):
            onde = f"{arq.relative_to(estudo)}:{n}"
            for i in sorted(set(re.findall(rf"\b{ID}\b", l)) - ids):
                erro(f"{onde}: cita {i}, que não existe")
            for f in sorted(set(re.findall(r"\[(L\d{2,}|B\d+)\b", l)) - set(aulas) - fontes):
                erro(f"{onde}: evidência em {f}, que não está no índice")
            for c in sorted(set(re.findall(r"\bcodigo/[\w.-]*\w", l))):
                if not (estudo / c).is_file():
                    erro(f"{onde}: cita {c}, que não existe")


def confere_guia(estudo, ids, aviso):
    guia = "\n".join(linhas(estudo / "guia.md"))
    for i in sorted(ids - set(re.findall(ID, guia))) if guia else ():
        if i.startswith("MET"):
            aviso(f"guia: {i} não está em nenhum passo nem em `## Fora do guia`")
    passo, fazer, sem = None, False, Counter()
    for l in guia.split("\n"):
        if l.startswith("#"):
            m = re.match(r"## (G\d+)", l)
            passo, fazer = m and m[1], False
        elif l.startswith("- "):
            fazer = l.startswith("- Fazer:")
        if passo and fazer and re.search(ID, l) and "INFERÊNCIA" not in l and not re.search(r"\[(L\d|B\d|EXT)", l):
            sem[passo] += 1
    for p, q in sem.items():
        aviso(f"guia: {p}: {q} linha(s) de Fazer com ID e sem localizador da fonte")


def confere_mapa(ls, erro):
    inicio = next((i for i, l in enumerate(ls) if re.match(r"##\s+(\d+\.\s*)?Mapa de cobertura", l)), None)
    if inicio is None:
        return  # a falta da seção já é erro em confere_aula
    mapa = ls[inicio + 1:]
    corpo = [c for c in tabela(mapa)[1:] if not re.fullmatch(r":?-+:?", c[0])]
    if not corpo:
        erro("mapa: sem linhas")
    for c in corpo:
        if not re.search(ID, c[-1]) and not re.search(r"sem conteúdo novo: *\S", c[-1]):
            erro(f"mapa: {c[0]}: sem ID nem `sem conteúdo novo: <motivo>`")
    limites = segundos(next((l for l in mapa if l.strip()), ""))[:2]
    if len(limites) < 2:
        return  # livro: seções e páginas, conferidas pelo conferente
    fim = limites[0]
    for c in corpo:
        t = segundos(c[0])
        if len(t) != 2:
            erro(f"mapa: trecho fora do formato hh:mm:ss–hh:mm:ss: {c[0]}")
            return
        if t[0] != fim:
            erro(f"mapa: {c[0]}: {'buraco' if t[0] > fim else 'sobreposição'} de {abs(t[0] - fim):.3f} s antes do trecho")
        if not 0 < t[1] - t[0] <= TRECHO_MAX:
            erro(f"mapa: {c[0]}: trecho vazio, invertido ou acima de 5 min")
        fim = t[1]
    if fim != limites[1]:
        erro(f"mapa: termina a {abs(limites[1] - fim):.3f} s do fim da legenda")


def confere_aula(estudo, lnn, status, erro, aviso):
    arq = aula(estudo, lnn)
    ls = linhas(arq)
    if not ls:
        erro(f"{arq.name} não existe")
        return
    if not re.match(rf"# {lnn} — \S", ls[0]):
        erro(f"{arq.name}: a primeira linha não é `# {lnn} — <título>`")
    for campo in ("Fonte:", "Extraídos:"):
        if not any(l.startswith(campo) for l in ls):
            erro(f"{arq.name}: falta a linha `{campo}`")
    secoes = [re.sub(r"^##\s+(\d+\.\s*)?", "", l).strip() for l in ls if l.startswith("## ")]
    if [s for s in secoes if s in SECOES] != SECOES:
        erro(f"{arq.name}: seções faltando, repetidas ou fora de ordem (esperado: {', '.join(SECOES)})")
    confere_mapa(ls, erro)
    if status == "concluída" and not any(re.match(r"Omissões: \d+ vieram, \d+ entraram", l) for l in ls):
        aviso(f"{arq.name}: falta a linha `Omissões: <n> vieram, <n> entraram`")

    rodadas, ultimo = defaultdict(int), {}
    for c in tabela(linhas(estudo / "reasoning/reviews.md")):
        if len(c) < 4 or c[1] != lnn or not c[2].startswith("conferente"):
            continue
        ultimo[c[0]] = c[3]
        rodadas[c[0]] += "(operador)" not in c[2]
        if c[3] not in VEREDITOS:
            erro(f"reviews: {c[0]} em {lnn}: veredito desconhecido: {c[3]}")
    for i in sorted(i for i, q in rodadas.items() if q > 2):
        erro(f"reviews: {i} conferido {rodadas[i]} vezes em {lnn} (máximo 2, fora as do operador)")
    mapa = f"MAPA-{lnn}"
    if status == "concluída" and ultimo.get(mapa) != "SUSTENTA" and not any("aceito pelo operador:" in l for l in ls):
        erro(f"reviews: {lnn} concluída com {mapa} {ultimo.get(mapa, 'sem veredito')}")


def valida(estudo, lnn=None):
    saida = []
    erro, aviso = (lambda m: saida.append("erro: " + m)), (lambda m: saida.append("aviso: " + m))
    status, fontes = confere_indice(estudo, erro)
    ids = confere_registros(estudo, erro, aviso)
    confere_grafo(estudo, ids, erro, aviso)
    confere_citacoes(estudo, ids, status, fontes, erro)
    if lnn:
        if lnn not in status:
            erro(f"índice: {lnn} não existe")
        confere_aula(estudo, lnn, status.get(lnn), erro, aviso)
    else:
        confere_guia(estudo, ids, aviso)
    return saida


def main(argv):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8")  # no Windows, o padrão em pipe não é UTF-8
    if len(argv) not in (1, 2) or (len(argv) == 2 and not re.fullmatch(r"L\d{2,}", argv[1])):
        sys.exit(__doc__)
    estudo = Path(argv[0])
    if not (estudo / "courses/course-index.md").is_file() or not (estudo / ".git").exists():
        sys.exit(f"não é um estudo desta skill: {estudo}")
    saida = valida(estudo, *argv[1:])
    print("\n".join(saida) or "ok")
    sys.exit(any(l.startswith("erro") for l in saida))


if __name__ == "__main__":
    main(sys.argv[1:])
