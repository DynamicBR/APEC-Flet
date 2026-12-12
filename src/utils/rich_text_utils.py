import json
import re
import flet as ft


TAMANHOS_FONTE = [12, 14, 16, 18, 20, 22, 26, 30, 36]

_CHAVES_ESTILO = ("size", "bold", "italic", "underline")
_RE_BULLET = re.compile(r"^([ \t]*)([•\-*])([ \t]+)(.*)$")
_RE_NUMERADA = re.compile(r"^([ \t]*)(\d+)\.([ \t]+)(.*)$")


def carregar_spans(doc_spans_json: str | None) -> list[dict]:
    """Carrega com segurança a lista de estilos por trecho (JSON)."""
    if not doc_spans_json:
        return []
    try:
        bruto = json.loads(doc_spans_json)
    except (ValueError, TypeError):
        return []
    if not isinstance(bruto, list):
        return []

    limpos: list[dict] = []
    for item in bruto:
        if not isinstance(item, dict):
            continue
        start = item.get("start")
        end = item.get("end")
        if not isinstance(start, int) or not isinstance(end, int) or start >= end or start < 0:
            continue
        entrada = {"start": start, "end": end}
        for chave in _CHAVES_ESTILO:
            if chave in item and item[chave] is not None:
                entrada[chave] = item[chave]
        if len(entrada) > 2:
            limpos.append(entrada)
    return limpos


def serializar_spans(spans: list[dict]) -> str:
    """Serializa a lista de spans em JSON compacto."""
    return json.dumps(spans, ensure_ascii=False, separators=(",", ":"))


def _estilo_chave(span: dict) -> tuple:
    return tuple(span.get(k) for k in _CHAVES_ESTILO)


def normalizar_spans(spans: list[dict], texto_len: int) -> list[dict]:
    """Limita os intervalos ao tamanho do texto, remove vazios e mescla spans adjacentes iguais."""
    if texto_len <= 0 or not spans:
        return []

    validos: list[dict] = []
    for sp in spans:
        s = max(0, min(texto_len, int(sp["start"])))
        e = max(0, min(texto_len, int(sp["end"])))
        if s >= e:
            continue
        limpo = {"start": s, "end": e}
        for k in _CHAVES_ESTILO:
            if sp.get(k) is not None:
                limpo[k] = sp[k]
        if len(limpo) > 2:
            validos.append(limpo)

    if not validos:
        return []

    # Particiona nos pontos de fronteira para eliminar sobreposições (último prevalece)
    pontos = sorted({p for sp in validos for p in (sp["start"], sp["end"])})
    particionados: list[dict] = []
    for i in range(len(pontos) - 1):
        a, b = pontos[i], pontos[i + 1]
        if a >= b:
            continue
        estilo_combinado: dict = {}
        for sp in validos:
            if sp["start"] <= a and sp["end"] >= b:
                for k in _CHAVES_ESTILO:
                    if sp.get(k) is not None:
                        estilo_combinado[k] = sp[k]
        if estilo_combinado:
            particionados.append({"start": a, "end": b, **estilo_combinado})

    # Mescla segmentos adjacentes com estilo idêntico
    mesclados: list[dict] = []
    for seg in particionados:
        if (
            mesclados
            and mesclados[-1]["end"] == seg["start"]
            and _estilo_chave(mesclados[-1]) == _estilo_chave(seg)
        ):
            mesclados[-1]["end"] = seg["end"]
        else:
            mesclados.append(seg)
    return mesclados


def obter_estilo_na_selecao(
    spans: list[dict],
    start: int,
    end: int,
    base_size: int,
    base_bold: bool,
    base_italic: bool,
    base_underline: bool,
) -> dict:
    """Retorna o estilo efetivo do trecho selecionado [start:end]."""
    if start >= end:
        return {
            "size": base_size,
            "bold": base_bold,
            "italic": base_italic,
            "underline": base_underline,
        }

    pontos = sorted(
        {start, end}
        | {
            p
            for sp in spans
            for p in (sp["start"], sp["end"])
            if start < p < end
        }
    )

    tamanhos: list[int] = []
    todos_bold = True
    todos_italic = True
    todos_underline = True

    for i in range(len(pontos) - 1):
        a, b = pontos[i], pontos[i + 1]
        if a >= b:
            continue
        est_size = base_size
        est_bold = base_bold
        est_italic = base_italic
        est_underline = base_underline
        for sp in spans:
            if sp["start"] <= a and sp["end"] >= b:
                if sp.get("size") is not None:
                    est_size = int(sp["size"])
                if sp.get("bold") is not None:
                    est_bold = bool(sp["bold"])
                if sp.get("italic") is not None:
                    est_italic = bool(sp["italic"])
                if sp.get("underline") is not None:
                    est_underline = bool(sp["underline"])
        tamanhos.append(est_size)
        if not est_bold:
            todos_bold = False
        if not est_italic:
            todos_italic = False
        if not est_underline:
            todos_underline = False

    return {
        "size": tamanhos[0] if tamanhos else base_size,
        "bold": todos_bold if tamanhos else base_bold,
        "italic": todos_italic if tamanhos else base_italic,
        "underline": todos_underline if tamanhos else base_underline,
    }


def _proximo_tamanho(atual: int, delta: int) -> int:
    if atual in TAMANHOS_FONTE:
        idx = TAMANHOS_FONTE.index(atual)
    else:
        idx = min(range(len(TAMANHOS_FONTE)), key=lambda i: abs(TAMANHOS_FONTE[i] - atual))
    novo_idx = max(0, min(len(TAMANHOS_FONTE) - 1, idx + delta))
    return TAMANHOS_FONTE[novo_idx]


def aplicar_estilo_selecao(
    spans: list[dict],
    start: int,
    end: int,
    texto_len: int,
    base_size: int,
    base_bold: bool,
    base_italic: bool,
    base_underline: bool,
    *,
    delta_size: int = 0,
    explicit_size: int | None = None,
    toggle_bold: bool = False,
    toggle_italic: bool = False,
    toggle_underline: bool = False,
) -> list[dict]:
    """Aplica tamanho da fonte, negrito, itálico ou sublinhado apenas ao trecho [start:end]."""
    s = max(0, min(texto_len, start))
    e = max(0, min(texto_len, end))
    if s >= e:
        return normalizar_spans(spans, texto_len)

    atual = obter_estilo_na_selecao(
        spans, s, e, base_size, base_bold, base_italic, base_underline
    )
    novo_override: dict = {}
    if explicit_size is not None:
        novo_override["size"] = explicit_size
    elif delta_size != 0:
        novo_override["size"] = _proximo_tamanho(atual["size"], delta_size)
    if toggle_bold:
        novo_override["bold"] = not atual["bold"]
    if toggle_italic:
        novo_override["italic"] = not atual["italic"]
    if toggle_underline:
        novo_override["underline"] = not atual["underline"]

    if not novo_override:
        return normalizar_spans(spans, texto_len)

    # Normaliza primeiro e adiciona o novo span no final (override sobrepõe nos pontos de corte)
    base_norm = normalizar_spans(spans, texto_len)
    base_norm.append({"start": s, "end": e, **novo_override})
    return normalizar_spans(base_norm, texto_len)


def ajustar_spans_apos_edicao(
    spans: list[dict], texto_antigo: str, texto_novo: str
) -> list[dict]:
    """Desloca, expande ou encolhe spans conforme o texto é editado."""
    if not spans or texto_antigo == texto_novo:
        return normalizar_spans(spans, len(texto_novo))

    len_old = len(texto_antigo)
    len_new = len(texto_novo)

    # Prefixo comum
    prefix = 0
    limite_prefix = min(len_old, len_new)
    while prefix < limite_prefix and texto_antigo[prefix] == texto_novo[prefix]:
        prefix += 1

    # Sufixo comum (sem sobrepor o prefixo)
    suffix = 0
    limite_suffix = min(len_old - prefix, len_new - prefix)
    while (
        suffix < limite_suffix
        and texto_antigo[len_old - 1 - suffix] == texto_novo[len_new - 1 - suffix]
    ):
        suffix += 1

    old_end = len_old - suffix
    new_end = len_new - suffix
    delta = new_end - old_end

    ajustados: list[dict] = []
    for sp in spans:
        s = int(sp["start"])
        e = int(sp["end"])

        if e <= prefix:
            ns, ne = s, e
        elif s >= old_end:
            ns, ne = s + delta, e + delta
        elif s <= prefix and e >= old_end:
            ns, ne = s, e + delta
        elif s < prefix < e <= old_end:
            ns, ne = s, prefix
        elif prefix <= s < old_end < e:
            ns, ne = new_end, e + delta
        else:
            # Span inteiro dentro da região substituída/apagada
            continue

        if ns < ne:
            novo_sp = dict(sp)
            novo_sp["start"] = ns
            novo_sp["end"] = ne
            ajustados.append(novo_sp)

    return normalizar_spans(ajustados, len_new)


def processar_enter_em_lista(
    texto_antigo: str, texto_novo: str
) -> tuple[str, int] | None:
    """
    Detecta quando o usuário pressiona Enter dentro de uma lista com marcadores
    (• , - , * ) ou numerada (1. , 2. , ...):
    - Se a linha atual tiver conteúdo, continua automaticamente a lista na nova linha.
    - Se a linha atual estiver vazia (apenas o marcador), encerra a lista removendo o marcador.
    Retorna (novo_texto, nova_pos_cursor) ou None se não for Enter em lista.
    """
    if len(texto_novo) != len(texto_antigo) + 1:
        return None

    # Encontra o índice exato do caractere inserido
    idx = 0
    while idx < len(texto_antigo) and texto_antigo[idx] == texto_novo[idx]:
        idx += 1

    if texto_novo[idx] != "\n":
        return None
    if texto_novo[:idx] + texto_novo[idx + 1 :] != texto_antigo:
        return None

    line_start = texto_antigo.rfind("\n", 0, idx) + 1
    prev_line = texto_antigo[line_start:idx]

    # 1. Lista com marcadores (• , - , * )
    m_bullet = _RE_BULLET.match(prev_line)
    if m_bullet:
        indent, marker, _, resto = m_bullet.groups()
        # Verifica também se não há texto após o cursor na mesma linha
        fim_linha_apos = texto_novo.find("\n", idx + 1)
        texto_apos_cursor = (
            texto_novo[idx + 1 :]
            if fim_linha_apos == -1
            else texto_novo[idx + 1 : fim_linha_apos]
        )
        if resto.strip() == "" and texto_apos_cursor.strip() == "":
            # Enter em item vazio -> sai do modo lista
            resultado = texto_novo[:line_start] + texto_novo[idx + 1 :]
            return resultado, line_start
        prefixo = f"{indent}{marker} "
        resultado = texto_novo[: idx + 1] + prefixo + texto_novo[idx + 1 :]
        return resultado, idx + 1 + len(prefixo)

    # 2. Lista numerada (1. , 2. , ...)
    m_num = _RE_NUMERADA.match(prev_line)
    if m_num:
        indent, num_str, _, resto = m_num.groups()
        fim_linha_apos = texto_novo.find("\n", idx + 1)
        texto_apos_cursor = (
            texto_novo[idx + 1 :]
            if fim_linha_apos == -1
            else texto_novo[idx + 1 : fim_linha_apos]
        )
        if resto.strip() == "" and texto_apos_cursor.strip() == "":
            resultado = texto_novo[:line_start] + texto_novo[idx + 1 :]
            return resultado, line_start
        proximo_num = int(num_str) + 1
        prefixo = f"{indent}{proximo_num}. "
        resultado = texto_novo[: idx + 1] + prefixo + texto_novo[idx + 1 :]
        return resultado, idx + 1 + len(prefixo)

    return None


def aplicar_lista_ou_bloco(
    texto: str,
    cursor_pos: int,
    sel_start: int | None,
    sel_end: int | None,
    tipo: str,
) -> tuple[str, int]:
    """
    Aplica lista com marcadores ('bullet'), lista numerada ('numbered'),
    título ('heading'), citação ('quote') ou divisor ('divider') na seleção
    ou na posição atual do cursor, retornando (novo_texto, nova_pos_cursor).
    """
    atual = texto or ""
    pos = max(0, min(len(atual), cursor_pos))

    if tipo == "divider":
        quebra_antes = "" if (pos == 0 or atual[pos - 1] == "\n") else "\n"
        bloco = f"{quebra_antes}---\n"
        novo = atual[:pos] + bloco + atual[pos:]
        return novo, pos + len(bloco)

    tem_selecao = (
        sel_start is not None
        and sel_end is not None
        and 0 <= sel_start < sel_end <= len(atual)
    )

    if tem_selecao:
        bloco_inicio = atual.rfind("\n", 0, sel_start) + 1
        bloco_fim = atual.find("\n", sel_end)
        if bloco_fim == -1:
            bloco_fim = len(atual)
        linhas = atual[bloco_inicio:bloco_fim].split("\n")

        if tipo == "bullet":
            todas_bullet = all(
                (not ln.strip()) or bool(_RE_BULLET.match(ln)) for ln in linhas
            )
            novas_linhas = []
            for ln in linhas:
                if not ln.strip():
                    novas_linhas.append(ln)
                elif todas_bullet:
                    novas_linhas.append(_RE_BULLET.sub(r"\1\4", ln, count=1))
                else:
                    limpa = _RE_NUMERADA.sub(r"\1\4", ln, count=1)
                    novas_linhas.append(f"• {limpa.lstrip()}")
        elif tipo == "numbered":
            todas_num = all(
                (not ln.strip()) or bool(_RE_NUMERADA.match(ln)) for ln in linhas
            )
            novas_linhas = []
            contador = 1
            for ln in linhas:
                if not ln.strip():
                    novas_linhas.append(ln)
                elif todas_num:
                    novas_linhas.append(_RE_NUMERADA.sub(r"\1\4", ln, count=1))
                else:
                    limpa = _RE_BULLET.sub(r"\1\4", ln, count=1)
                    novas_linhas.append(f"{contador}. {limpa.lstrip()}")
                    contador += 1
        elif tipo == "quote":
            novas_linhas = [
                ln[2:] if ln.startswith("> ") else (f"> {ln}" if ln.strip() else ln)
                for ln in linhas
            ]
        elif tipo == "heading":
            novas_linhas = [
                ln[2:] if ln.startswith("# ") else (f"# {ln}" if ln.strip() else ln)
                for ln in linhas
            ]
        else:
            novas_linhas = linhas

        trecho_novo = "\n".join(novas_linhas)
        novo = atual[:bloco_inicio] + trecho_novo + atual[bloco_fim:]
        return novo, bloco_inicio + len(trecho_novo)

    # Sem seleção: opera na linha atual ou insere uma nova linha formatada
    line_start = atual.rfind("\n", 0, pos) + 1
    line_end = atual.find("\n", pos)
    if line_end == -1:
        line_end = len(atual)
    linha_atual = atual[line_start:line_end]

    if tipo == "bullet":
        if _RE_BULLET.match(linha_atual):
            # Alterna desligando marcador da linha atual
            sem_marcador = _RE_BULLET.sub(r"\1\4", linha_atual, count=1)
            novo = atual[:line_start] + sem_marcador + atual[line_end:]
            return novo, line_start + len(sem_marcador)
        if not linha_atual.strip():
            novo = atual[:line_start] + "• " + atual[line_end:]
            return novo, line_start + 2
        if pos == line_end:
            # Cursor no fim de uma linha já preenchida -> inicia lista na linha de baixo
            insercao = "\n• "
            novo = atual[:pos] + insercao + atual[pos:]
            return novo, pos + len(insercao)
        # Prefixa a linha atual
        limpa = _RE_NUMERADA.sub(r"\1\4", linha_atual, count=1)
        novo_linha = f"• {limpa}"
        novo = atual[:line_start] + novo_linha + atual[line_end:]
        return novo, line_start + len(novo_linha)

    if tipo == "numbered":
        if _RE_NUMERADA.match(linha_atual):
            sem_num = _RE_NUMERADA.sub(r"\1\4", linha_atual, count=1)
            novo = atual[:line_start] + sem_num + atual[line_end:]
            return novo, line_start + len(sem_num)

        # Descobre o próximo número se a linha anterior for numerada
        proximo_num = 1
        if line_start > 0:
            prev_end = line_start - 1
            prev_start = atual.rfind("\n", 0, prev_end) + 1
            m_prev = _RE_NUMERADA.match(atual[prev_start:prev_end])
            if m_prev:
                proximo_num = int(m_prev.group(2)) + 1

        prefixo = f"{proximo_num}. "
        if not linha_atual.strip():
            novo = atual[:line_start] + prefixo + atual[line_end:]
            return novo, line_start + len(prefixo)
        if pos == line_end:
            insercao = f"\n{prefixo}"
            novo = atual[:pos] + insercao + atual[pos:]
            return novo, pos + len(insercao)
        limpa = _RE_BULLET.sub(r"\1\4", linha_atual, count=1)
        novo_linha = f"{prefixo}{limpa}"
        novo = atual[:line_start] + novo_linha + atual[line_end:]
        return novo, line_start + len(novo_linha)

    if tipo == "heading":
        if linha_atual.startswith("# "):
            sem_h = linha_atual[2:]
            novo = atual[:line_start] + sem_h + atual[line_end:]
            return novo, line_start + len(sem_h)
        if not linha_atual.strip():
            novo = atual[:line_start] + "# " + atual[line_end:]
            return novo, line_start + 2
        novo_linha = f"# {linha_atual}"
        novo = atual[:line_start] + novo_linha + atual[line_end:]
        return novo, line_start + len(novo_linha)

    if tipo == "quote":
        if linha_atual.startswith("> "):
            sem_q = linha_atual[2:]
            novo = atual[:line_start] + sem_q + atual[line_end:]
            return novo, line_start + len(sem_q)
        if not linha_atual.strip():
            novo = atual[:line_start] + "> " + atual[line_end:]
            return novo, line_start + 2
        novo_linha = f"> {linha_atual}"
        novo = atual[:line_start] + novo_linha + atual[line_end:]
        return novo, line_start + len(novo_linha)

    return atual, pos


def construir_text_spans(
    texto: str,
    spans: list[dict],
    base_size: int,
    base_bold: bool,
    base_italic: bool,
    base_underline: bool,
    text_color: str = "#F4F1EA",
    quote_color: str = "#93C5FD",
    muted_color: str = "#8A8F9C",
) -> list[ft.TextSpan]:
    """
    Constrói uma lista de ft.TextSpan preservando a formatação exata por trecho
    (tamanho, negrito, itálico, sublinhado) e estilizando títulos (# ), citações (> )
    e divisores (---) para visualização rica com suporte total a JUSTIFY.
    """
    if not texto:
        return [
            ft.TextSpan(
                "Documento vazio. Comece a digitar para visualizar a formatação.",
                style=ft.TextStyle(
                    size=base_size,
                    italic=True,
                    color=muted_color,
                ),
            )
        ]

    norm = normalizar_spans(spans, len(texto))
    resultado: list[ft.TextSpan] = []

    offset = 0
    linhas = texto.splitlines(keepends=True)
    for linha in linhas:
        linha_inicio = offset
        linha_fim = offset + len(linha)
        offset = linha_fim

        sem_quebra = linha.rstrip("\r\n")
        quebra = linha[len(sem_quebra) :]

        # Divisor horizontal (---)
        if sem_quebra.strip() == "---":
            resultado.append(
                ft.TextSpan(
                    f"────────────────────────{quebra}",
                    style=ft.TextStyle(size=base_size, color=muted_color),
                )
            )
            continue

        # Detecta prefixos de bloco (# , > ) sem perder índices de spans no restante da linha
        pular = 0
        line_size_default = base_size
        line_bold_default = base_bold
        line_italic_default = base_italic
        line_color = text_color

        if sem_quebra.startswith("# "):
            pular = 2
            line_size_default = max(base_size + 6, 22)
            line_bold_default = True
        elif sem_quebra.startswith("> "):
            pular = 2
            line_italic_default = True
            line_color = quote_color
            resultado.append(
                ft.TextSpan(
                    "┃ ",
                    style=ft.TextStyle(
                        size=base_size,
                        weight=ft.FontWeight.BOLD,
                        color=quote_color,
                    ),
                )
            )

        conteudo_inicio = linha_inicio + pular
        conteudo_fim = linha_fim

        # Coleta pontos de corte dos spans dentro desta linha
        pontos = sorted(
            {conteudo_inicio, conteudo_fim}
            | {
                p
                for sp in norm
                for p in (sp["start"], sp["end"])
                if conteudo_inicio < p < conteudo_fim
            }
        )

        for i in range(len(pontos) - 1):
            a, b = pontos[i], pontos[i + 1]
            if a >= b:
                continue
            pedaco = texto[a:b]

            est_size = line_size_default
            est_bold = line_bold_default
            est_italic = line_italic_default
            est_underline = base_underline

            for sp in norm:
                if sp["start"] <= a and sp["end"] >= b:
                    if sp.get("size") is not None:
                        est_size = int(sp["size"])
                    if sp.get("bold") is not None:
                        est_bold = bool(sp["bold"])
                    if sp.get("italic") is not None:
                        est_italic = bool(sp["italic"])
                    if sp.get("underline") is not None:
                        est_underline = bool(sp["underline"])

            resultado.append(
                ft.TextSpan(
                    pedaco,
                    style=ft.TextStyle(
                        size=est_size,
                        weight=ft.FontWeight.BOLD if est_bold else ft.FontWeight.NORMAL,
                        italic=est_italic,
                        decoration=ft.TextDecoration.UNDERLINE
                        if est_underline
                        else ft.TextDecoration.NONE,
                        color=line_color,
                        height=1.45,
                    ),
                )
            )

    return resultado
