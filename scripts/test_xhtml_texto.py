"""Roda com: python3 scripts/test_xhtml_texto.py"""
import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("xhtml_texto.py")
XHTML = """<html><head><title>Livro</title><style>p{color:red}</style></head><body>
<h2><a id="c1"></a>Capítulo 1</h2>
<p><span class="cap">T</span>his has 10<sup>6</sup> m<sup>2</sup> and H<sub>2</sub>O.<br/>Next line &amp; more.</p>
<img src='../images/a%20b.png'/><svg><image xlink:href="../images/c.svg"/></svg>
<pre><code>def f(a):
    if a:
        return 1  # comentário
# fim
</code></pre>
<p>Fração: <math><mfrac><mi>A</mi><mi>B</mi></mfrac></math>.</p>
<h2 id="c2">Capítulo 2</h2><p>O “fim” → outro.</p><img src="../images/d.png"/>
</body></html>"""
WINDOWS = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # codificação padrão em pipe no Windows


def roda(*args, xhtml=XHTML):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], input=xhtml, capture_output=True, encoding="utf-8",
                       env=WINDOWS, check=True)
    return r.stdout


cap1 = roda("c1", "c2")
assert cap1.startswith("## Capítulo 1\n"), cap1  # âncora dentro do título
assert "This has 10^6 m^2 and H_2O." in cap1, cap1
assert "Next line & more." in cap1.splitlines(), cap1  # <br> vira quebra
assert "Livro" not in cap1 and "color" not in cap1, cap1  # <head> fora
assert "    def f(a):\n        if a:\n            return 1  # comentário\n    # fim" in cap1, cap1
assert "[fórmula: ver original]" in cap1, cap1
assert "Capítulo 2" not in cap1, cap1
assert not [l for l in cap1.splitlines() if l.startswith("#") and l != "## Capítulo 1"], cap1

assert roda("--imagens", "c1", "c2") == "../images/a b.png\n../images/c.svg\n"
assert roda("--imagens", "c2", "") == "../images/d.png\n"
assert roda("c2", "").startswith("## Capítulo 2\nO “fim” → outro.")

EXTRA = """<body><pre># no início
x = 1</pre>
<h2 id="m">
  Capítulo <span>3</span><br/>Parte A
</h2>
<p>Razão <m:math xmlns:m="http://www.w3.org/1998/Math/MathML"><m:mfrac><m:mi>A</m:mi><m:mi>B</m:mi></m:mfrac></m:math>.</p>
<ul><li>Item<ul><li>Sub</li></ul></li></ul>
<svg><use href="fig.svg#parte"/></svg><img src="fig&amp;1.jpg"/>
<p># 1 da lista</p><img alt="a>b" src="https://x.com/y.png"/>
</body>"""
r = roda("", "", xhtml=EXTRA)
assert r.startswith("    # no início\n    x = 1\n"), r  # <pre> no começo mantém o recuo
assert "\n## Capítulo 3 Parte A\n" in r, r  # título em várias linhas
assert "Razão [fórmula: ver original]." in r, r  # MathML com prefixo
assert "\nItem\nSub\n" in r, r  # lista aninhada não gruda
assert "\n\\# 1 da lista\n" in r, r  # "#" de parágrafo não parece título
assert 'b"' not in r, r  # ">" dentro de aspas não corta a tag
r = roda("--imagens", "", "", xhtml=EXTRA)
assert r == "fig.svg\nfig&1.jpg\n", r  # fragmento e entidade
print("ok")
