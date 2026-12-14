import flet as ft
import flet_shadcn_ui as shad
from state.app_state import AppState
from theme.design_system import (
    PaletaTema,
    barra_topo_brutal,
    borda_brutal,
    botao_icone_quadrado,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)
from utils.document_export import (
    gerar_docx_bytes,
    gerar_nome_arquivo,
    gerar_pdf_bytes,
)
from utils.rich_text_utils import (
    TAMANHOS_FONTE,
    ajustar_spans_apos_edicao,
    aplicar_estilo_selecao,
    aplicar_lista_ou_bloco,
    carregar_spans,
    construir_text_spans,
    normalizar_spans,
    obter_estilo_na_selecao,
    processar_enter_em_lista,
    serializar_spans,
)
from viewmodels.notas_viewmodel import NotasViewModel


_CAUSAS_CURSOR_USUARIO = {
    ft.TextSelectionChangeCause.TAP,
    ft.TextSelectionChangeCause.KEYBOARD,
    ft.TextSelectionChangeCause.DOUBLE_TAP,
    ft.TextSelectionChangeCause.DRAG,
    ft.TextSelectionChangeCause.LONG_PRESS,
}


def _notificar(texto: str, cor="#1E4F2D"):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto, color="#FFFFFF"), open=True, bgcolor=cor)
    )
    ft.context.page.update()


def _converter_text_align(alinhamento: str) -> ft.TextAlign:
    if alinhamento == "center":
        return ft.TextAlign.CENTER
    if alinhamento == "right":
        return ft.TextAlign.RIGHT
    if alinhamento == "justify":
        return ft.TextAlign.JUSTIFY
    return ft.TextAlign.LEFT


@ft.component
def BotaoToolbar(
    pal: PaletaTema,
    icone=None,
    texto: str | None = None,
    ativo: bool = False,
    tooltip: str = "",
    on_click=None,
):
    cor_fg = "#FFFFFF" if ativo else pal.text_primary
    conteudo = (
        ft.Icon(icone, size=17, color=cor_fg)
        if icone is not None
        else ft.Text(
            texto or "",
            size=12,
            weight=ft.FontWeight.BOLD,
            color=cor_fg,
        )
    )
    return ft.Container(
        ink=True,
        on_click=on_click,
        tooltip=tooltip,
        bgcolor=pal.crimson if ativo else pal.input_bg,
        border=ft.Border.all(
            1.5,
            "#141414" if (ativo and not pal.is_dark) else pal.border,
        ),
        border_radius=7,
        padding=ft.Padding.symmetric(horizontal=9, vertical=6),
        alignment=ft.Alignment.CENTER,
        content=conteudo,
    )


@ft.component
def DocumentNoteView():
    """
    Editor de Documentos Simples ("estilo Word") em estilo Neo-Brutalist Shadcn (White / Dark).
    """
    params = ft.use_route_params()
    try:
        note_id = int(params.get("note_id", "0"))
    except ValueError:
        note_id = 0

    app_state = AppState()
    vm = NotasViewModel()

    _, set_atualizar = ft.use_state(False)

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    nota = vm.obter_anotacao_por_id(note_id)

    spans_iniciais = carregar_spans(nota.doc_spans) if nota else []
    nota_carregada_id, set_nota_carregada_id = ft.use_state(
        nota.id if nota else -1
    )
    titulo, set_titulo = ft.use_state(nota.titulo if nota else "")
    conteudo, set_conteudo = ft.use_state((nota.conteudo or "") if nota else "")
    font_size, set_font_size = ft.use_state(
        (nota.doc_font_size or 16) if nota else 16
    )
    negrito, set_negrito = ft.use_state(bool(nota.doc_bold) if nota else False)
    italico, set_italico = ft.use_state(
        bool(nota.doc_italic) if nota else False
    )
    sublinhado, set_sublinhado = ft.use_state(
        bool(nota.doc_underline) if nota else False
    )
    alinhamento, set_alinhamento = ft.use_state(
        (nota.doc_align or "left") if nota else "left"
    )
    spans, set_spans = ft.use_state(spans_iniciais)

    selecao_ativa, set_selecao_ativa = ft.use_state(None)
    pending_selection, set_pending_selection = ft.use_state(None)
    mostrar_previa_ao_vivo, set_mostrar_previa_ao_vivo = ft.use_state(
        bool(spans_iniciais)
    )
    modo_leitura, set_modo_leitura = ft.use_state(False)
    modificado, set_modificado = ft.use_state(False)
    confirmar_exclusao, set_confirmar_exclusao = ft.use_state(False)
    mostrar_exportar, set_mostrar_exportar = ft.use_state(False)
    exportando, set_exportando = ft.use_state(False)

    editor_ref = ft.Ref[ft.TextField]()
    cursor_pos_ref = ft.use_ref(len(conteudo))
    share_ref = ft.use_ref(None)
    picker_ref = ft.use_ref(None)
    rascunho_doc_ref = ft.use_ref(None)
    rascunho_doc_ref.current = {
        "nota": nota,
        "modificado": modificado,
        "titulo": titulo,
        "conteudo": conteudo,
        "font_size": font_size,
        "negrito": negrito,
        "italico": italico,
        "sublinhado": sublinhado,
        "alinhamento": alinhamento,
        "spans": spans,
    }

    def gerenciar_autosave_unmount():
        def _ao_desmontar():
            dados = rascunho_doc_ref.current
            if not dados or not dados["modificado"]:
                return
            n_atual = dados["nota"]
            if (
                n_atual is not None
                and app_state.db_manager.obter_anotacao(n_atual.id) is not None
            ):
                n_atual.titulo = (dados["titulo"] or "").strip() or "Novo Documento"
                n_atual.conteudo = dados["conteudo"]
                n_atual.doc_font_size = dados["font_size"]
                n_atual.doc_bold = dados["negrito"]
                n_atual.doc_italic = dados["italico"]
                n_atual.doc_underline = dados["sublinhado"]
                n_atual.doc_align = dados["alinhamento"]
                n_atual.doc_spans = serializar_spans(
                    normalizar_spans(dados["spans"], len(dados["conteudo"]))
                )
                app_state.salvar_anotacao(n_atual)

        return _ao_desmontar

    ft.use_effect(gerenciar_autosave_unmount, [])

    if nota is not None and nota.id != nota_carregada_id:
        novos_spans_db = carregar_spans(nota.doc_spans)
        set_nota_carregada_id(nota.id)
        set_titulo(nota.titulo)
        set_conteudo(nota.conteudo or "")
        set_font_size(nota.doc_font_size or 16)
        set_negrito(bool(nota.doc_bold))
        set_italico(bool(nota.doc_italic))
        set_sublinhado(bool(nota.doc_underline))
        set_alinhamento(nota.doc_align or "left")
        set_spans(novos_spans_db)
        set_mostrar_previa_ao_vivo(bool(novos_spans_db))
        set_selecao_ativa(None)
        set_pending_selection(None)
        set_modificado(False)
        cursor_pos_ref.current = len(nota.conteudo or "")

    if nota is None:
        ft.use_dialog(None)
        return ft.View(
            route=f"/notes/doc/{note_id}",
            bgcolor=pal.bg,
            padding=0,
            controls=[
                envolver_shad_theme(
                    pal,
                    ft.SafeArea(
                        expand=True,
                        content=ft.Column(
                            expand=True,
                            controls=[
                                barra_topo_brutal(
                                    titulo="Documento não encontrado",
                                    pal=pal,
                                    leading_icon=ft.Icons.ARROW_BACK_ROUNDED,
                                    on_leading=lambda e: ft.context.page.navigate(
                                        "/notes"
                                    ),
                                ),
                                ft.Container(
                                    expand=True,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Button(
                                        "Voltar para Anotações",
                                        bgcolor=pal.crimson,
                                        color="#FFFFFF",
                                        on_click=lambda e: ft.context.page.navigate(
                                            "/notes"
                                        ),
                                    ),
                                ),
                            ],
                        ),
                    ),
                )
            ],
        )

    tem_selecao = (
        selecao_ativa is not None
        and 0 <= selecao_ativa[0] < selecao_ativa[1] <= len(conteudo)
    )

    estilo_atual = (
        obter_estilo_na_selecao(
            spans,
            selecao_ativa[0],
            selecao_ativa[1],
            font_size,
            negrito,
            italico,
            sublinhado,
        )
        if tem_selecao
        else {
            "size": font_size,
            "bold": negrito,
            "italic": italico,
            "underline": sublinhado,
        }
    )

    def aplicar_salvamento(silencioso: bool = False):
        titulo_limpo = titulo.strip() or "Novo Documento"
        spans_limpos = normalizar_spans(spans, len(conteudo))
        nota.titulo = titulo_limpo
        nota.conteudo = conteudo
        nota.doc_font_size = font_size
        nota.doc_bold = negrito
        nota.doc_italic = italico
        nota.doc_underline = sublinhado
        nota.doc_align = alinhamento
        nota.doc_spans = serializar_spans(spans_limpos)
        set_titulo(titulo_limpo)
        set_spans(spans_limpos)
        set_modificado(False)
        app_state.salvar_anotacao(nota)
        if not silencioso:
            _notificar("Documento salvo com sucesso!", pal.green)

    def voltar(e=None):
        if modificado:
            aplicar_salvamento(silencioso=True)
        ft.context.page.navigate("/notes")

    def mudar_pasta(e):
        val = e.control.value
        pid = None if val == "sem_pasta" else int(val)
        if modificado:
            aplicar_salvamento(silencioso=True)
        app_state.mover_anotacao_pasta(nota.id, pid)

    def ao_mudar_selecao(e: ft.TextSelectionChangeEvent):
        if pending_selection is not None:
            set_pending_selection(None)
        sel = e.selection
        if sel is None or not sel.is_valid:
            return
        s, fim = sel.start, sel.end
        cursor_pos_ref.current = fim
        if s < fim and fim <= len(conteudo):
            set_selecao_ativa((s, fim))
        elif sel.is_collapsed and e.cause in _CAUSAS_CURSOR_USUARIO:
            if selecao_ativa is not None:
                set_selecao_ativa(None)

    async def ao_alterar_conteudo(e):
        antigo = conteudo
        novo = e.control.value or ""

        resultado_lista = processar_enter_em_lista(antigo, novo)
        if resultado_lista is not None:
            texto_final, nova_pos = resultado_lista
            novos_spans = ajustar_spans_apos_edicao(spans, antigo, texto_final)
            cursor_pos_ref.current = nova_pos
            set_conteudo(texto_final)
            set_spans(novos_spans)
            set_selecao_ativa(None)
            set_pending_selection(
                ft.TextSelection(base_offset=nova_pos, extent_offset=nova_pos)
            )
            set_modificado(True)
            if editor_ref.current is not None:
                await editor_ref.current.focus()
            return

        novos_spans = ajustar_spans_apos_edicao(spans, antigo, novo)
        set_conteudo(novo)
        set_spans(novos_spans)
        if pending_selection is not None:
            set_pending_selection(None)
        if selecao_ativa is not None:
            set_selecao_ativa(None)
        set_modificado(True)

    def alterar_tamanho_fonte(delta: int):
        if tem_selecao:
            novos_spans = aplicar_estilo_selecao(
                spans,
                selecao_ativa[0],
                selecao_ativa[1],
                len(conteudo),
                font_size,
                negrito,
                italico,
                sublinhado,
                delta_size=delta,
            )
            set_spans(novos_spans)
            set_mostrar_previa_ao_vivo(True)
            set_modificado(True)
            return

        if font_size in TAMANHOS_FONTE:
            atual_idx = TAMANHOS_FONTE.index(font_size)
        else:
            atual_idx = min(
                range(len(TAMANHOS_FONTE)),
                key=lambda i: abs(TAMANHOS_FONTE[i] - font_size),
            )
        novo_idx = max(0, min(len(TAMANHOS_FONTE) - 1, atual_idx + delta))
        if TAMANHOS_FONTE[novo_idx] != font_size:
            set_font_size(TAMANHOS_FONTE[novo_idx])
            set_modificado(True)

    def alternar_negrito(e=None):
        if tem_selecao:
            novos_spans = aplicar_estilo_selecao(
                spans,
                selecao_ativa[0],
                selecao_ativa[1],
                len(conteudo),
                font_size,
                negrito,
                italico,
                sublinhado,
                toggle_bold=True,
            )
            set_spans(novos_spans)
            set_mostrar_previa_ao_vivo(True)
            set_modificado(True)
            return
        set_negrito(not negrito)
        set_modificado(True)

    def alternar_italico(e=None):
        if tem_selecao:
            novos_spans = aplicar_estilo_selecao(
                spans,
                selecao_ativa[0],
                selecao_ativa[1],
                len(conteudo),
                font_size,
                negrito,
                italico,
                sublinhado,
                toggle_italic=True,
            )
            set_spans(novos_spans)
            set_mostrar_previa_ao_vivo(True)
            set_modificado(True)
            return
        set_italico(not italico)
        set_modificado(True)

    def alternar_sublinhado(e=None):
        if tem_selecao:
            novos_spans = aplicar_estilo_selecao(
                spans,
                selecao_ativa[0],
                selecao_ativa[1],
                len(conteudo),
                font_size,
                negrito,
                italico,
                sublinhado,
                toggle_underline=True,
            )
            set_spans(novos_spans)
            set_mostrar_previa_ao_vivo(True)
            set_modificado(True)
            return
        set_sublinhado(not sublinhado)
        set_modificado(True)

    def definir_alinhamento(novo_align: str):
        set_alinhamento(novo_align)
        set_modificado(True)

    async def acao_bloco(tipo: str):
        if tipo == "heading" and tem_selecao:
            novos_spans = aplicar_estilo_selecao(
                spans,
                selecao_ativa[0],
                selecao_ativa[1],
                len(conteudo),
                font_size,
                negrito,
                italico,
                sublinhado,
                explicit_size=26,
                toggle_bold=not estilo_atual["bold"],
            )
            set_spans(novos_spans)
            set_mostrar_previa_ao_vivo(True)
            set_modificado(True)
            return

        sel_s = selecao_ativa[0] if tem_selecao else None
        sel_e = selecao_ativa[1] if tem_selecao else None
        novo_texto, nova_pos = aplicar_lista_ou_bloco(
            conteudo,
            cursor_pos_ref.current,
            sel_s,
            sel_e,
            tipo,
        )
        novos_spans = ajustar_spans_apos_edicao(spans, conteudo, novo_texto)
        cursor_pos_ref.current = nova_pos
        set_conteudo(novo_texto)
        set_spans(novos_spans)
        set_selecao_ativa(None)
        set_pending_selection(
            ft.TextSelection(base_offset=nova_pos, extent_offset=nova_pos)
        )
        set_modificado(True)
        if modo_leitura:
            set_modo_leitura(False)
        if editor_ref.current is not None:
            await editor_ref.current.focus()

    def criar_handler_bloco(tipo: str):
        async def _handler(e):
            await acao_bloco(tipo)

        return _handler

    def excluir_documento(e=None):
        nome = nota.titulo
        set_confirmar_exclusao(False)
        app_state.remover_anotacao(nota.id)
        _notificar(f"'{nome}' excluído!", pal.green)
        ft.context.page.navigate("/notes")

    async def executar_exportacao(formato: str, modo: str):
        if exportando:
            return
        set_exportando(True)
        try:
            titulo_doc = titulo.strip() or "Novo Documento"
            spans_limpos = normalizar_spans(spans, len(conteudo))
            if formato == "pdf":
                dados = gerar_pdf_bytes(
                    titulo_doc,
                    conteudo,
                    spans_limpos,
                    base_size=font_size,
                    base_bold=negrito,
                    base_italic=italico,
                    base_underline=sublinhado,
                    align=alinhamento,
                )
                mime_type = "application/pdf"
            else:
                dados = gerar_docx_bytes(
                    titulo_doc,
                    conteudo,
                    spans_limpos,
                    base_size=font_size,
                    base_bold=negrito,
                    base_italic=italico,
                    base_underline=sublinhado,
                    align=alinhamento,
                )
                mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

            nome_arquivo = gerar_nome_arquivo(titulo_doc, formato)
            set_mostrar_exportar(False)

            async def _salvar_com_picker():
                if picker_ref.current is None:
                    picker = ft.FilePicker()
                    picker_ref.current = (picker,)
                    ft.context.page.update()
                else:
                    picker = picker_ref.current[0]
                caminho = await picker.save_file(
                    dialog_title=f"Salvar documento em {formato.upper()}",
                    file_name=nome_arquivo,
                    file_type=ft.FilePickerFileType.CUSTOM,
                    allowed_extensions=[formato],
                    src_bytes=dados,
                )
                if caminho:
                    _notificar(f"Arquivo '{nome_arquivo}' salvo!", pal.green)
                elif ft.context.page.web or ft.context.page.platform.is_mobile():
                    _notificar(f"Exportação '{nome_arquivo}' concluída!", pal.green)

            if modo == "share":
                try:
                    if share_ref.current is None:
                        svc = ft.Share()
                        share_ref.current = (svc,)
                        ft.context.page.update()
                    else:
                        svc = share_ref.current[0]
                    res = await svc.share_files(
                        [
                            ft.ShareFile.from_bytes(
                                dados, mime_type=mime_type, name=nome_arquivo
                            )
                        ],
                        title=titulo_doc,
                        subject=titulo_doc,
                    )
                    if res.status == ft.ShareResultStatus.UNAVAILABLE:
                        await _salvar_com_picker()
                    elif res.status == ft.ShareResultStatus.SUCCESS:
                        _notificar(f"'{nome_arquivo}' compartilhado!", pal.green)
                except (ft.FletException, OSError, RuntimeError, ValueError, TypeError):
                    await _salvar_com_picker()
            else:
                await _salvar_com_picker()
        except (ft.FletException, OSError, RuntimeError, ValueError, TypeError) as ex:
            _notificar(f"Erro ao exportar documento: {ex}", pal.crimson)
        finally:
            set_exportando(False)

    def criar_handler_exportar(formato: str, modo: str):
        async def _handler(e):
            await executar_exportacao(formato, modo)

        return _handler

    dialog_exclusao = (
        ft.AlertDialog(
            modal=True,
            bgcolor=pal.card_bg,
            title=ft.Text(
                "Excluir Documento",
                weight=ft.FontWeight.BOLD,
                color=pal.text_primary,
            ),
            content=ft.Text(
                f"Tem certeza que deseja excluir o documento '{nota.titulo}'?",
                color=pal.text_secondary,
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: set_confirmar_exclusao(False),
                ),
                ft.Button(
                    "Excluir",
                    bgcolor=pal.crimson,
                    color="#FFFFFF",
                    on_click=excluir_documento,
                ),
            ],
        )
        if confirmar_exclusao
        else None
    )

    dialog_exportar = (
        ft.AlertDialog(
            modal=True,
            bgcolor=pal.card_bg,
            title=ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(shad.LucideIcons.SHARE_2, size=18, color=pal.crimson),
                    ft.Text(
                        "Exportar e Compartilhar",
                        weight=ft.FontWeight.BOLD,
                        color=pal.text_primary,
                        size=17,
                    ),
                ],
            ),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=320,
                controls=[
                    ft.Text(
                        "Escolha o formato para enviar para outras pessoas ou salvar uma cópia:",
                        size=12,
                        color=pal.text_secondary,
                    ),
                    ft.Container(
                        ink=True,
                        on_click=criar_handler_exportar("pdf", "share"),
                        bgcolor=pal.crimson,
                        border=borda_brutal(pal, largura=1.8),
                        shadow=sombra_brutal(pal, 2, 2),
                        border_radius=10,
                        padding=ft.Padding.symmetric(horizontal=14, vertical=11),
                        content=ft.Row(
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(
                                    ft.Icons.PICTURE_AS_PDF_ROUNDED,
                                    color="#FFFFFF",
                                    size=20,
                                ),
                                ft.Column(
                                    spacing=1,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            "Compartilhar PDF (.pdf)",
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                            color="#FFFFFF",
                                        ),
                                        ft.Text(
                                            "Pronto para leitura e impressão",
                                            size=11,
                                            color="#F5E6E6",
                                        ),
                                    ],
                                ),
                                ft.Icon(
                                    ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                    color="#FFFFFF",
                                    size=18,
                                ),
                            ],
                        ),
                    ),
                    ft.Container(
                        ink=True,
                        on_click=criar_handler_exportar("docx", "share"),
                        bgcolor=pal.plum,
                        border=borda_brutal(pal, largura=1.8),
                        shadow=sombra_brutal(pal, 2, 2),
                        border_radius=10,
                        padding=ft.Padding.symmetric(horizontal=14, vertical=11),
                        content=ft.Row(
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(
                                    ft.Icons.DESCRIPTION_ROUNDED,
                                    color="#FFFFFF",
                                    size=20,
                                ),
                                ft.Column(
                                    spacing=1,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            "Compartilhar Word (.docx)",
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                            color="#FFFFFF",
                                        ),
                                        ft.Text(
                                            "Editável no Word e Google Docs",
                                            size=11,
                                            color="#EDE0EA",
                                        ),
                                    ],
                                ),
                                ft.Icon(
                                    ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                    color="#FFFFFF",
                                    size=18,
                                ),
                            ],
                        ),
                    ),
                    ft.Divider(height=6, color=pal.border),
                    ft.Text(
                        "Ou salvar cópia no dispositivo:",
                        size=11,
                        weight=ft.FontWeight.BOLD,
                        color=pal.text_muted,
                    ),
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Container(
                                expand=True,
                                ink=True,
                                on_click=criar_handler_exportar("pdf", "save"),
                                bgcolor=pal.input_bg,
                                border=borda_brutal(pal, largura=1.5),
                                border_radius=8,
                                padding=ft.Padding.symmetric(
                                    horizontal=10, vertical=9
                                ),
                                alignment=ft.Alignment.CENTER,
                                content=ft.Row(
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    spacing=5,
                                    controls=[
                                        ft.Icon(
                                            shad.LucideIcons.DOWNLOAD,
                                            size=15,
                                            color=pal.text_primary,
                                        ),
                                        ft.Text(
                                            "Salvar .pdf",
                                            size=12,
                                            weight=ft.FontWeight.BOLD,
                                            color=pal.text_primary,
                                        ),
                                    ],
                                ),
                            ),
                            ft.Container(
                                expand=True,
                                ink=True,
                                on_click=criar_handler_exportar("docx", "save"),
                                bgcolor=pal.input_bg,
                                border=borda_brutal(pal, largura=1.5),
                                border_radius=8,
                                padding=ft.Padding.symmetric(
                                    horizontal=10, vertical=9
                                ),
                                alignment=ft.Alignment.CENTER,
                                content=ft.Row(
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    spacing=5,
                                    controls=[
                                        ft.Icon(
                                            shad.LucideIcons.DOWNLOAD,
                                            size=15,
                                            color=pal.text_primary,
                                        ),
                                        ft.Text(
                                            "Salvar .docx",
                                            size=12,
                                            weight=ft.FontWeight.BOLD,
                                            color=pal.text_primary,
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
            actions=[
                ft.TextButton(
                    "Fechar",
                    on_click=lambda e: set_mostrar_exportar(False),
                ),
            ],
        )
        if mostrar_exportar
        else None
    )
    ft.use_dialog(dialog_exclusao or dialog_exportar)

    opcoes_pastas = [
        ft.dropdown.Option(key="sem_pasta", text="Sem pasta"),
        *[ft.dropdown.Option(key=str(p.id), text=p.nome) for p in vm.pastas],
    ]
    valor_pasta_atual = (
        str(nota.pasta_id) if nota.pasta_id is not None else "sem_pasta"
    )

    estilo_texto_base = ft.TextStyle(
        size=font_size,
        weight=ft.FontWeight.BOLD if negrito else ft.FontWeight.NORMAL,
        italic=italico,
        decoration=ft.TextDecoration.UNDERLINE
        if sublinhado
        else ft.TextDecoration.NONE,
        color=pal.text_primary,
        height=1.45,
    )

    alinhamento_flet = _converter_text_align(alinhamento)
    text_spans_ricos = construir_text_spans(
        conteudo,
        spans,
        base_size=font_size,
        base_bold=negrito,
        base_italic=italico,
        base_underline=sublinhado,
        text_color=pal.text_primary,
        quote_color=pal.plum if not pal.is_dark else "#93C5FD",
        muted_color=pal.text_muted,
    )

    texto_limpo = (conteudo or "").strip()
    qtd_palavras = len(texto_limpo.split()) if texto_limpo else 0
    qtd_caracteres = len(conteudo or "")
    qtd_linhas = len((conteudo or "").splitlines()) or (1 if texto_limpo else 0)

    controles_area_doc: list[ft.Control] = []
    if modo_leitura:
        controles_area_doc.append(
            ft.Container(
                expand=True,
                width=float("inf"),
                bgcolor=pal.card_bg,
                border=borda_brutal(pal, largura=2),
                shadow=sombra_brutal(pal, 3, 3),
                border_radius=12,
                padding=16,
                content=ft.Column(
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    controls=[
                        ft.Text(
                            spans=text_spans_ricos,
                            selectable=True,
                            text_align=alinhamento_flet,
                        )
                    ],
                ),
            )
        )
    else:
        if mostrar_previa_ao_vivo:
            controles_area_doc.append(
                ft.Container(
                    expand=1,
                    width=float("inf"),
                    bgcolor=pal.bg_outer_frame,
                    border=borda_brutal(pal, largura=1.8),
                    shadow=sombra_brutal(pal, 2, 2),
                    border_radius=12,
                    padding=12,
                    content=ft.Column(
                        expand=True,
                        spacing=6,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.AUTO_AWESOME_OUTLINED,
                                                size=13,
                                                color=pal.crimson_text_accent,
                                            ),
                                            ft.Text(
                                                "Prévia Formatada (ao vivo)",
                                                size=11,
                                                weight=ft.FontWeight.W_800,
                                                color=pal.crimson_text_accent,
                                            ),
                                        ],
                                    ),
                                    ft.Container(
                                        ink=True,
                                        on_click=lambda e: set_mostrar_previa_ao_vivo(
                                            False
                                        ),
                                        padding=ft.Padding.symmetric(
                                            horizontal=6, vertical=2
                                        ),
                                        content=ft.Text(
                                            "Ocultar",
                                            size=11,
                                            weight=ft.FontWeight.BOLD,
                                            color=pal.text_muted,
                                        ),
                                    ),
                                ],
                            ),
                            ft.Column(
                                expand=True,
                                scroll=ft.ScrollMode.AUTO,
                                controls=[
                                    ft.Text(
                                        spans=text_spans_ricos,
                                        selectable=True,
                                        text_align=alinhamento_flet,
                                    )
                                ],
                            ),
                        ],
                    ),
                )
            )

        controles_area_doc.append(
            ft.Container(
                expand=2 if mostrar_previa_ao_vivo else True,
                width=float("inf"),
                bgcolor=pal.card_bg,
                border=borda_brutal(pal, largura=2),
                shadow=sombra_brutal(pal, 3, 3),
                border_radius=12,
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                content=ft.TextField(
                    ref=editor_ref,
                    value=conteudo,
                    selection=pending_selection,
                    hint_text="Comece a digitar seu documento aqui...",
                    hint_style=ft.TextStyle(color=pal.text_muted),
                    multiline=True,
                    min_lines=10 if mostrar_previa_ao_vivo else 14,
                    expand=True,
                    border=ft.NoInputBorder(),
                    text_align=alinhamento_flet,
                    text_style=estilo_texto_base,
                    on_change=ao_alterar_conteudo,
                    on_selection_change=ao_mudar_selecao,
                ),
            )
        )

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                barra_topo_brutal(
                    titulo="Documento",
                    pal=pal,
                    leading_icon=ft.Icons.ARROW_BACK_ROUNDED,
                    leading_tooltip="Salvar e voltar para Anotações",
                    on_leading=voltar,
                    actions=[
                        botao_icone_quadrado(
                            icone=ft.Icons.VISIBILITY_OUTLINED
                            if not modo_leitura
                            else ft.Icons.EDIT_NOTE_ROUNDED,
                            pal=pal,
                            bgcolor=pal.plum if modo_leitura else None,
                            icon_color="#FFFFFF"
                            if modo_leitura
                            else pal.text_primary,
                            tooltip="Alternar Modo Leitura / Edição",
                            on_click=lambda e: set_modo_leitura(
                                not modo_leitura
                            ),
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.SHARE_2,
                            pal=pal,
                            bgcolor=pal.plum_dark,
                            icon_color="#FFFFFF",
                            tooltip="Exportar / Compartilhar (PDF / DOCX)",
                            on_click=lambda e: set_mostrar_exportar(True),
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.SAVE,
                            pal=pal,
                            bgcolor=pal.crimson if modificado else pal.green,
                            icon_color="#FFFFFF",
                            tooltip="Salvar documento",
                            on_click=lambda e: aplicar_salvamento(
                                silencioso=False
                            ),
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.TRASH_2,
                            pal=pal,
                            bgcolor=pal.crimson_dark,
                            icon_color="#FFFFFF",
                            tooltip="Excluir documento",
                            on_click=lambda e: set_confirmar_exclusao(True),
                        ),
                    ],
                ),
                ft.Container(
                    padding=14,
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        spacing=10,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.TextField(
                                        expand=2,
                                        label="Título do Documento",
                                        value=titulo,
                                        dense=True,
                                        bgcolor=pal.input_bg,
                                        border=ft.OutlineInputBorder(
                                            border_radius=8,
                                            side=ft.BorderSide(
                                                1.8, pal.border
                                            ),
                                        ),
                                        text_style=ft.TextStyle(
                                            size=16,
                                            weight=ft.FontWeight.BOLD,
                                            color=pal.text_primary,
                                        ),
                                        on_change=lambda e: (
                                            set_titulo(e.control.value),
                                            set_modificado(True),
                                        ),
                                    ),
                                    ft.Dropdown(
                                        expand=1,
                                        label="Pasta",
                                        value=valor_pasta_atual,
                                        options=opcoes_pastas,
                                        dense=True,
                                        filled=True,
                                        fill_color=pal.input_bg,
                                        border=ft.OutlineInputBorder(
                                            border_radius=8,
                                            side=ft.BorderSide(
                                                1.8, pal.border
                                            ),
                                        ),
                                        text_style=ft.TextStyle(
                                            color=pal.text_primary, size=13
                                        ),
                                        on_select=mudar_pasta,
                                    ),
                                ],
                            ),
                            # Barra de ferramentas estilo Word em card Neo-Brutalist
                            ft.Container(
                                bgcolor=pal.card_bg,
                                border=borda_brutal(pal, largura=1.8),
                                shadow=sombra_brutal(pal, 2, 2),
                                border_radius=10,
                                padding=8,
                                content=ft.Column(
                                    spacing=6,
                                    controls=[
                                        ft.Row(
                                            scroll=ft.ScrollMode.AUTO,
                                            spacing=6,
                                            controls=[
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="A-",
                                                    tooltip="Diminuir fonte (seleção ou documento)",
                                                    on_click=lambda e: alterar_tamanho_fonte(
                                                        -1
                                                    ),
                                                ),
                                                ft.Container(
                                                    padding=ft.Padding.symmetric(
                                                        horizontal=6,
                                                        vertical=6,
                                                    ),
                                                    alignment=ft.Alignment.CENTER,
                                                    content=ft.Text(
                                                        f"{estilo_atual['size']}pt",
                                                        size=12,
                                                        weight=ft.FontWeight.W_800
                                                        if tem_selecao
                                                        else ft.FontWeight.BOLD,
                                                        color=pal.crimson_text_accent
                                                        if tem_selecao
                                                        else pal.text_secondary,
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="A+",
                                                    tooltip="Aumentar fonte (seleção ou documento)",
                                                    on_click=lambda e: alterar_tamanho_fonte(
                                                        1
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_BOLD,
                                                    ativo=estilo_atual["bold"],
                                                    tooltip="Negrito (seleção ou documento)",
                                                    on_click=alternar_negrito,
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_ITALIC,
                                                    ativo=estilo_atual[
                                                        "italic"
                                                    ],
                                                    tooltip="Itálico (seleção ou documento)",
                                                    on_click=alternar_italico,
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_UNDERLINED,
                                                    ativo=estilo_atual[
                                                        "underline"
                                                    ],
                                                    tooltip="Sublinhado (seleção ou documento)",
                                                    on_click=alternar_sublinhado,
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_ALIGN_LEFT,
                                                    ativo=alinhamento == "left",
                                                    tooltip="Alinhar à esquerda",
                                                    on_click=lambda e: definir_alinhamento(
                                                        "left"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_ALIGN_CENTER,
                                                    ativo=alinhamento
                                                    == "center",
                                                    tooltip="Centralizar",
                                                    on_click=lambda e: definir_alinhamento(
                                                        "center"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_ALIGN_RIGHT,
                                                    ativo=alinhamento
                                                    == "right",
                                                    tooltip="Alinhar à direita",
                                                    on_click=lambda e: definir_alinhamento(
                                                        "right"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    icone=ft.Icons.FORMAT_ALIGN_JUSTIFY,
                                                    ativo=alinhamento
                                                    == "justify",
                                                    tooltip="Justificar texto",
                                                    on_click=lambda e: definir_alinhamento(
                                                        "justify"
                                                    ),
                                                ),
                                            ],
                                        ),
                                        ft.Row(
                                            scroll=ft.ScrollMode.AUTO,
                                            spacing=6,
                                            controls=[
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="H1 Título",
                                                    tooltip="Título na seleção ou linha atual",
                                                    on_click=criar_handler_bloco(
                                                        "heading"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="• Lista",
                                                    tooltip="Lista com marcadores (continua no Enter)",
                                                    on_click=criar_handler_bloco(
                                                        "bullet"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="1. Lista",
                                                    tooltip="Lista numerada (continua no Enter)",
                                                    on_click=criar_handler_bloco(
                                                        "numbered"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="❝ Citação",
                                                    tooltip="Destaque / citação",
                                                    on_click=criar_handler_bloco(
                                                        "quote"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="― Divisor",
                                                    tooltip="Inserir linha divisória",
                                                    on_click=criar_handler_bloco(
                                                        "divider"
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="Prévia",
                                                    ativo=mostrar_previa_ao_vivo
                                                    and not modo_leitura,
                                                    tooltip="Mostrar/ocultar prévia formatada ao vivo",
                                                    on_click=lambda e: (
                                                        set_modo_leitura(False),
                                                        set_mostrar_previa_ao_vivo(
                                                            not mostrar_previa_ao_vivo
                                                        ),
                                                    ),
                                                ),
                                                BotaoToolbar(
                                                    pal=pal,
                                                    texto="Leitura"
                                                    if not modo_leitura
                                                    else "Editar",
                                                    ativo=modo_leitura,
                                                    tooltip="Alternar visualização em tela cheia",
                                                    on_click=lambda e: set_modo_leitura(
                                                        not modo_leitura
                                                    ),
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ),
                            *controles_area_doc,
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(
                                        f"{qtd_palavras} palavras • {qtd_caracteres} caract. • {qtd_linhas} linhas",
                                        size=11,
                                        weight=ft.FontWeight.W_600,
                                        color=pal.text_muted,
                                    ),
                                    ft.Row(
                                        spacing=4,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.PENDING_OUTLINED
                                                if modificado
                                                else ft.Icons.CHECK_CIRCLE_OUTLINE,
                                                size=13,
                                                color=pal.crimson_text_accent
                                                if modificado
                                                else (
                                                    pal.green
                                                    if not pal.is_dark
                                                    else "#4ADE80"
                                                ),
                                            ),
                                            ft.Text(
                                                "Não salvo"
                                                if modificado
                                                else "Salvo",
                                                size=11,
                                                weight=ft.FontWeight.BOLD,
                                                color=pal.crimson_text_accent
                                                if modificado
                                                else (
                                                    pal.green
                                                    if not pal.is_dark
                                                    else "#4ADE80"
                                                ),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.View(
        route=f"/notes/doc/{nota.id}",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
