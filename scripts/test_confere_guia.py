"""Roda com: python3 scripts/test_confere_guia.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from confere_guia import confere  # noqa: E402

BOM = """<nav><a href="#resumo">a</a><a href="#p1">b</a><a href="#aberto">c</a><a href="#glossario">d</a></nav><main>
<section id="resumo"><h2>1. Resumo</h2><p>Vale 10.<a class="fonte" data-ev="L01 00:10" href="a%20b.mp4#t=10">aula 1</a></p></section>
<section id="p1" data-ids="CON-001 CON-002"><h2>2. Frete</h2><p>Vale 10.<span class="fonte" data-ev="L01 00:10; L01 00:20">aula 1</span></p>
<table><tr><td>a</td><td>b</td><td>c</td></tr></table><div class="fazer" id="G01" data-ids="MET-001"><p class="precisa">x</p><ol><li class="nossa">Pese</li></ol><pre>a {{1,2}

    b</pre><p>x.py</p><p class="pronto">y</p></div>
<aside class="nossa"><b>Leitura nossa</b>x</aside></section>
<section id="aberto"><h2>3. Aberto</h2><ul><li data-id="LAC-001">Prazo</li></ul></section>
<section id="glossario"><h2>4. Glossário</h2><dl><dt>x</dt><dd>y</dd></dl></section></main>"""

# (texto antigo, texto novo, problema esperado)
CASOS = [
    ('data-ev="L01 00:10" ', "", "erro: resumo: fonte sem data-ev"),
    ("L01 00:20", "L01 09:99", "erro: p1: [L01 09:99] não está em nenhum registro"),
    ("L01 00:20", "L01 00:30", "aviso: p1: [L01 00:30] só está em registro com linha Conferência:"),
    (' data-id="LAC-001"', "", "erro: aberto: item sem data-id: Prazo"),
    ("LAC-001", "LAC-009", "erro: cita LAC-009, que não existe"),
    ("LAC-001", "MET-001", "erro: aberto: MET-001 não é LAC nem CTR: Prazo"),
    ('class="nossa"', "", "erro: p1: caixa sem dizer se é `nossa` ou `fora`"),
    ("<td>c</td>", "<td>c</td><td>d</td>", "aviso: p1: tabela com 4 colunas"),
    ('<section id="p1" data-ids="CON-001 CON-002">', '<section id="outra">', "erro: partes fora do padrão: resumo outra aberto glossario"),
    (' data-ids="CON-001 CON-002"', "", "erro: p1: parte sem data-ids"),
    ("CON-001 CON-002", "CON-001", "aviso: 1 CON ou TEO em nenhum quadro ou parte nem em `fora`: CON-002"),
    ('<a href="#p1">b</a>', "", "erro: o índice não lista as partes na ordem"),
    ("a%20b.mp4", "c.mp4", "erro: arquivo que não existe: c.mp4"),
    ("Prazo", "{{a escrever}}", "erro: 1 campo(s) do modelo por preencher"),
    ("    b</pre>", "  b</pre>", "erro: codigo/x.py: nenhum <pre> é igual ao arquivo inteiro"),
    ('class="fazer"', "", "erro: nenhum quadro `class=\"fazer\"`"),
    ('data-ids="MET-001"', 'data-ids="MET-001 CON-002"', "aviso: G01: usa CON-002, com linha Conferência:, e não diz `não conferido`"),
    ("Pese</li>", 'Pese<span class="fonte" data-ev="L01 00:30">aula 1</span></li>', "aviso: G01: [L01 00:30] só está em registro com linha Conferência:"),
    (' class="pronto"', "", "erro: G01: quadro sem `pronto`"),
    ('id="G01"', 'id="G02"', "erro: quadros fora da sequência G01, G02…: G02"),
    (' data-ids="MET-001"', "", "erro: G01: quadro sem data-ids"),
    ('data-ids="MET-001"', 'data-ids="CON-001"', "erro: 1 MET em nenhum quadro ou parte nem em `fora`: MET-001"),
    ('<li class="nossa">', "<li>", "aviso: G01: nenhum passo com fonte nem `nossa`; valor, condição ou decisão tem de dizer de onde vem"),
    ('<section id="glossario">', '<section id="fora"><ul><li data-id="MET-001">x</li></ul></section><section id="glossario">',
     "erro: o índice não lista as partes na ordem"),
]

with tempfile.TemporaryDirectory() as pasta:
    base = Path(pasta)
    (base / "knowledge").mkdir()
    (base / "reasoning").mkdir()
    (base / "a b.mp4").touch()
    (base / "knowledge/methods.md").write_text("### MET-001 — Frete\nPROFESSOR: vale 10 [L01 00:10]\n", encoding="utf-8")
    (base / "knowledge/concepts.md").write_text(
        "### CON-001 — Caixa\nFATO: pequena [L01 00:20]\n### CON-002 — Peso\nFATO: 3 [L01 00:30]\nConferência: não conferido\n",
        encoding="utf-8")
    (base / "reasoning/open-questions.md").write_text("### LAC-001 — Prazo\nnão diz\n", encoding="utf-8")
    (base / "codigo").mkdir()
    (base / "codigo/x.py").write_text("a {{1,2}\n\n    b\n", encoding="utf-8")
    saida, pag = confere(BOM, base, base)
    assert saida == [], saida
    # --texto, como sai impresso: recuo do código, numeração, registros e fim das caixas
    (base / "guia.html").write_text(BOM, encoding="utf-8")
    roda = lambda *a: subprocess.run([sys.executable, "-B", str(RAIZ / "scripts/confere_guia.py"), pasta, *a],
                                     capture_output=True, encoding="utf-8")
    assert roda().stdout == "ok\n", roda()
    tudo, g01 = roda("--texto").stdout, roda("--texto", "G01").stdout
    assert "Vale 10. [L01 00:10] [L01 00:20]" in tudo and "### resumo (conferir)" in tudo, tudo
    assert g01.split("\n\n", 1)[1].startswith("### G01 (conferir) — registros: MET-001\n") and "resumo" not in g01, g01
    assert "\n1. <nossa> Pese\na {{1,2}\n    b\n" in g01, g01
    assert "<caixa nossa> Leitura nossax </caixa>" in tudo.split("### G01")[0], tudo
    # --registros: nome e localizadores só do que as unidades pedidas citam
    assert "Registros citados" not in tudo, tudo
    assert roda("--registros", "--texto", "G01").stdout.endswith("(só leitura)\n\nMET-001 — Frete [L01 00:10]\n")
    assert "CON-002 — Peso [L01 00:30]\n" in roda("--registros", "--texto").stdout
    # --leitor: o mesmo texto e as mesmas fontes, sem código de registro nem `(conferir)`
    assert "(LAC-001) Prazo" in tudo, tudo
    lido = roda("--leitor", "--texto").stdout
    assert "- Prazo" in lido and "Vale 10. [L01 00:10] [L01 00:20]" in lido and "### G01\n" in lido, lido
    assert not any(x in lido for x in ("LAC-001", "MET-001", "(conferir)")), lido
    # o `não conferido` escrito no quadro vale para a fonte que está nele
    com = BOM.replace("Pese</li>", 'Pese (não conferido)<span class="fonte" data-ev="L01 00:30">aula 1</span></li>')
    assert confere(com, base, base)[0] == [], confere(com, base, base)[0]
    # código do estudo que não está na página é sempre erro; o da fonte que a página não cita, aviso; binário, erro legível
    (base / "codigo/estudo").mkdir()
    (base / "codigo/estudo/y.py").write_text("c\n", encoding="utf-8")
    (base / "codigo/z.py").write_text("d\n", encoding="utf-8")
    (base / "codigo/w.mq5").write_text("e\n", encoding="utf-16")
    saida = roda().stdout
    assert "erro: codigo/estudo/y.py: nenhum" in saida and "aviso: codigo/z.py: nenhum" in saida, saida
    assert "erro: codigo/w.mq5: não é texto UTF-8" in saida, saida
    for f in ("estudo/y.py", "z.py", "w.mq5"):
        (base / "codigo" / f).unlink()
    assert roda("--texto", "G77").returncode == 1
    for velho, novo, esperado in CASOS:
        assert velho in BOM, velho
        saida, _ = confere(BOM.replace(velho, novo), base, base)
        assert esperado in saida, (esperado, saida)
    modelo = (RAIZ / "modelo/guia.html").read_text(encoding="utf-8")
    saida, pag = confere(modelo, base, base)
    assert not [s for s in saida if "padrão" in s or "índice" in s or "âncora" in s], saida
print("ok")
