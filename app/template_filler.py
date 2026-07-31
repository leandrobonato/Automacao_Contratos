"""Preenchimento de templates Word (.docx) a partir de um dicionário de dados.

Usa python-docx. Placeholders no template devem estar no formato {{chave}}.
"""
from pathlib import Path
from typing import Dict

from docx import Document
from docx.text.paragraph import Paragraph


def _replace_in_paragraph(paragraph: Paragraph, context: Dict[str, str]) -> None:
    """Substitui placeholders em um parágrafo, mesmo quando o Word divide
    o texto em múltiplos `runs` (comum quando o template foi editado manualmente).
    """
    full_text = "".join(run.text for run in paragraph.runs)
    if "{{" not in full_text:
        return

    for chave, valor in context.items():
        full_text = full_text.replace(f"{{{{{chave}}}}}", str(valor))

    if not paragraph.runs:
        return

    paragraph.runs[0].text = full_text
    for run in paragraph.runs[1:]:
        run.text = ""


def _replace_in_tables(document: Document, context: Dict[str, str]) -> None:
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    _replace_in_paragraph(paragraph, context)


def fill_template(template_path: Path, output_path: Path, context: Dict[str, str]) -> Path:
    """Preenche um template .docx com os valores de `context` e salva o resultado.

    Retorna o caminho do arquivo .docx gerado.
    """
    document = Document(str(template_path))

    for paragraph in document.paragraphs:
        _replace_in_paragraph(paragraph, context)

    _replace_in_tables(document, context)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output_path))
    return output_path
