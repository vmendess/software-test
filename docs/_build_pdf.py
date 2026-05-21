"""
Gera o PDF do relatório técnico a partir do Markdown.

Uso:
    python docs/_build_pdf.py

Converte ``docs/RELATORIO_TECNICO_SEGURANCA.md`` em
``docs/RELATORIO_TECNICO_SEGURANCA.pdf`` usando markdown + xhtml2pdf.
Glifos sem cobertura na fonte base (setas, travessões) são
normalizados para ASCII, preservando os acentos do português.
"""

from pathlib import Path

import markdown
from xhtml2pdf import pisa

BASE = Path(__file__).resolve().parent
MD = BASE / "RELATORIO_TECNICO_SEGURANCA.md"
PDF = BASE / "RELATORIO_TECNICO_SEGURANCA.pdf"

# Normalização de glifos não cobertos pela fonte Helvetica base.
SUBSTITUICOES = {
    "—": "-",
    "–": "-",
    "→": "->",
    "≥": ">=",
    "≤": "<=",
    "“": '"',
    "”": '"',
    "‘": "'",
    "’": "'",
    "…": "...",
    "•": "-",
    "✅": "[OK]",
    "⚠️": "(!)",
}

CSS = """
@page { size: A4; margin: 1.8cm 1.6cm; }
body { font-family: Helvetica, Arial, sans-serif; font-size: 9.5pt;
       color: #1a1a1a; line-height: 1.45; }
h1 { font-size: 16pt; border-bottom: 2px solid #333; padding-bottom: 4px; }
h2 { font-size: 13pt; margin-top: 16px; border-bottom: 1px solid #999;
     padding-bottom: 2px; }
h3 { font-size: 11pt; margin-top: 12px; color: #222; }
h4 { font-size: 10pt; margin-top: 10px; color: #333; }
table { border-collapse: collapse; width: 100%; margin: 8px 0;
        font-size: 8.5pt; }
th, td { border: 0.5px solid #888; padding: 3px 5px; text-align: left;
         vertical-align: top; }
th { background-color: #ececec; font-weight: bold; }
code { font-family: Courier, monospace; font-size: 8.5pt;
       background-color: #f2f2f2; }
pre { background-color: #f2f2f2; border: 0.5px solid #ccc; padding: 6px;
      font-family: Courier, monospace; font-size: 8pt; }
blockquote { border-left: 3px solid #999; margin-left: 0; padding-left: 10px;
             color: #444; }
hr { border: none; border-top: 1px solid #bbb; }
"""


def main() -> int:
    """Lê o Markdown, gera o HTML e renderiza o PDF. Retorna 0 em sucesso."""
    texto = MD.read_text(encoding="utf-8")
    for origem, destino in SUBSTITUICOES.items():
        texto = texto.replace(origem, destino)

    corpo = markdown.markdown(
        texto, extensions=["tables", "fenced_code", "sane_lists"]
    )
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{corpo}</body></html>"

    with PDF.open("wb") as saida:
        resultado = pisa.CreatePDF(html, dest=saida, encoding="utf-8")

    if resultado.err:
        print(f"ERRO: {resultado.err} problema(s) na geração do PDF.")
        return 1
    print(f"PDF gerado: {PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
