import flet as ft
from models.item_tarefa import ItemTarefa
from state.app_state import AppState
from viewmodels.notas_viewmodel import NotasViewModel


def _notificar(texto: str, cor=ft.Colors.GREEN_700):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto), open=True, bgcolor=cor)
    )
    ft.context.page.update()


@ft.component
def ItemTarefaCard(
    item: ItemTarefa,
    on_alternar,
    on_editar,
    on_excluir,
):
    concluida = bool(item.concluida)
    return ft.Container(
        bgcolor=ft.Colors.BLACK_26 if concluida else ft.Colors.BLUE_GREY_900,
        border=ft.Border.all(
            1.5 if concluida else 1,
            ft.Colors.GREEN_700 if concluida else ft.Colors.WHITE_12,
        ),
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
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
                            active_color=ft.Colors.GREEN_400,
                            check_color=ft.Colors.BLACK,
                            tooltip="Confirmar que terminou a tarefa",
                            on_change=lambda e: on_alternar(item, e.control.value),
                        ),
                        ft.Column(
                            expand=True,
                            spacing=2,
                            controls=[
                                ft.Text(
                                    item.texto,
                                    size=15,
                                    style=ft.TextStyle(
                                        decoration=ft.TextDecoration.LINE_THROUGH
                                        if concluida
                                        else ft.TextDecoration.NONE,
                                        color=ft.Colors.WHITE_54
                                        if concluida
                                        else ft.Colors.WHITE,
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
                                                    color=ft.Colors.GREEN_400,
                                                ),
                                                ft.Text(
                                                    "Tarefa concluída",
                                                    size=11,
                                                    color=ft.Colors.GREEN_400,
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
                    spacing=0,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.EDIT_OUTLINED,
                            icon_size=18,
                            icon_color=ft.Colors.WHITE_54,
                            tooltip="Editar tarefa",
                            on_click=lambda e: on_editar(item),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_size=18,
                            icon_color=ft.Colors.RED_300,
                            tooltip="Remover tarefa",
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
    Editor de Anotação no estilo Lista de Tarefas (To-Do / Checklist),
    com bloco de confirmação de término para cada item digitado.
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

    nota = vm.obter_anotacao_por_id(note_id)

    titulo, set_titulo = ft.use_state(nota.titulo if nota else "")
    nota_carregada_id, set_nota_carregada_id = ft.use_state(nota.id if nota else -1)
    texto_nova_tarefa, set_texto_nova_tarefa = ft.use_state("")

    modal, set_modal = ft.use_state(None)
    texto_edicao_item, set_texto_edicao_item = ft.use_state("")

    nova_tarefa_ref = ft.Ref[ft.TextField]()

    if nota is not None and nota.id != nota_carregada_id:
        set_nota_carregada_id(nota.id)
        set_titulo(nota.titulo)

    if nota is None:
        ft.use_dialog(None)
        return ft.View(
            route=f"/notes/task/{note_id}",
            appbar=ft.AppBar(
                leading=ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    on_click=lambda e: ft.context.page.navigate("/notes"),
                ),
                automatically_imply_leading=False,
                title=ft.Text("Lista não encontrada"),
                bgcolor=ft.Colors.SURFACE_BRIGHT,
            ),
            controls=[
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Button(
                        "Voltar para Anotações",
                        on_click=lambda e: ft.context.page.navigate("/notes"),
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
        _notificar("Lista de tarefas salva!")

    def mudar_pasta(e):
        val = e.control.value
        pid = None if val == "sem_pasta" else int(val)
        persistir_titulo_se_mudou()
        app_state.mover_anotacao_pasta(nota.id, pid)

    async def adicionar_tarefa(e=None):
        texto = texto_nova_tarefa.strip()
        if not texto:
            _notificar("Digite o texto da tarefa antes de adicionar.", ft.Colors.RED_700)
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
            _notificar("O texto da tarefa não pode ficar vazio.", ft.Colors.RED_700)
            return
        if modal and modal["tipo"] == "editar_item":
            app_state.editar_item_tarefa(modal["item_id"], novo)
            set_modal(None)

    def excluir_item(item: ItemTarefa):
        app_state.remover_item_tarefa(item.id)

    def limpar_concluidas(e=None):
        app_state.limpar_itens_concluidos(nota.id)
        _notificar("Tarefas concluídas removidas da lista.")

    def confirmar_excluir_lista(e=None):
        nome = nota.titulo
        set_modal(None)
        app_state.remover_anotacao(nota.id)
        _notificar(f"'{nome}' excluída!")
        ft.context.page.navigate("/notes")

    # ---- Diálogos ----
    dialog_ativo = None
    if modal is not None:
        if modal["tipo"] == "editar_item":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Editar Tarefa"),
                content=ft.TextField(
                    label="Descrição da tarefa",
                    value=texto_edicao_item,
                    autofocus=True,
                    on_change=lambda e: set_texto_edicao_item(e.control.value),
                    on_submit=confirmar_edicao_item,
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Salvar",
                        bgcolor=ft.Colors.BLUE_600,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_edicao_item,
                    ),
                ],
            )
        elif modal["tipo"] == "excluir_lista":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Excluir Lista de Tarefas"),
                content=ft.Text(
                    f"Deseja excluir '{nota.titulo}' e todas as suas tarefas?"
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Excluir",
                        bgcolor=ft.Colors.RED_700,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_excluir_lista,
                    ),
                ],
            )

    ft.use_dialog(dialog_ativo)

    itens = vm.itens_da_anotacao(nota.id)
    concluidas, total = vm.resumo_tarefas_anotacao(nota.id)
    progresso = (concluidas / total) if total > 0 else 0.0
    tudo_concluido = total > 0 and concluidas == total
    cor_progresso = ft.Colors.GREEN_400 if tudo_concluido else ft.Colors.AMBER_400

    opcoes_pastas = [
        ft.dropdown.Option(key="sem_pasta", text="Sem pasta"),
        *[ft.dropdown.Option(key=str(p.id), text=p.nome) for p in vm.pastas],
    ]
    valor_pasta_atual = str(nota.pasta_id) if nota.pasta_id is not None else "sem_pasta"

    pendentes = [i for i in itens if not i.concluida]
    finalizadas = [i for i in itens if i.concluida]

    controles_itens: list[ft.Control] = []
    if not itens:
        controles_itens.append(
            ft.Container(
                padding=26,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(
                            ft.Icons.CHECKLIST_RTL_ROUNDED,
                            size=48,
                            color=ft.Colors.WHITE_24,
                        ),
                        ft.Text(
                            "Digite sua primeira tarefa acima.\nAssim que adicioná-la, marque o bloco ao lado quando terminar!",
                            size=13,
                            color=ft.Colors.WHITE_54,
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
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.AMBER_300,
                )
            )
            for item in pendentes:
                controles_itens.append(
                    ItemTarefaCard(
                        item=item,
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
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREEN_400,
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
                        on_alternar=alternar_tarefa,
                        on_editar=abrir_edicao_item,
                        on_excluir=excluir_item,
                    )
                )

    return ft.View(
        route=f"/notes/task/{nota.id}",
        appbar=ft.AppBar(
            leading=ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                tooltip="Voltar para Anotações",
                on_click=voltar,
            ),
            automatically_imply_leading=False,
            title=ft.Text("Lista de Tarefas"),
            bgcolor=ft.Colors.SURFACE_BRIGHT,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.SAVE_OUTLINED,
                    tooltip="Salvar título",
                    on_click=salvar_manual,
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    icon_color=ft.Colors.RED_300,
                    tooltip="Excluir lista",
                    on_click=lambda e: set_modal({"tipo": "excluir_lista"}),
                ),
            ],
        ),
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Container(
                    padding=16,
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        spacing=12,
                        controls=[
                            ft.TextField(
                                label="Título da Lista",
                                value=titulo,
                                text_style=ft.TextStyle(
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                dense=True,
                                on_change=lambda e: set_titulo(e.control.value),
                                on_blur=lambda e: persistir_titulo_se_mudou(),
                                on_submit=salvar_manual,
                            ),
                            ft.Dropdown(
                                label="Pasta",
                                leading_icon=ft.Icons.FOLDER_OUTLINED,
                                value=valor_pasta_atual,
                                options=opcoes_pastas,
                                dense=True,
                                on_select=mudar_pasta,
                            ),
                            ft.Container(
                                bgcolor=ft.Colors.BLUE_GREY_900,
                                border_radius=12,
                                padding=12,
                                content=ft.Column(
                                    spacing=6,
                                    controls=[
                                        ft.Row(
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            controls=[
                                                ft.Row(
                                                    spacing=6,
                                                    controls=[
                                                        ft.Icon(
                                                            ft.Icons.TASK_ALT_ROUNDED
                                                            if tudo_concluido
                                                            else ft.Icons.PENDING_ACTIONS_ROUNDED,
                                                            size=18,
                                                            color=cor_progresso,
                                                        ),
                                                        ft.Text(
                                                            "Todas as tarefas concluídas!"
                                                            if tudo_concluido
                                                            else f"{concluidas} de {total} concluída(s)",
                                                            size=13,
                                                            weight=ft.FontWeight.W_600,
                                                            color=cor_progresso
                                                            if tudo_concluido
                                                            else ft.Colors.WHITE,
                                                        ),
                                                    ],
                                                ),
                                                ft.Text(
                                                    f"{progresso * 100:.0f}%",
                                                    size=13,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=cor_progresso,
                                                ),
                                            ],
                                        ),
                                        ft.ProgressBar(
                                            value=progresso,
                                            color=cor_progresso,
                                            bgcolor=ft.Colors.WHITE_12,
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
                                        border=ft.OutlineInputBorder(border_radius=12),
                                        on_change=lambda e: set_texto_nova_tarefa(
                                            e.control.value
                                        ),
                                        on_submit=adicionar_tarefa,
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.ADD_TASK_ROUNDED,
                                        bgcolor=ft.Colors.BLUE_600,
                                        icon_color=ft.Colors.WHITE,
                                        tooltip="Adicionar tarefa",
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
            )
        ],
    )
