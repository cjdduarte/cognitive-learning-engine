"""Roda com: python3 scripts/test_confere_juiz.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("confere_juiz.py")
MEMORIA = """# Conceitos

### CON-001 — Frete
HIPÓTESE: o frete é grátis acima de $100 [L08 02:00]
PROFESSOR (autor): o frete é grátis acima de $100; use `cupom` de 1% [L04 01:10]
FATO: um pacote custa R$ 100 por caixa \\| padrão [L04 01:20]
FATO: o “preço” sobe no feriado
FATO: o fim desta frase
continua aqui sem estatuto

## CON-002 — Caixa
- PROFESSOR (autor, opinião): use caixa pequena no início [L04 03:00]
- Conferência: contestado (CTR-001)

### LAC-001 — Horário
FATO: o autor não diz o horário

## Seção solta
FATO: texto depois de outro título
"""
RESPONDEDOR = """ID | resposta | IDs e estatutos citados
Q-001 | ... | CON-001 PROFESSOR
Q-002 | ... | CON-001 FATO
Q-003 | ... | CON-002 PROFESSOR
Q-004 | ... | LAC-001
Q-005 | ... | CON-001 FATO
Q-006 | ... | CON-001
Q-007 | ... | CON-001
Q-008 | ... | CON-001
Q-009 | ... | CON-001
Q-010 | ... | CON-001
Q-011 | ... | CON-001
Q-012 | ... | CON-002 PROFESSOR
"""
JUIZ = """Q-001 | certa |
- frete grátis acima de $100 com `cupom` de 1% → na resposta: sim → CON-001: "o frete é grátis acima de $100; use `cupom` de 1%"
- a loja é virtual → no enunciado
Q-002 | certa |
- pacote → na resposta: sim → CON-001: "R$  100 por CAIXA | padrão"
- preço → na resposta: sim → CON-001: "o "preço" sobe"
Q-003 | certa |
- caixa → na resposta: sim → CON-002: "caixa pequena"
Q-004 | certa |
- horário → na resposta: sim → LAC-001: "não diz o horário"
Q-005 | certa |
- frase → na resposta: sim → CON-001: "frase continua aqui"
Q-006 | certa |
- preço → na resposta: não → sem trecho
Q-007 | errada | contradiz CON-001
- pacote → na resposta: sim → CON-001: "custa R$ 100"
Q-008 | errada |
- pacote → na resposta: sim → CON-001: "custa R$ 100"
Q-009 | certa |
- caixa → na resposta: sim → CON-002: "caixa pequena"
Q-009 | certa |
Q-010 | certa |
- pacote → na resposta: sim → CON-001: "texto depois de outro título"
Q-012 | certa |
- pacote → na resposta: sim → CON-001: "custa R$ 100"
Q-099 | certa |
- x → na resposta: sim → CON-001: "pacote"
"""


with tempfile.TemporaryDirectory() as d:
    Path(d, "memoria", "k").mkdir(parents=True)
    Path(d, "memoria", "k", "concepts.md").write_text(MEMORIA, encoding="utf-8")
    Path(d, "r.md").write_text(RESPONDEDOR, encoding="utf-8")
    Path(d, "j.md").write_text(JUIZ, encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(Path(d, "memoria")), str(Path(d, "r.md")), str(Path(d, "j.md"))],
                       capture_output=True, encoding="utf-8", check=True,
                       env={**os.environ, "PYTHONIOENCODING": "cp1252"})  # codificação padrão em pipe no Windows
    got = r.stdout.strip().split("\n")

assert got == [
    "Q-001 ok certa 2 itens",  # $ e crase lidos de arquivo; vale a linha PROFESSOR, não a 1ª (HIPÓTESE); fato no enunciado
    "Q-002 ok certa 2 itens",  # espaços, caixa, \\| e aspas curvas normalizados
    "Q-003 inválida: CON-002: registro com Conferência:",
    "Q-004 inválida: LAC-001: lacuna não sustenta",
    "Q-005 inválida: CON-001: trecho fora do registro",  # trecho que atravessa linhas não vale
    "Q-006 inválida: certa com fato faltando",
    "Q-007 ok errada 1 itens",
    "Q-008 inválida: errada sem fato faltante nem condição",
    "Q-009 inválida: nota repetida",
    "Q-010 inválida: CON-001: trecho fora do registro",  # o bloco termina em qualquer título
    "Q-011 inválida: sem nota do juiz",
    "Q-012 inválida: CON-001 não citado pelo respondedor",
    "Q-099 desconhecido",
], got
print("ok")
