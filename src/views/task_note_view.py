import flet as ft
import flet_shadcn_ui as shad
from models.item_tarefa import ItemTarefa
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
from viewmodels.notas_viewmodel import NotasViewModel


def _notificar(texto: str, cor="#1E4F2D"):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto, color="#FFFFFF"), open=True, bgcolor=cor)
    )
    ft.context.page.update()


@ft.component
def ItemTarefaCard(
    item: ItemTarefa,
    pal: PaletaTema,
    on_alternar,
    on_editar,
    on_excluir,
):
    concluida = bool(item.concluida)
    return ft.Container(
        bgcolor=pal.card_alt_bg if concluida else pal.card_bg,
        border=ft.Border.all(
            1.8,
            pal.green if concluida else pal.border,
        ),
        shadow=sombra_brutal(pal, 2, 2),
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=10, vertical=8),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    expand=True,
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Checkbox(
                            value=concluida,
                            active_color=pal.green,
                            check_color="#FFFFFF",
                            tooltip="Confirmar que terminou a tarefa",
                            on_change=lambda e: on_alternar(
                                item, e.control.value
                            ),
                        ),
                        ft.Column(
                            expand=True,
                            spacing=2,
                            controls=[
                                ft.Text(
                                    item.texto,
                                    size=15,
                                    weight=ft.FontWeight.W_600,
                                    style=ft.TextStyle(
                                        decoration=ft.TextDecoration.LINE_THROUGH
                                        if concluida
                                        else ft.TextDecoration.NONE,
                                        color=pal.text_muted
                                        if concluida
                                        else pal.text_primary,
                                    ),
                                ),
                                *(
                                    [
                                        ft.Row(
                                            spacing=4,
                                            controls=[
                                                ft.Icon(
                                                    ft.Icons.VERIFIED_ROUNDED,
                                                    size=12,
                                                    color=pal.green
                                                    if not pal.is_dark
                                                    else "#4ADE80",
                                                ),
                                                ft.Text(
                                                    "Tarefa concluída",
                                                    size=11,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=pal.green
                                                    if not pal.is_dark
                                                    else "#4ADE80",
                                                ),
                                            ],
                                        )
                                    ]
                                    if concluida
                                    else []
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    tight=True,
                    spacing=6,
                    controls=[
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.PENCIL,
                            pal=pal,
                            tooltip="Editar tarefa",
                            tamanho=30,
                            icon_size=14,
                            on_click=lambda e: on_editar(item),
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.TRASH_2,
                            pal=pal,
                            bgcolor=pal.crimson,
                            icon_color="#FFFFFF",
                            tooltip="Remover tarefa",
                            tamanho=30,
                            icon_size=14,
                            on_click=lambda e: on_excluir(item),
                        ),
                    ],
                ),
            ],
        ),
    )


@ft.component
def TaskNoteView():
    """
    Editor de Lista de Tarefas (To-Do / Checklist) em estilo Neo-Brutalist Shadcn.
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

    titulo, set_titulo = ft.use_state(nota.titulo if nota else "")
    nota_carregada_id, set_nota_carregada_id = ft.use_state(
        nota.id if nota else -1
    )
    texto_nova_tarefa, set_texto_nova_tarefa = ft.use_state("")

    modal, set_modal = ft.use_state(None)
    texto_edicao_item, set_texto_edicao_item = ft.use_state("")

    nova_tarefa_ref = ft.Ref[ft.TextField]()
    rascunho_titulo_ref = ft.use_ref({"nota": nota, "titulo": titulo})
    rascunho_titulo_ref.current = {"nota": nota, "titulo": titulo}

    def gerenciar_autosave_unmount():
        def _ao_desmontar():
            dados = rascunho_titulo_ref.current
            n_atual = dados["nota"]
            if n_atual is not None:
                limpo = (dados["titulo"] or "").strip() or "Lista de Tarefas"
                if limpo != n_atual.titulo:
                    # Verifica se a nota ainda existe no banco antes de salvar
                    if app_state.db_manager.obter_anotacao(n_atual.id) is not None:
                        n_atual.titulo = limpo
                        app_state.salvar_anotacao(n_atual)

        return _ao_desmontar

    ft.use_effect(gerenciar_autosave_unmount, [])

    if nota is not None and nota.id != nota_carregada_id:
        set_nota_carregada_id(nota.id)
        set_titulo(nota.titulo)

    if nota is None:
        ft.use_dialog(None)
        return ft.View(
            route=f"/notes/task/{note_id}",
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
                                    titulo="Lista não encontrada",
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

    def persistir_titulo_se_mudou():
        limpo = titulo.strip() or "Lista de Tarefas"
        if limpo != nota.titulo:
            nota.titulo = limpo
            app_state.salvar_anotacao(nota)

    def voltar(e=None):
        persistir_titulo_se_mudou()
        ft.context.page.navigate("/notes")

    def salvar_manual(e=None):
        limpo = titulo.strip() or "Lista de Tarefas"
        nota.titulo = limpo
        set_titulo(limpo)
        app_state.salvar_anotacao(nota)
        _notificar("Lista de tarefas salva!", pal.green)

    def mudar_pasta(e):
        val = e.control.value
        pid = None if val == "sem_pasta" else int(val)
        persistir_titulo_se_mudou()
        app_state.mover_anotacao_pasta(nota.id, pid)

    async def adicionar_tarefa(e=None):
        texto = texto_nova_tarefa.strip()
        if not texto:
            _notificar(
                "Digite o texto da tarefa antes de adicionar.", pal.crimson
            )
            return
        persistir_titulo_se_mudou()
        set_texto_nova_tarefa("")
        app_state.adicionar_item_tarefa(nota.id, texto)
        if nova_tarefa_ref.current is not None:
            await nova_tarefa_ref.current.focus()

    def alternar_tarefa(item: ItemTarefa, valor: bool):
        persistir_titulo_se_mudou()
        app_state.alternar_item_tarefa(item.id, valor)

    def abrir_edicao_item(item: ItemTarefa):
        set_texto_edicao_item(item.texto)
        set_modal({"tipo": "editar_item", "item_id": item.id})

    def confirmar_edicao_item(e=None):
        novo = texto_edicao_item.strip()
        if not novo:
            _notificar("O texto da tarefa não pode ficar vazio.", pal.crimson)
            return
        if modal and modal["tipo"] == "editar_item":
            app_state.editar_item_tarefa(modal["item_id"], novo)
            set_modal(None)

    def excluir_item(item: ItemTarefa):
        app_state.remover_item_tarefa(item.id)

    def limpar_concluidas(e=None):
        app_state.limpar_itens_concluidos(nota.id)
        _notificar("Tarefas concluídas removidas da lista.", pal.green)

    def confirmar_excluir_lista(e=None):
        nome = nota.titulo
        set_modal(None)
        app_state.remover_anotacao(nota.id)
        _notificar(f"'{nome}' excluída!", pal.green)
        ft.context.page.navigate("/notes")

    dialog_ativo = None
    if modal is not None:
        if modal["tipo"] == "editar_item":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Editar Tarefa",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.TextField(
                    label="Descrição da tarefa",
                    value=texto_edicao_item,
                    autofocus=True,
                    on_change=lambda e: set_texto_edicao_item(e.control.value),
                    on_submit=confirmar_edicao_item,
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Salvar",
                        bgcolor=pal.green,
                        color="#FFFFFF",
                        on_click=confirmar_edicao_item,
                    ),
                ],
            )
        elif modal["tipo"] == "excluir_lista":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Excluir Lista de Tarefas",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Text(
                    f"Deseja excluir '{nota.titulo}' e todas as suas tarefas?",
                    color=pal.text_secondary,
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Excluir",
                        bgcolor=pal.crimson,
                        color="#FFFFFF",
                        on_click=confirmar_excluir_lista,
                    ),
                ],
            )

    ft.use_dialog(dialog_ativo)

    itens = vm.itens_da_anotacao(nota.id)
    concluidas, total = vm.resumo_tarefas_anotacao(nota.id)
    progresso = (concluidas / total) if total > 0 else 0.0
    tudo_concluido = total > 0 and concluidas == total

    opcoes_pastas = [
        ft.dropdown.Option(key="sem_pasta", text="Sem pasta"),
        *[ft.dropdown.Option(key=str(p.id), text=p.nome) for p in vm.pastas],
    ]
    valor_pasta_atual = (
        str(nota.pasta_id) if nota.pasta_id is not None else "sem_pasta"
    )

    pendentes = [i for i in itens if not i.concluida]
    finalizadas = [i for i in itens if i.concluida]

    controles_itens: list[ft.Control] = []
    if not itens:
        controles_itens.append(
            ft.Container(
                bgcolor=pal.card_bg,
                border=borda_brutal(pal, largura=1.6),
                shadow=sombra_brutal(pal, 2, 2),
                border_radius=12,
                padding=24,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(
                            shad.LucideIcons.LIST_TODO,
                            size=38,
                            color=pal.text_muted,
                        ),
                        ft.Text(
                            "Digite sua primeira tarefa acima.\nMarque o bloco ao lado assim que terminar!",
                            size=13,
                            color=pal.text_secondary,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),
            )
        )
    else:
        if pendentes:
            controles_itens.append(
                ft.Text(
                    f"Pendentes ({len(pendentes)})",
                    size=13,
                    weight=ft.FontWeight.W_800,
                    color=pal.crimson_text_accent,
                )
            )
            for item in pendentes:
                controles_itens.append(
                    ItemTarefaCard(
                        item=item,
                        pal=pal,
                        on_alternar=alternar_tarefa,
                        on_editar=abrir_edicao_item,
                        on_excluir=excluir_item,
                    )
                )

        if finalizadas:
            controles_itens.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            f"Concluídas ({len(finalizadas)})",
                            size=13,
                            weight=ft.FontWeight.W_800,
                            color=pal.green if not pal.is_dark else "#4ADE80",
                        ),
                        ft.TextButton(
                            "Limpar concluídas",
                            icon=ft.Icons.CLEANING_SERVICES_OUTLINED,
                            on_click=limpar_concluidas,
                        ),
                    ],
                )
            )
            for item in finalizadas:
                controles_itens.append(
                    ItemTarefaCard(
                        item=item,
                        pal=pal,
                        on_alternar=alternar_tarefa,
                        on_editar=abrir_edicao_item,
                        on_excluir=excluir_item,
                    )
                )

    bg_progresso = pal.green if tudo_concluido else pal.crimson
    corpo = ft.SafeArea(
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                barra_topo_brutal(
                    titulo="Lista de Tarefas",
                    pal=pal,
                    leading_icon=ft.Icons.ARROW_BACK_ROUNDED,
                    leading_tooltip="Voltar para Anotações",
                    on_leading=voltar,
                    actions=[
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.SAVE,
                            pal=pal,
                            bgcolor=pal.green,
                            icon_color="#FFFFFF",
                            tooltip="Salvar lista",
                            on_click=salvar_manual,
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.TRASH_2,
                            pal=pal,
                            bgcolor=pal.crimson,
                            icon_color="#FFFFFF",
                            tooltip="Excluir lista",
                            on_click=lambda e: set_modal(
                                {"tipo": "excluir_lista"}
                            ),
                        ),
                    ],
                ),
                ft.Container(
                    padding=16,
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        spacing=12,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.TextField(
                                        expand=2,
                                        label="Título da Lista",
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
                                        on_change=lambda e: set_titulo(
                                            e.control.value
                                        ),
                                        on_blur=lambda e: persistir_titulo_se_mudou(),
                                        on_submit=salvar_manual,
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
                            # Card de Progresso Neo-Brutalist
                            ft.Container(
                                bgcolor=bg_progresso,
                                border_radius=10,
                                border=ft.Border.all(
                                    2,
                                    "#141414"
                                    if not pal.is_dark
                                    else pal.border_strong,
                                ),
                                shadow=sombra_brutal(pal, 3, 3),
                                padding=12,
                                content=ft.Column(
                                    spacing=6,
                                    controls=[
                                        ft.Row(
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            controls=[
                                                ft.Text(
                                                    "Todas as tarefas concluídas!"
                                                    if tudo_concluido
                                                    else f"{concluidas} de {total} concluída(s)",
                                                    size=13,
                                                    weight=ft.FontWeight.W_800,
                                                    color="#FFFFFF",
                                                ),
                                                ft.Text(
                                                    f"{progresso * 100:.0f}%",
                                                    size=13,
                                                    weight=ft.FontWeight.W_900,
                                                    color="#FFFFFF",
                                                ),
                                            ],
                                        ),
                                        ft.ProgressBar(
                                            value=progresso,
                                            color="#FFFFFF",
                                            bgcolor="#141414",
                                            bar_height=7,
                                            border_radius=4,
                                        ),
                                    ],
                                ),
                            ),
                            ft.Row(
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.TextField(
                                        ref=nova_tarefa_ref,
                                        expand=True,
                                        hint_text="Digite uma nova tarefa e pressione Enter...",
                                        value=texto_nova_tarefa,
                                        dense=True,
                                        bgcolor=pal.input_bg,
                                        border=ft.OutlineInputBorder(
                                            border_radius=10,
                                            side=ft.BorderSide(
                                                1.8, pal.border
                                            ),
                                        ),
                                        text_style=ft.TextStyle(
                                            color=pal.text_primary
                                        ),
                                        on_change=lambda e: set_texto_nova_tarefa(
                                            e.control.value
                                        ),
                                        on_submit=adicionar_tarefa,
                                    ),
                                    botao_icone_quadrado(
                                        icone=shad.LucideIcons.PLUS,
                                        pal=pal,
                                        bgcolor=pal.green,
                                        icon_color="#FFFFFF",
                                        tooltip="Adicionar tarefa",
                                        tamanho=42,
                                        icon_size=20,
                                        on_click=adicionar_tarefa,
                                    ),
                                ],
                            ),
                            ft.Column(
                                expand=True,
                                scroll=ft.ScrollMode.AUTO,
                                spacing=8,
                                controls=controles_itens,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.View(
        route=f"/notes/task/{nota.id}",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
