import io
import re
import zipfile
import zlib
from xml.sax.saxutils import escape as xml_escape

from utils.rich_text_utils import normalizar_spans

_RE_INVALID_FILENAME = re.compile(r'[\\/:*?"<>|\x00-\x1f]+')
_RE_XML_INVALID = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_RE_TOKEN_WRAP = re.compile(r"\S+|\s+")

_DOCX_CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

_DOCX_ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

_DOCX_DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>"""

_MAPA_ALIGN_DOCX = {
    "left": "left",
    "center": "center",
    "right": "right",
    "justify": "both",
}

_FONTES_PDF = {
    (False, False): "F1",  # Helvetica
    (True, False): "F2",   # Helvetica-Bold
    (False, True): "F3",   # Helvetica-Oblique
    (True, True): "F4",    # Helvetica-BoldOblique
}

# Larguras exatas (em 1/1000 em) da fonte Helvetica (WinAnsi / cp1252 bytes 32..255)
_HELV_REG_WIDTHS = (
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584, 556,
    556, 556, 222, 556, 333, 1000, 556, 556, 333, 1000, 667, 333, 1000, 556, 611, 556,
    556, 222, 222, 333, 333, 350, 556, 1000, 333, 1000, 500, 333, 944, 556, 500, 667,
    278, 333, 556, 556, 556, 556, 260, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    400, 584, 333, 333, 333, 556, 537, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    667, 667, 667, 667, 667, 667, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    556, 556, 556, 556, 556, 556, 889, 500, 556, 556, 556, 556, 278, 278, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 584, 611, 556, 556, 556, 556, 500, 556, 500,
)

_HELV_BLD_WIDTHS = (
    278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611,
    975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556,
    333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
    611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584, 556,
    556, 556, 278, 556, 500, 1000, 556, 556, 333, 1000, 667, 333, 1000, 556, 611, 556,
    556, 278, 278, 500, 500, 350, 556, 1000, 333, 1000, 556, 333, 944, 556, 500, 667,
    278, 333, 556, 556, 556, 556, 280, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    400, 584, 333, 333, 333, 611, 556, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    722, 722, 722, 722, 722, 722, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    556, 556, 556, 556, 556, 556, 889, 556, 556, 556, 556, 556, 278, 278, 278, 278,
    611, 611, 611, 611, 611, 611, 611, 584, 611, 611, 611, 611, 611, 556, 611, 556,
)


def gerar_nome_arquivo(titulo: str, extensao: str) -> str:
    """Gera um nome de arquivo seguro a partir do título do documento."""
    limpo = _RE_INVALID_FILENAME.sub("", (titulo or "")).strip()
    limpo = re.sub(r"\s+", "_", limpo)[:80].strip("._")
    if not limpo:
        limpo = "documento"
    ext = extensao.lstrip(".").lower()
    return f"{limpo}.{ext}"


def _extrair_runs_linha(
    texto: str,
    spans_norm: list[dict],
    inicio: int,
    fim: int,
    default_size: int,
    default_bold: bool,
    default_italic: bool,
    default_underline: bool,
) -> list[dict]:
    if inicio >= fim:
        return []

    pontos = sorted(
        {inicio, fim}
        | {
            p
            for sp in spans_norm
            for p in (sp["start"], sp["end"])
            if inicio < p < fim
        }
    )

    runs: list[dict] = []
    for i in range(len(pontos) - 1):
        a, b = pontos[i], pontos[i + 1]
        if a >= b:
            continue
        est_size = default_size
        est_bold = default_bold
        est_italic = default_italic
        est_underline = default_underline
        for sp in spans_norm:
            if sp["start"] <= a and sp["end"] >= b:
                if sp.get("size") is not None:
                    est_size = int(sp["size"])
                if sp.get("bold") is not None:
                    est_bold = bool(sp["bold"])
                if sp.get("italic") is not None:
                    est_italic = bool(sp["italic"])
                if sp.get("underline") is not None:
                    est_underline = bool(sp["underline"])
        runs.append(
            {
                "text": texto[a:b],
                "size": est_size,
                "bold": est_bold,
                "italic": est_italic,
                "underline": est_underline,
            }
        )
    return runs


def extrair_paragrafos_formatados(
    conteudo: str,
    spans: list[dict],
    base_size: int = 16,
    base_bold: bool = False,
    base_italic: bool = False,
    base_underline: bool = False,
) -> list[dict]:
    """Converte conteúdo + spans do editor em uma lista estruturada de parágrafos."""
    texto = conteudo or ""
    if not texto:
        return []

    spans_norm = normalizar_spans(spans, len(texto))
    paragrafos: list[dict] = []
    offset = 0

    for linha in texto.splitlines(keepends=True):
        linha_inicio = offset
        offset += len(linha)

        sem_quebra = linha.rstrip("\r\n")
        if sem_quebra.strip() == "---":
            paragrafos.append({"tipo": "divider", "runs": []})
            continue

        pular = 0
        tipo = "paragraph"
        line_size = base_size
        line_bold = base_bold
        line_italic = base_italic

        if sem_quebra.startswith("# "):
            tipo = "heading"
            pular = 2
            line_size = max(base_size + 6, 22)
            line_bold = True
        elif sem_quebra.startswith("> "):
            tipo = "quote"
            pular = 2
            line_italic = True

        conteudo_inicio = min(linha_inicio + pular, linha_inicio + len(sem_quebra))
        conteudo_fim = linha_inicio + len(sem_quebra)
        runs = _extrair_runs_linha(
            texto,
            spans_norm,
            conteudo_inicio,
            conteudo_fim,
            line_size,
            line_bold,
            line_italic,
            base_underline,
        )
        paragrafos.append({"tipo": tipo, "runs": runs})

    return paragrafos


# ==============================================================================
# Exportação Word (.docx) em Python puro (OOXML)
# ==============================================================================


def _limpar_xml(texto: str) -> str:
    return xml_escape(_RE_XML_INVALID.sub("", texto or ""))


def _docx_run_xml(
    texto: str,
    *,
    size: int,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color_hex: str = "1A1A1A",
) -> str:
    half_pts = max(12, int(size) * 2)
    rpr = [
        '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>',
        f'<w:color w:val="{color_hex}"/>',
        f'<w:sz w:val="{half_pts}"/>',
        f'<w:szCs w:val="{half_pts}"/>',
    ]
    if bold:
        rpr.append("<w:b/>")
    if italic:
        rpr.append("<w:i/>")
    if underline:
        rpr.append('<w:u w:val="single"/>')
    seguro = _limpar_xml(texto)
    return f'<w:r><w:rPr>{"".join(rpr)}</w:rPr><w:t xml:space="preserve">{seguro}</w:t></w:r>'


def gerar_docx_bytes(
    titulo: str,
    conteudo: str,
    spans: list[dict],
    *,
    base_size: int = 16,
    base_bold: bool = False,
    base_italic: bool = False,
    base_underline: bool = False,
    align: str = "left",
) -> bytes:
    """Gera um documento Word (.docx) válido em memória preservando formatação."""
    jc_val = _MAPA_ALIGN_DOCX.get(align, "left")
    paragrafos_xml: list[str] = []

    titulo_limpo = (titulo or "").strip()
    if titulo_limpo:
        run_titulo = _docx_run_xml(titulo_limpo, size=22, bold=True, color_hex="141414")
        paragrafos_xml.append(
            "<w:p>"
            "<w:pPr>"
            '<w:spacing w:before="0" w:after="200"/>'
            '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="6" w:color="CCCCCC"/></w:pBdr>'
            f'<w:jc w:val="{jc_val}"/>'
            "</w:pPr>"
            f"{run_titulo}"
            "</w:p>"
        )

    paragrafos = extrair_paragrafos_formatados(
        conteudo, spans, base_size, base_bold, base_italic, base_underline
    )
    if not paragrafos:
        paragrafos = [{"tipo": "paragraph", "runs": []}]

    for p in paragrafos:
        tipo = p["tipo"]
        runs = p["runs"]

        if tipo == "divider":
            paragrafos_xml.append(
                "<w:p>"
                "<w:pPr>"
                '<w:spacing w:before="120" w:after="160"/>'
                '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="999999"/></w:pBdr>'
                "</w:pPr>"
                "</w:p>"
            )
            continue

        ppr_parts = [f'<w:jc w:val="{jc_val}"/>']
        cor_texto = "1A1A1A"
        if tipo == "heading":
            ppr_parts.append('<w:spacing w:before="180" w:after="100" w:line="276" w:lineRule="auto"/>')
        elif tipo == "quote":
            cor_texto = "4B2040"
            ppr_parts.append('<w:spacing w:before="100" w:after="120" w:line="276" w:lineRule="auto"/>')
            ppr_parts.append('<w:ind w:left="360"/>')
            ppr_parts.append(
                '<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="4B2040"/></w:pBdr>'
            )
        else:
            ppr_parts.append('<w:spacing w:before="0" w:after="120" w:line="288" w:lineRule="auto"/>')

        runs_xml = "".join(
            _docx_run_xml(
                r["text"],
                size=r["size"],
                bold=r["bold"],
                italic=r["italic"],
                underline=r["underline"],
                color_hex=cor_texto,
            )
            for r in runs
        )
        paragrafos_xml.append(f'<w:p><w:pPr>{"".join(ppr_parts)}</w:pPr>{runs_xml}</w:p>')

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        f'{"".join(paragrafos_xml)}'
        "<w:sectPr>"
        '<w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/>'
        "</w:sectPr>"
        "</w:body>"
        "</w:document>"
    )

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _DOCX_CONTENT_TYPES)
        zf.writestr("_rels/.rels", _DOCX_ROOT_RELS)
        zf.writestr("word/_rels/document.xml.rels", _DOCX_DOC_RELS)
        zf.writestr("word/document.xml", document_xml.encode("utf-8"))
    return buffer.getvalue()


# ==============================================================================
# Exportação PDF 1.4 em Python puro (A4, WinAnsi/cp1252, Justify e Spans)
# ==============================================================================


def _largura_texto_pdf(texto: str, size: int, bold: bool) -> float:
    tabela = _HELV_BLD_WIDTHS if bold else _HELV_REG_WIDTHS
    encoded = texto.encode("cp1252", errors="replace")
    total_em = sum(tabela[b - 32] if 32 <= b <= 255 else 556 for b in encoded)
    return (total_em / 1000.0) * size


def _escapar_pdf_literal(texto: str) -> bytes:
    encoded = texto.encode("cp1252", errors="replace")
    out = bytearray()
    for b in encoded:
        if b in (40, 41, 92):  # '(', ')', '\'
            out.append(92)
        out.append(b)
    return bytes(out)


def _quebrar_runs_em_linhas(runs: list[dict], max_width: float) -> list[list[dict]]:
    """Quebra uma lista de runs formatados em linhas visuais que cabem em max_width."""
    if not runs:
        return [[]]

    tokens: list[dict] = []
    for r in runs:
        for parte in _RE_TOKEN_WRAP.findall(r["text"]):
            tokens.append(
                {
                    "text": parte,
                    "is_space": parte.isspace(),
                    "size": r["size"],
                    "bold": r["bold"],
                    "italic": r["italic"],
                    "underline": r["underline"],
                    "width": _largura_texto_pdf(parte, r["size"], r["bold"]),
                }
            )

    if not tokens:
        return [[]]

    linhas: list[list[dict]] = []
    linha_atual: list[dict] = []
    largura_atual = 0.0

    for tok in tokens:
        if not linha_atual and tok["is_space"]:
            continue

        if linha_atual and not tok["is_space"] and (largura_atual + tok["width"] > max_width):
            while linha_atual and linha_atual[-1]["is_space"]:
                linha_atual.pop()
            if linha_atual:
                linhas.append(linha_atual)
            linha_atual = [tok]
            largura_atual = tok["width"]
        else:
            linha_atual.append(tok)
            largura_atual += tok["width"]

    while linha_atual and linha_atual[-1]["is_space"]:
        linha_atual.pop()
    if linha_atual:
        linhas.append(linha_atual)
    return linhas or [[]]


def _construir_pdf_bytes(paginas_streams: list[bytes]) -> bytes:
    """Empacota streams de página em um PDF 1.4 válido com tabela xref exata."""
    objetos: dict[int, bytes] = {}
    num_paginas = len(paginas_streams)

    # 1: Catalog, 2: Pages, 3..6: Fontes Type1 (WinAnsiEncoding para acentos PT-BR)
    objetos[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    kids_refs = " ".join(f"{7 + i * 2} 0 R" for i in range(num_paginas))
    objetos[2] = f"<< /Type /Pages /Kids [{kids_refs}] /Count {num_paginas} >>".encode("ascii")

    nomes_fontes = [
        "Helvetica",
        "Helvetica-Bold",
        "Helvetica-Oblique",
        "Helvetica-BoldOblique",
    ]
    for idx, base_font in enumerate(nomes_fontes, start=3):
        objetos[idx] = (
            f"<< /Type /Font /Subtype /Type1 /BaseFont /{base_font} /Encoding /WinAnsiEncoding >>"
        ).encode("ascii")

    font_dict = "<< /F1 3 0 R /F2 4 0 R /F3 5 0 R /F4 6 0 R >>"
    for i, stream_raw in enumerate(paginas_streams):
        page_id = 7 + i * 2
        content_id = page_id + 1
        compressed = zlib.compress(stream_raw)
        objetos[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] "
            f"/Resources << /Font {font_dict} >> /Contents {content_id} 0 R >>"
        ).encode("ascii")
        objetos[content_id] = (
            f"<< /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("ascii")
            + compressed
            + b"\nendstream"
        )

    buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: dict[int, int] = {}
    total_objs = max(objetos)
    for obj_id in range(1, total_objs + 1):
        offsets[obj_id] = len(buf)
        buf.extend(f"{obj_id} 0 obj\n".encode("ascii"))
        buf.extend(objetos[obj_id])
        buf.extend(b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {total_objs + 1}\n".encode("ascii"))
    buf.extend(b"0000000000 65535 f \n")
    for obj_id in range(1, total_objs + 1):
        buf.extend(f"{offsets[obj_id]:010d} 00000 n \n".encode("ascii"))

    buf.extend(
        (
            f"trailer\n<< /Size {total_objs + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(buf)


def gerar_pdf_bytes(
    titulo: str,
    conteudo: str,
    spans: list[dict],
    *,
    base_size: int = 16,
    base_bold: bool = False,
    base_italic: bool = False,
    base_underline: bool = False,
    align: str = "left",
) -> bytes:
    """Gera um PDF A4 em memória com suporte a acentos PT-BR, spans e alinhamentos."""
    page_w = 595.28
    page_h = 841.89
    margin_x = 54.0
    margin_top = 56.0
    margin_bottom = 54.0
    content_w = page_w - 2 * margin_x

    paginas_cmds: list[list[bytes]] = [[]]
    y = page_h - margin_top

    def nova_pagina():
        nonlocal y
        paginas_cmds.append([])
        y = page_h - margin_top

    def garantir_espaco(altura: float):
        if y - altura < margin_bottom:
            nova_pagina()

    def emitir_linha_tokens(
        tokens: list[dict],
        *,
        x_base: float,
        largura_disp: float,
        alinhamento_linha: str,
        justificar: bool,
        cor_rgb: str,
        quote_bar_x: float | None = None,
    ):
        nonlocal y
        max_sz = max((t["size"] for t in tokens), default=base_size)
        line_h = max_sz * 1.42
        garantir_espaco(line_h)

        cmds = paginas_cmds[-1]
        if quote_bar_x is not None:
            cmds.append(
                f"0.294 0.125 0.251 RG 2.4 w {quote_bar_x:.2f} {y - line_h + 2:.2f} m {quote_bar_x:.2f} {y - 2:.2f} l S".encode(
                    "ascii"
                )
            )

        if not tokens:
            y -= max(12.0, base_size * 0.9)
            return

        largura_tokens = sum(t["width"] for t in tokens)
        qtd_espacos = sum(1 for t in tokens if t["is_space"])
        extra_por_espaco = 0.0

        if justificar and qtd_espacos > 0 and largura_tokens < largura_disp:
            extra_por_espaco = (largura_disp - largura_tokens) / qtd_espacos
            x_cur = x_base
        elif alinhamento_linha == "center":
            x_cur = x_base + max(0.0, (largura_disp - largura_tokens) / 2.0)
        elif alinhamento_linha == "right":
            x_cur = x_base + max(0.0, largura_disp - largura_tokens)
        else:
            x_cur = x_base

        y_baseline = y - max_sz
        cmds.append(f"{cor_rgb} rg {cor_rgb} RG".encode("ascii"))

        # Sem justificação dinâmica, agrupa tokens consecutivos de mesmo estilo para kerning natural
        segmentos = tokens
        if extra_por_espaco == 0.0:
            agrupados: list[dict] = []
            for tok in tokens:
                chave = (tok["size"], tok["bold"], tok["italic"], tok["underline"])
                if (
                    agrupados
                    and not (tok["is_space"] and agrupados[-1]["is_space"])
                    and (
                        agrupados[-1]["size"],
                        agrupados[-1]["bold"],
                        agrupados[-1]["italic"],
                        agrupados[-1]["underline"],
                    )
                    == chave
                ):
                    agrupados[-1] = {
                        **agrupados[-1],
                        "text": agrupados[-1]["text"] + tok["text"],
                        "width": agrupados[-1]["width"] + tok["width"],
                        "is_space": agrupados[-1]["is_space"] and tok["is_space"],
                    }
                else:
                    agrupados.append(dict(tok))
            segmentos = agrupados

        for tok in segmentos:
            if tok["is_space"]:
                passo = tok["width"] + extra_por_espaco
                if tok["underline"]:
                    yu = y_baseline - 2.0
                    cmds.append(
                        f"0.8 w {x_cur:.2f} {yu:.2f} m {x_cur + passo:.2f} {yu:.2f} l S".encode(
                            "ascii"
                        )
                    )
                x_cur += passo
                continue

            font_name = _FONTES_PDF[(tok["bold"], tok["italic"])]
            lit = _escapar_pdf_literal(tok["text"])
            cmds.append(
                f"BT /{font_name} {tok['size']} Tf 1 0 0 1 {x_cur:.2f} {y_baseline:.2f} Tm (".encode(
                    "ascii"
                )
                + lit
                + b") Tj ET"
            )
            if tok["underline"]:
                yu = y_baseline - max(1.5, tok["size"] * 0.12)
                lw = max(0.7, tok["size"] * 0.06)
                cmds.append(
                    f"{lw:.2f} w {x_cur:.2f} {yu:.2f} m {x_cur + tok['width']:.2f} {yu:.2f} l S".encode(
                        "ascii"
                    )
                )
            x_cur += tok["width"]

        y -= line_h

    titulo_limpo = (titulo or "").strip()
    if titulo_limpo:
        titulo_runs = [
            {
                "text": titulo_limpo,
                "size": 20,
                "bold": True,
                "italic": False,
                "underline": False,
            }
        ]
        for ln in _quebrar_runs_em_linhas(titulo_runs, content_w):
            emitir_linha_tokens(
                ln,
                x_base=margin_x,
                largura_disp=content_w,
                alinhamento_linha=align,
                justificar=False,
                cor_rgb="0.08 0.08 0.08",
            )
        y -= 4.0
        paginas_cmds[-1].append(
            f"0.82 0.82 0.82 RG 0.9 w {margin_x:.2f} {y:.2f} m {page_w - margin_x:.2f} {y:.2f} l S".encode(
                "ascii"
            )
        )
        y -= 14.0

    paragrafos = extrair_paragrafos_formatados(
        conteudo, spans, base_size, base_bold, base_italic, base_underline
    )
    for p in paragrafos:
        tipo = p["tipo"]
        runs = p["runs"]

        if tipo == "divider":
            garantir_espaco(18.0)
            y_linha = y - 8.0
            paginas_cmds[-1].append(
                f"0.68 0.68 0.68 RG 0.8 w {margin_x:.2f} {y_linha:.2f} m {page_w - margin_x:.2f} {y_linha:.2f} l S".encode(
                    "ascii"
                )
            )
            y -= 18.0
            continue

        indent = 16.0 if tipo == "quote" else 0.0
        largura_p = content_w - indent
        cor_p = "0.294 0.125 0.251" if tipo == "quote" else "0.10 0.10 0.10"
        linhas_visuais = _quebrar_runs_em_linhas(runs, largura_p)

        for idx_ln, ln in enumerate(linhas_visuais):
            eh_ultima = idx_ln == len(linhas_visuais) - 1
            emitir_linha_tokens(
                ln,
                x_base=margin_x + indent,
                largura_disp=largura_p,
                alinhamento_linha=align,
                justificar=(align == "justify" and not eh_ultima),
                cor_rgb=cor_p,
                quote_bar_x=(margin_x + 4.0) if tipo == "quote" else None,
            )

        y -= 4.0

    # Rodapé discreto com numeração de página
    total_pags = len(paginas_cmds)
    for idx, cmds in enumerate(paginas_cmds, start=1):
        rodape = f"APEC Documento  •  Página {idx}/{total_pags}"
        rw = _largura_texto_pdf(rodape, 9, False)
        rx = page_w - margin_x - rw
        cmds.append(
            b"0.45 0.45 0.45 rg BT /F1 9 Tf 1 0 0 1 "
            + f"{rx:.2f} 28.00 Tm (".encode("ascii")
            + _escapar_pdf_literal(rodape)
            + b") Tj ET"
        )

    streams = [b"\n".join(cmds) for cmds in paginas_cmds]
    return _construir_pdf_bytes(streams)
