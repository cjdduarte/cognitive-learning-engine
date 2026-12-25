"""Roda com: python3 scripts/test_valida_estudo.py"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts/valida_estudo.py"
sys.path.insert(0, str(RAIZ / "scripts"))
from valida_estudo import SECOES  # noqa: E402

LICAO = "# L01 — Fretes\n\nFonte: a.srt (sha256 abc)\nExtraídos: nenhum\n\n" + "".join(
    f"## {i}. {s}\n\nnenhum\n\n" for i, s in enumerate(SECOES[:-1], 1)) + """Omissões: 2 vieram, 1 entraram; recusada: já em CON-001

## Mapa de cobertura

Limites: 00:00:01.500–00:07:00 (SRT)

| Trecho | Tela ou seção | IDs ou motivo |
|---|---|---|
| 00:00:01.500–00:05:00 | gráfico | CON-001 |
| 00:05:00–00:07:00 | gráfico | sem conteúdo novo: encerramento |
"""


WINDOWS = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # codificação padrão em pipe no Windows


def roda(estudo, *args):
    r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(estudo), *args], capture_output=True, encoding="utf-8",
                       env=WINDOWS)
    return r.returncode, r.stdout


def acrescenta(arq, texto):
    arq.write_text(arq.read_text(encoding="utf-8") + texto, encoding="utf-8")


def cria(pasta):
    e = Path(pasta, "estudo")
    shutil.copytree(RAIZ / "template", e)
    (e / ".git").mkdir()
    acrescenta(e / "courses/course-index.md", "| L01 | a \\| b.srt | — | — | concluída |\n")
    acrescenta(e / "knowledge/concepts.md", "\n### CON-001 — Frete\nFATO: vale 10 [L01 00:10]\nConferência: contestado (CTR-001)\n"
                                            "\n## CON-002 — Caixa\n- PROFESSOR (autor): pequena [L01 00:20]\n")
    acrescenta(e / "knowledge/connections.md", "\n### REL-001 — Frete e caixa\nINFERÊNCIA: ligados (CON-001, CON-002)\n")
    acrescenta(e / "reasoning/contradictions.md", "\n### CTR-001 — Valor do frete\nFATO: 1 ou 10 [L01 00:12]\n")
    acrescenta(e / "memory/knowledge-graph.md", "\nCON-001 --aplicação--> CON-002 (REL-001)\nCON-001 | Frete | x | y\n"
                                                "CON-002 | Caixa | x | y\nCTR-001 | Valor | x | y\n")
    acrescenta(e / "reasoning/reviews.md", "| MAPA-L01 | L01 | conferente | NÃO SUSTENTA | x | y |\n"
                                           "| MAPA-L01 | L01 | conferente (extra) [a/b-1] | SUSTENTA | x | y |\n")
    (e / "courses/lesson-001.md").write_text(LICAO, encoding="utf-8")
    return e


INDICE, CON, GRAFO, REV, LIC = ("courses/course-index.md", "knowledge/concepts.md", "memory/knowledge-graph.md",
                                "reasoning/reviews.md", "courses/lesson-001.md")
# (arquivo, texto antigo ou None para acrescentar, texto novo, erro esperado)
CASOS = [
    (CON, None, "\n### CON-001 — Outro\n", "CON-001 já existe"),
    (CON, None, "\n### MET-001 — Método\n", "MET-001 deveria estar em knowledge/methods.md"),
    (CON, "contestado (CTR-001)", "contestado", "linha Conferência: fora do formato"),
    (CON, "FATO: vale 10", "FATO: vale 10, ver LAC-009", "cita LAC-009, que não existe"),
    (CON, "[L01 00:10]", "[L07 00:10]", "evidência em L07"),
    (CON, "[L01 00:10]", "[B1 p.3]", "evidência em B1"),
    (CON, "FATO: vale 10", "FATO: vale 10, em `codigo/a.py`", "cita codigo/a.py, que não existe"),
    (CON, "FATO: vale 10", "FATO: vale 10 [EXT: contas/frete.py em 2026-12-25]", "cita contas/frete.py, que não existe"),
    (GRAFO, "CTR-001 | Valor | x | y\n", "", "CTR-001 sem nó"),
    (GRAFO, None, "LAC-001 | x | y | z\n", "nó LAC-001 sem registro"),
    (GRAFO, None, "CON-002 | x | y | z\n", "nó CON-002 repetido"),
    (GRAFO, None, "CON-001 --x--> CON-009\n", "aresta cita CON-009"),
    (GRAFO, None, "CON-001 -> CON-002\n", "aresta fora do formato"),
    (INDICE, "| concluída |", "| feita |", "status desconhecido: feita"),
    (INDICE, "| concluída |", "| aguardando operador |", "sem a linha **Aguardando L01:**"),
    (INDICE, None, "| L02 | c.srt | — | — | concluída |\n", "L02 concluída sem lesson-002.md"),
    (INDICE, None, "| L01 | c.srt | — | — | pendente |\n", "L01 repetida"),
    (INDICE, None, "| L02 | c | — | — | em andamento |\n| L03 | d | — | — | em andamento |\n", "mais de uma aula em andamento"),
    (LIC, "| 00:05:00–", "| 00:05:02–", "buraco de 2.000 s"),
    (LIC, "| 00:05:00–", "| 00:04:59–", "sobreposição de 1.000 s"),
    (LIC, "00:05:00", "00:05:02", "acima de 5 min"),
    (LIC, "–00:07:00 (SRT)", "–00:07:03.25 (SRT)", "termina a 3.250 s"),
    (LIC, "sem conteúdo novo: encerramento", "encerramento", "sem ID nem"),
    (LIC, "## 7. Lacunas\n", "", "seções faltando"),
    (LIC, "Extraídos: nenhum\n", "", "falta a linha `Extraídos:`"),
    (REV, "| SUSTENTA |", "| PARCIAL |", "L01 concluída com MAPA-L01 PARCIAL"),
    (REV, "| SUSTENTA |", "| OK |", "veredito desconhecido: OK"),
    (REV, None, "| MAPA-L01 | L01 | conferente (retomada) | SUSTENTA | x | y |\n", "MAPA-L01 conferido 3 vezes"),
]

with tempfile.TemporaryDirectory() as d:
    e = cria(d)
    assert roda(e, "L01") == (0, "ok\n"), roda(e, "L01")
    for arq, velho, novo, esperado in CASOS:
        antes = (e / arq).read_text(encoding="utf-8")
        if velho is None:
            acrescenta(e / arq, novo)
        else:
            assert velho in antes, velho
            (e / arq).write_text(antes.replace(velho, novo), encoding="utf-8")
        cod, saida = roda(e, "L01")
        assert cod == 1 and esperado in saida, (esperado, cod, saida)
        (e / arq).write_text(antes, encoding="utf-8")

    # rodada do operador não conta no máximo de duas; mapa aceito pelo operador fecha a aula
    acrescenta(e / REV, "| MAPA-L01 | L01 | conferente (operador) [a/b-1] | NÃO SUSTENTA | x | y |\n")
    acrescenta(e / LIC, "\naceito pelo operador: basta\n")
    assert roda(e, "L01") == (0, "ok\n"), roda(e, "L01")
    # aula concluída sem a contagem de omissões é aviso
    antes = (e / LIC).read_text(encoding="utf-8")
    (e / LIC).write_text(antes.replace("Omissões: 2 vieram", "Omissões: algumas"), encoding="utf-8")
    cod, saida = roda(e, "L01")
    assert cod == 0 and "falta a linha `Omissões:" in saida, (cod, saida)
    (e / LIC).write_text(antes, encoding="utf-8")
    # falta de evidência é aviso, não erro
    acrescenta(e / CON, "FATO: solto\n")
    cod, saida = roda(e)
    assert cod == 0 and "afirmação sem evidência" in saida, (cod, saida)
    # guia: guia.md antigo é só aviso; guia.html é conferido, mas só na conferência do estudo inteiro; os dois juntos, erro
    acrescenta(e / "knowledge/methods.md", "\n### MET-001 — Calcular o frete\nFATO: x [L01 00:30]\n")
    acrescenta(e / GRAFO, "MET-001 | Frete | x | y\n")
    assert "guia:" not in roda(e)[1]
    (e / "guia.md").write_text("## G01 — Frete\n", encoding="utf-8")
    cod, saida = roda(e)
    assert cod == 0 and "aviso: guia: guia.md é do formato anterior" in saida, (cod, saida)
    (e / "guia.html").write_text("<main></main>", encoding="utf-8")
    cod, saida = roda(e)
    assert cod == 1 and "erro: guia: guia.md e guia.html juntos" in saida, (cod, saida)
    antes = (e / INDICE).read_text(encoding="utf-8")
    acrescenta(e / INDICE, "\n**Em andamento:** guia (conferir)\n")
    assert "aviso: guia: guia.md e guia.html juntos" in roda(e)[1], roda(e)
    (e / INDICE).write_text(antes, encoding="utf-8")
    assert "erro: guia: partes fora do padrão" in saida and "erro: guia: 1 MET em nenhum quadro" in saida, saida
    assert "guia:" not in roda(e, "L01")[1]
    (e / "guia.md").unlink()
    (e / "guia.html").unlink()
    # arquivo de codigo/ que existe não é erro, nem com ponto final depois do nome; contas/ de um projeto analisado, também não
    (e / "codigo").mkdir()
    (e / "codigo/a.py").write_text("frete = 10  # [L01 00:10]\n", encoding="utf-8")
    (e / "codigo/estudo").mkdir()
    (e / "codigo/estudo/b.py").write_text("frete = 11\n", encoding="utf-8")
    acrescenta(e / CON, "FATO: ver codigo/a.py e codigo/estudo/b.py, e src/contas/models.py:42. [L01 00:10]\n")
    assert roda(e)[0] == 0, roda(e)
    # livro: mapa por seção, sem tempos
    livro = LICAO.split("Limites:")[0] + "Limites: de Intro a Fim\n\n| Trecho | T | IDs |\n|---|---|---|\n| Intro | — | CON-001 |\n"
    (e / LIC).write_text(livro + "\naceito pelo operador: basta\n", encoding="utf-8")
    assert roda(e, "L01")[0] == 0, roda(e, "L01")
    shutil.rmtree(e / ".git")
    assert roda(e)[0] == 1
print("ok")
