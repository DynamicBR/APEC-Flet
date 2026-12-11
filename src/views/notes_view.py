import datetime
import flet as ft
from models.anotacao import Anotacao
from state.app_state import AppState
from viewmodels.notas_viewmodel import NotasViewModel


OPCOES_CORES_PASTA = [
    ("Azul", "BLUE_400", ft.Colors.BLUE_400),
    ("Âmbar", "AMBER_400", ft.Colors.AMBER_400),
    ("Verde", "GREEN_400", ft.Colors.GREEN_400),
    ("Roxo", "PURPLE_400", ft.Colors.PURPLE_400),
    ("Vermelho", "RED_400", ft.Colors.RED_400),
    ("Ciano", "CYAN_400", ft.Colors.CYAN_400),
]


def resolver_cor_pasta(nome_cor: str | None):
    if not nome_cor:
        return ft.Colors.BLUE_400
    return getattr(ft.Colors, nome_cor, ft.Colors.BLUE_400)


def formatar_data_curta(dt) -> str:
    if isinstance(dt, datetime.datetime):
        return dt.strftime("%d/%m/%Y %H:%M")
    if isinstance(dt, datetime.date):
        return dt.strftime("%d/%m/%Y")
    return str(dt or "")


def mostrar_snackbar(texto: str, cor=ft.Colors.GREEN_700):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto), open=True, bgcolor=cor)
    )
    ft.context.page.update()


@ft.component
def PastaFiltroPill(
    rotulo: str,
    quantidade: int,
    selecionado: bool,
    icone,
    cor_icone,
    on_click,
):
    return ft.Container(
        on_click=on_click,
        ink=True,
        bgcolor=ft.Colors.BLUE_800 if selecionado else ft.Colors.BLUE_GREY_900,
        border=ft.Border.all(
            1.5 if selecionado else 1,
            ft.Colors.BLUE_300 if selecionado else ft.Colors.WHITE_12,
        ),
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        content=ft.Row(
            tight=True,
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(
                    icone,
                    size=16,
                    color=ft.Colors.WHITE if selecionado else cor_icone,
                ),
                ft.Text(
                    rotulo,
                    size=13,
                    weight=ft.FontWeight.BOLD if selecionado else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if selecionado else ft.Colors.WHITE_70,
                ),
                ft.Container(
                    bgcolor=ft.Colors.BLACK_26,
                    border_radius=10,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    content=ft.Text(
                        str(quantidade),
                        size=11,
                        color=ft.Colors.WHITE_70,
                    ),
                ),
            ],
        ),
    )


@ft.component
def AnotacaoCard(
    nota: Anotacao,
    vm: NotasViewModel,
    on_abrir,
    on_mover,
    on_excluir,
):
    eh_tarefa = nota.tipo == "tarefa"
    pasta = vm.obter_pasta_por_id(nota.pasta_id)
    nome_pasta = pasta.nome if pasta else "Sem pasta"
    cor_pasta = resolver_cor_pasta(pasta.cor) if pasta else ft.Colors.WHITE_54

    detalhes_controles: list[ft.Control] = []

    if eh_tarefa:
        concluidas, total = vm.resumo_tarefas_anotacao(nota.id)
        tudo_pronto = total > 0 and concluidas == total
        cor_tipo = ft.Colors.GREEN_400 if tudo_pronto else ft.Colors.AMBER_300
        icone_tipo = (
            ft.Icons.TASK_ALT_ROUNDED if tudo_pronto else ft.Icons.CHECKLIST_ROUNDED
        )
        rotulo_tipo = "Tarefas"

        if total == 0:
            detalhes_controles.append(
                ft.Text(
                    "Nenhuma tarefa adicionada ainda.",
                    size=12,
                    color=ft.Colors.WHITE_54,
                    italic=True,
                )
            )
        else:
            progresso = concluidas / total
            itens = vm.itens_da_anotacao(nota.id)
            pendentes_preview = [i for i in itens if not i.concluida][:2]
            for item in pendentes_preview:
                detalhes_controles.append(
                    ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(
                                ft.Icons.CHECK_BOX_OUTLINE_BLANK_ROUNDED,
                                size=14,
                                color=ft.Colors.WHITE_54,
                            ),
                            ft.Text(
                                item.texto,
                                size=13,
                                color=ft.Colors.WHITE_70,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                expand=True,
                            ),
                        ],
                    )
                )
            detalhes_controles.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            " Lista concluída!"
                            if tudo_pronto
                            else f"{concluidas} de {total} concluída(s)",
                            size=12,
                            color=cor_tipo,
                            weight=ft.FontWeight.W_500,
                        ),
                        ft.Text(
                            f"{progresso * 100:.0f}%",
                            size=12,
                            color=ft.Colors.WHITE_54,
                        ),
                    ],
                )
            )
            detalhes_controles.append(
                ft.ProgressBar(
                    value=progresso,
                    color=cor_tipo,
                    bgcolor=ft.Colors.WHITE_12,
                )
            )
    else:
        cor_tipo = ft.Colors.BLUE_300
        icone_tipo = ft.Icons.ARTICLE_OUTLINED
        rotulo_tipo = "Documento"
        texto_limpo = (nota.conteudo or "").strip()
        palavras = len(texto_limpo.split()) if texto_limpo else 0
        if texto_limpo:
            detalhes_controles.append(
                ft.Text(
                    texto_limpo,
                    size=13,
                    color=ft.Colors.WHITE_70,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                )
            )
        else:
            detalhes_controles.append(
                ft.Text(
                    "Documento em branco — toque para escrever.",
                    size=12,
                    color=ft.Colors.WHITE_54,
                    italic=True,
                )
            )
        detalhes_controles.append(
            ft.Text(
                f"{palavras} palavra(s)",
                size=11,
                color=ft.Colors.WHITE_54,
            )
        )

    return ft.Container(
        on_click=lambda e: on_abrir(nota),
        ink=True,
        bgcolor=ft.Colors.BLUE_GREY_900,
        border_radius=14,
        border=ft.Border.all(1, ft.Colors.WHITE_12),
        padding=14,
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=10,
                            expand=True,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Container(
                                    width=36,
                                    height=36,
                                    border_radius=10,
                                    bgcolor=ft.Colors.BLACK_26,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(icone_tipo, color=cor_tipo, size=20),
                                ),
                                ft.Column(
                                    spacing=2,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            nota.titulo,
                                            size=16,
                                            weight=ft.FontWeight.BOLD,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Row(
                                            spacing=8,
                                            controls=[
                                                ft.Text(
                                                    rotulo_tipo,
                                                    size=11,
                                                    color=cor_tipo,
                                                    weight=ft.FontWeight.W_500,
                                                ),
                                                ft.Text("•", size=11, color=ft.Colors.WHITE_38),
                                                ft.Icon(
                                                    ft.Icons.FOLDER_OUTLINED,
                                                    size=12,
                                                    color=cor_pasta,
                                                ),
                                                ft.Text(
                                                    nome_pasta,
                                                    size=11,
                                                    color=ft.Colors.WHITE_70,
                                                    max_lines=1,
                                                    overflow=ft.TextOverflow.ELLIPSIS,
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.PopupMenuButton(
                            icon=ft.Icons.MORE_VERT,
                            tooltip="Opções da anotação",
                            items=[
                                ft.PopupMenuItem(
                                    content="Abrir",
                                    icon=ft.Icons.OPEN_IN_NEW,
                                    on_click=lambda e: on_abrir(nota),
                                ),
                                ft.PopupMenuItem(
                                    content="Mover de pasta",
                                    icon=ft.Icons.DRIVE_FILE_MOVE_OUTLINED,
                                    on_click=lambda e: on_mover(nota),
                                ),
                                ft.PopupMenuItem(
                                    content="Excluir",
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    on_click=lambda e: on_excluir(nota),
                                ),
                            ],
                        ),
                    ],
                ),
                *detalhes_controles,
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.Text(
                            f"Atualizado em {formatar_data_curta(nota.atualizado_em)}",
                            size=11,
                            color=ft.Colors.WHITE_38,
                        )
                    ],
                ),
            ],
        ),
    )


@ft.component
def NotesView():
    """
    Tela principal da seção de Anotações & Tarefas: gerencia pastas, filtros e listagem de notas.
    """
    app_state = AppState()
    vm = NotasViewModel()

    _, set_atualizar = ft.use_state(False)
    filtro_tipo, set_filtro_tipo = ft.use_state("todos")  # "todos", "tarefa", "documento"
    busca, set_busca = ft.use_state("")

    # Estado dos diálogos: None | dict com {"tipo": ...}
    modal, set_modal = ft.use_state(None)
    campo_nome_pasta, set_campo_nome_pasta = ft.use_state("")
    cor_pasta_escolhida, set_cor_pasta_escolhida = ft.use_state("BLUE_400")

    novo_tipo_nota, set_novo_tipo_nota = ft.use_state("tarefa")
    novo_titulo_nota, set_novo_titulo_nota = ft.use_state("")
    pasta_destino_id, set_pasta_destino_id = ft.use_state("sem_pasta")

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    filtro_pasta = app_state.pasta_filtro_ativa
    pasta_ativa_obj = (
        vm.obter_pasta_por_id(filtro_pasta) if isinstance(filtro_pasta, int) else None
    )

    def abrir_nota(nota: Anotacao):
        if nota.tipo == "tarefa":
            ft.context.page.navigate(f"/notes/task/{nota.id}")
        else:
            ft.context.page.navigate(f"/notes/doc/{nota.id}")

    # ---- Ações de Pastas ----
    def abrir_modal_criar_pasta(e=None):
        set_campo_nome_pasta("")
        set_cor_pasta_escolhida("BLUE_400")
        set_modal({"tipo": "criar_pasta"})

    def abrir_modal_editar_pasta(e=None):
        if pasta_ativa_obj is None:
            return
        set_campo_nome_pasta(pasta_ativa_obj.nome)
        set_cor_pasta_escolhida(pasta_ativa_obj.cor or "BLUE_400")
        set_modal({"tipo": "editar_pasta", "pasta_id": pasta_ativa_obj.id})

    def abrir_modal_excluir_pasta(e=None):
        if pasta_ativa_obj is None:
            return
        set_modal(
            {
                "tipo": "excluir_pasta",
                "pasta_id": pasta_ativa_obj.id,
                "nome": pasta_ativa_obj.nome,
            }
        )

    def confirmar_salvar_pasta(e=None):
        nome = campo_nome_pasta.strip()
        if not nome:
            mostrar_snackbar("Digite um nome para a pasta!", ft.Colors.RED_700)
            return
        if modal and modal["tipo"] == "criar_pasta":
            nova = app_state.criar_pasta(nome=nome, cor=cor_pasta_escolhida)
            app_state.definir_pasta_filtro(nova.id)
            set_modal(None)
            mostrar_snackbar(f"Pasta '{nova.nome}' criada!")
        elif modal and modal["tipo"] == "editar_pasta":
            app_state.atualizar_pasta(
                id_pasta=modal["pasta_id"],
                nome=nome,
                cor=cor_pasta_escolhida,
            )
            set_modal(None)
            mostrar_snackbar("Pasta atualizada!")

    def confirmar_excluir_pasta(e=None):
        if modal and modal["tipo"] == "excluir_pasta":
            nome = modal["nome"]
            app_state.remover_pasta(modal["pasta_id"])
            set_modal(None)
            mostrar_snackbar(f"Pasta '{nome}' excluída (notas movidas para 'Sem pasta').")

    # ---- Ações de Anotações ----
    def abrir_modal_nova_nota(tipo_inicial: str = "tarefa"):
        set_novo_tipo_nota(tipo_inicial)
        set_novo_titulo_nota("")
        if isinstance(filtro_pasta, int):
            set_pasta_destino_id(str(filtro_pasta))
        else:
            set_pasta_destino_id("sem_pasta")
        set_modal({"tipo": "nova_nota"})

    def confirmar_criar_nota(e=None):
        titulo = novo_titulo_nota.strip()
        if not titulo:
            titulo = (
                "Nova Lista de Tarefas"
                if novo_tipo_nota == "tarefa"
                else "Novo Documento"
            )
        pid = None if pasta_destino_id == "sem_pasta" else int(pasta_destino_id)
        nota = app_state.criar_anotacao(
            titulo=titulo,
            tipo=novo_tipo_nota,
            pasta_id=pid,
        )
        set_modal(None)
        abrir_nota(nota)

    def abrir_modal_mover_nota(nota: Anotacao):
        set_pasta_destino_id(str(nota.pasta_id) if nota.pasta_id is not None else "sem_pasta")
        set_modal({"tipo": "mover_nota", "nota_id": nota.id, "titulo": nota.titulo})

    def confirmar_mover_nota(e=None):
        if modal and modal["tipo"] == "mover_nota":
            pid = None if pasta_destino_id == "sem_pasta" else int(pasta_destino_id)
            app_state.mover_anotacao_pasta(id_anotacao=modal["nota_id"], pasta_id=pid)
            set_modal(None)
            mostrar_snackbar("Anotação movida com sucesso!")

    def abrir_modal_excluir_nota(nota: Anotacao):
        set_modal({"tipo": "excluir_nota", "nota_id": nota.id, "titulo": nota.titulo})

    def confirmar_excluir_nota(e=None):
        if modal and modal["tipo"] == "excluir_nota":
            titulo = modal["titulo"]
            app_state.remover_anotacao(modal["nota_id"])
            set_modal(None)
            mostrar_snackbar(f"'{titulo}' excluída!")

    # ---- Construção do Dialog Ativo ----
    opcoes_dropdown_pastas = [
        ft.dropdown.Option(key="sem_pasta", text="Sem pasta"),
        *[ft.dropdown.Option(key=str(p.id), text=p.nome) for p in vm.pastas],
    ]

    dialog_ativo = None
    if modal is not None:
        tipo_modal = modal["tipo"]

        if tipo_modal in ("criar_pasta", "editar_pasta"):
            seletores_cor = [
                ft.Container(
                    width=32,
                    height=32,
                    border_radius=16,
                    bgcolor=cor_obj,
                    tooltip=rotulo_cor,
                    border=ft.Border.all(
                        3 if cor_pasta_escolhida == chave_cor else 1,
                        ft.Colors.WHITE if cor_pasta_escolhida == chave_cor else ft.Colors.BLACK_26,
                    ),
                    on_click=lambda e, c=chave_cor: set_cor_pasta_escolhida(c),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.CHECK, size=16, color=ft.Colors.BLACK)
                    if cor_pasta_escolhida == chave_cor
                    else None,
                )
                for rotulo_cor, chave_cor, cor_obj in OPCOES_CORES_PASTA
            ]
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Nova Pasta" if tipo_modal == "criar_pasta" else "Editar Pasta"
                ),
                content=ft.Column(
                    tight=True,
                    spacing=14,
                    controls=[
                        ft.TextField(
                            label="Nome da pasta",
                            hint_text="Ex: Faculdade, Trabalho, Casa...",
                            value=campo_nome_pasta,
                            autofocus=True,
                            on_change=lambda e: set_campo_nome_pasta(e.control.value),
                            on_submit=confirmar_salvar_pasta,
                        ),
                        ft.Text("Cor da pasta:", size=13, color=ft.Colors.WHITE_70),
                        ft.Row(spacing=10, controls=seletores_cor),
                    ],
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Salvar",
                        bgcolor=ft.Colors.BLUE_600,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_salvar_pasta,
                    ),
                ],
            )

        elif tipo_modal == "excluir_pasta":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Excluir Pasta"),
                content=ft.Text(
                    f"Deseja excluir a pasta '{modal['nome']}'?\n\n"
                    "Suas anotações não serão apagadas — elas ficarão em 'Sem pasta'."
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Excluir Pasta",
                        bgcolor=ft.Colors.RED_700,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_excluir_pasta,
                    ),
                ],
            )

        elif tipo_modal == "nova_nota":
            eh_t = novo_tipo_nota == "tarefa"
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Nova Anotação"),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Text(
                            "Escolha o estilo da anotação:",
                            size=13,
                            color=ft.Colors.WHITE_70,
                        ),
                        ft.Row(
                            spacing=10,
                            controls=[
                                ft.Container(
                                    expand=True,
                                    ink=True,
                                    on_click=lambda e: set_novo_tipo_nota("tarefa"),
                                    padding=12,
                                    border_radius=12,
                                    bgcolor=ft.Colors.BROWN_900
                                    if eh_t
                                    else ft.Colors.BLUE_GREY_900,
                                    border=ft.Border.all(
                                        2 if eh_t else 1,
                                        ft.Colors.AMBER_400
                                        if eh_t
                                        else ft.Colors.WHITE_12,
                                    ),
                                    content=ft.Column(
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=4,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.CHECKLIST_ROUNDED,
                                                color=ft.Colors.AMBER_300,
                                                size=26,
                                            ),
                                            ft.Text(
                                                "Tarefas",
                                                weight=ft.FontWeight.BOLD,
                                                size=13,
                                            ),
                                            ft.Text(
                                                "To-Do / Checklist",
                                                size=11,
                                                color=ft.Colors.WHITE_54,
                                                text_align=ft.TextAlign.CENTER,
                                            ),
                                        ],
                                    ),
                                ),
                                ft.Container(
                                    expand=True,
                                    ink=True,
                                    on_click=lambda e: set_novo_tipo_nota("documento"),
                                    padding=12,
                                    border_radius=12,
                                    bgcolor=ft.Colors.BLUE_900
                                    if not eh_t
                                    else ft.Colors.BLUE_GREY_900,
                                    border=ft.Border.all(
                                        2 if not eh_t else 1,
                                        ft.Colors.BLUE_300
                                        if not eh_t
                                        else ft.Colors.WHITE_12,
                                    ),
                                    content=ft.Column(
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=4,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.ARTICLE_OUTLINED,
                                                color=ft.Colors.BLUE_300,
                                                size=26,
                                            ),
                                            ft.Text(
                                                "Documento",
                                                weight=ft.FontWeight.BOLD,
                                                size=13,
                                            ),
                                            ft.Text(
                                                "Estilo Word",
                                                size=11,
                                                color=ft.Colors.WHITE_54,
                                                text_align=ft.TextAlign.CENTER,
                                            ),
                                        ],
                                    ),
                                ),
                            ],
                        ),
                        ft.TextField(
                            label="Título da anotação",
                            hint_text="Ex: Metas da semana"
                            if eh_t
                            else "Ex: Resumo da reunião",
                            value=novo_titulo_nota,
                            autofocus=True,
                            on_change=lambda e: set_novo_titulo_nota(e.control.value),
                            on_submit=confirmar_criar_nota,
                        ),
                        ft.Dropdown(
                            label="Guardar na pasta",
                            value=pasta_destino_id,
                            options=opcoes_dropdown_pastas,
                            on_select=lambda e: set_pasta_destino_id(e.control.value),
                        ),
                    ],
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Criar e Abrir",
                        bgcolor=ft.Colors.BLUE_600,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_criar_nota,
                    ),
                ],
            )

        elif tipo_modal == "mover_nota":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Mover Anotação"),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Text(
                            f"Selecione a pasta para '{modal['titulo']}':",
                            size=13,
                            color=ft.Colors.WHITE_70,
                        ),
                        ft.Dropdown(
                            label="Pasta de destino",
                            value=pasta_destino_id,
                            options=opcoes_dropdown_pastas,
                            on_select=lambda e: set_pasta_destino_id(e.control.value),
                        ),
                    ],
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Mover",
                        bgcolor=ft.Colors.BLUE_600,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_mover_nota,
                    ),
                ],
            )

        elif tipo_modal == "excluir_nota":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Excluir Anotação"),
                content=ft.Text(
                    f"Tem certeza que deseja excluir '{modal['titulo']}' permanentemente?"
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: set_modal(None)),
                    ft.Button(
                        "Excluir",
                        bgcolor=ft.Colors.RED_700,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_excluir_nota,
                    ),
                ],
            )

    ft.use_dialog(dialog_ativo)

    # ---- Pastas e Lista Filtrada ----
    pills_pastas: list[ft.Control] = [
        PastaFiltroPill(
            rotulo="Todas",
            quantidade=vm.contar_anotacoes_na_pasta("todas"),
            selecionado=filtro_pasta == "todas",
            icone=ft.Icons.ALL_INBOX_ROUNDED,
            cor_icone=ft.Colors.BLUE_300,
            on_click=lambda e: app_state.definir_pasta_filtro("todas"),
        ),
        PastaFiltroPill(
            rotulo="Sem pasta",
            quantidade=vm.contar_anotacoes_na_pasta("sem_pasta"),
            selecionado=filtro_pasta == "sem_pasta",
            icone=ft.Icons.FOLDER_OFF_OUTLINED,
            cor_icone=ft.Colors.WHITE_54,
            on_click=lambda e: app_state.definir_pasta_filtro("sem_pasta"),
        ),
    ]

    for p in vm.pastas:
        pills_pastas.append(
            PastaFiltroPill(
                rotulo=p.nome,
                quantidade=vm.contar_anotacoes_na_pasta(p.id),
                selecionado=filtro_pasta == p.id,
                icone=ft.Icons.FOLDER_ROUNDED,
                cor_icone=resolver_cor_pasta(p.cor),
                on_click=lambda e, pid=p.id: app_state.definir_pasta_filtro(pid),
            )
        )

    pills_pastas.append(
        ft.Container(
            on_click=abrir_modal_criar_pasta,
            ink=True,
            border_radius=20,
            border=ft.Border.all(1, ft.Colors.WHITE_24),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            content=ft.Row(
                tight=True,
                spacing=4,
                controls=[
                    ft.Icon(ft.Icons.ADD, size=16, color=ft.Colors.BLUE_300),
                    ft.Text("Nova Pasta", size=12, color=ft.Colors.BLUE_300),
                ],
            ),
        )
    )

    notas_filtradas = vm.filtrar_anotacoes(
        filtro_pasta=filtro_pasta,
        filtro_tipo=filtro_tipo,
        busca=busca,
    )

    def _botao_tipo(valor: str, rotulo: str, icone) -> ft.Control:
        ativo = filtro_tipo == valor
        return ft.Container(
            expand=True,
            ink=True,
            on_click=lambda e: set_filtro_tipo(valor),
            bgcolor=ft.Colors.BLUE_700 if ativo else ft.Colors.BLUE_GREY_900,
            border_radius=10,
            padding=ft.Padding.symmetric(horizontal=8, vertical=8),
            alignment=ft.Alignment.CENTER,
            content=ft.Row(
                tight=True,
                spacing=5,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        icone,
                        size=15,
                        color=ft.Colors.WHITE if ativo else ft.Colors.WHITE_54,
                    ),
                    ft.Text(
                        rotulo,
                        size=12,
                        weight=ft.FontWeight.BOLD if ativo else ft.FontWeight.NORMAL,
                        color=ft.Colors.WHITE if ativo else ft.Colors.WHITE_70,
                    ),
                ],
            ),
        )

    barra_pasta_selecionada = []
    if pasta_ativa_obj is not None:
        barra_pasta_selecionada.append(
            ft.Container(
                bgcolor=ft.Colors.BLACK_26,
                border_radius=10,
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(
                                    ft.Icons.FOLDER_ROUNDED,
                                    color=resolver_cor_pasta(pasta_ativa_obj.cor),
                                    size=18,
                                ),
                                ft.Text(
                                    f"Pasta: {pasta_ativa_obj.nome}",
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                        ),
                        ft.Row(
                            tight=True,
                            spacing=2,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    icon_size=18,
                                    tooltip="Renomear ou mudar cor da pasta",
                                    on_click=abrir_modal_editar_pasta,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_size=18,
                                    icon_color=ft.Colors.RED_300,
                                    tooltip="Excluir pasta",
                                    on_click=abrir_modal_excluir_pasta,
                                ),
                            ],
                        ),
                    ],
                ),
            )
        )

    controles_lista: list[ft.Control] = [
        AnotacaoCard(
            nota=nota,
            vm=vm,
            on_abrir=abrir_nota,
            on_mover=abrir_modal_mover_nota,
            on_excluir=abrir_modal_excluir_nota,
        )
        for nota in notas_filtradas
    ]

    if not controles_lista:
        controles_lista.append(
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=8, vertical=24),
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        ft.Icon(
                            ft.Icons.NOTE_ALT_OUTLINED,
                            size=52,
                            color=ft.Colors.WHITE_24,
                        ),
                        ft.Text(
                            "Nenhuma anotação encontrada aqui.",
                            size=15,
                            color=ft.Colors.WHITE_54,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Column(
                            spacing=10,
                            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                            controls=[
                                ft.Container(
                                    on_click=lambda e: abrir_modal_nova_nota("tarefa"),
                                    ink=True,
                                    bgcolor=ft.Colors.BLUE_GREY_900,
                                    border=ft.Border.all(1, ft.Colors.AMBER_400),
                                    border_radius=12,
                                    padding=ft.Padding.symmetric(
                                        horizontal=16, vertical=14
                                    ),
                                    content=ft.Row(
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Row(
                                                spacing=12,
                                                expand=True,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.CHECKLIST_ROUNDED,
                                                        color=ft.Colors.AMBER_300,
                                                        size=24,
                                                    ),
                                                    ft.Column(
                                                        spacing=2,
                                                        expand=True,
                                                        controls=[
                                                            ft.Text(
                                                                "Nova Lista de Tarefas",
                                                                size=15,
                                                                weight=ft.FontWeight.BOLD,
                                                                color=ft.Colors.WHITE,
                                                            ),
                                                            ft.Text(
                                                                "Checklist To-Do com confirmação de conclusão",
                                                                size=12,
                                                                color=ft.Colors.WHITE_54,
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            ),
                                            ft.Icon(
                                                ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                                color=ft.Colors.WHITE_54,
                                            ),
                                        ],
                                    ),
                                ),
                                ft.Container(
                                    on_click=lambda e: abrir_modal_nova_nota("documento"),
                                    ink=True,
                                    bgcolor=ft.Colors.BLUE_GREY_900,
                                    border=ft.Border.all(1, ft.Colors.BLUE_400),
                                    border_radius=12,
                                    padding=ft.Padding.symmetric(
                                        horizontal=16, vertical=14
                                    ),
                                    content=ft.Row(
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Row(
                                                spacing=12,
                                                expand=True,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.ARTICLE_OUTLINED,
                                                        color=ft.Colors.BLUE_300,
                                                        size=24,
                                                    ),
                                                    ft.Column(
                                                        spacing=2,
                                                        expand=True,
                                                        controls=[
                                                            ft.Text(
                                                                "Novo Documento",
                                                                size=15,
                                                                weight=ft.FontWeight.BOLD,
                                                                color=ft.Colors.WHITE,
                                                            ),
                                                            ft.Text(
                                                                "Editor de texto estilo Word com formatação",
                                                                size=12,
                                                                color=ft.Colors.WHITE_54,
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            ),
                                            ft.Icon(
                                                ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                                color=ft.Colors.WHITE_54,
                                            ),
                                        ],
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            )
        )

    return ft.View(
        route="/notes",
        appbar=ft.AppBar(
            leading=ft.IconButton(
                icon=ft.Icons.GRID_VIEW_ROUNDED,
                tooltip="Voltar ao Hub Principal",
                on_click=lambda e: ft.context.page.navigate("/"),
            ),
            automatically_imply_leading=False,
            title=ft.Text("Anotações & Tarefas"),
            bgcolor=ft.Colors.SURFACE_BRIGHT,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.CREATE_NEW_FOLDER_OUTLINED,
                    tooltip="Criar Nova Pasta",
                    on_click=abrir_modal_criar_pasta,
                ),
            ],
        ),
        floating_action_button=ft.FloatingActionButton(
            icon=ft.Icons.ADD,
            tooltip="Nova Anotação",
            bgcolor=ft.Colors.BLUE_500,
            on_click=lambda e: abrir_modal_nova_nota("tarefa"),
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
                            ft.Row(
                                scroll=ft.ScrollMode.AUTO,
                                spacing=8,
                                controls=pills_pastas,
                            ),
                            *barra_pasta_selecionada,
                            ft.TextField(
                                hint_text="Buscar anotações ou tarefas...",
                                prefix_icon=ft.Icons.SEARCH,
                                value=busca,
                                dense=True,
                                border=ft.OutlineInputBorder(border_radius=12),
                                on_change=lambda e: set_busca(e.control.value),
                                suffix=ft.IconButton(
                                    icon=ft.Icons.CLEAR,
                                    icon_size=16,
                                    tooltip="Limpar busca",
                                    on_click=lambda e: set_busca(""),
                                )
                                if busca
                                else None,
                            ),
                            ft.Row(
                                spacing=8,
                                controls=[
                                    _botao_tipo("todos", "Todos", ft.Icons.APPS_ROUNDED),
                                    _botao_tipo(
                                        "tarefa",
                                        "Tarefas",
                                        ft.Icons.CHECKLIST_ROUNDED,
                                    ),
                                    _botao_tipo(
                                        "documento",
                                        "Documentos",
                                        ft.Icons.ARTICLE_OUTLINED,
                                    ),
                                ],
                            ),
                            ft.Column(
                                expand=True,
                                scroll=ft.ScrollMode.AUTO,
                                spacing=10,
                                controls=controles_lista,
                            ),
                        ],
                    ),
                ),
            )
        ],
    )
