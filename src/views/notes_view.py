import datetime
import flet as ft
import flet_shadcn_ui as shad
from models.anotacao import Anotacao
from state.app_state import AppState
from theme.design_system import (
    PaletaTema,
    barra_topo_brutal,
    borda_brutal,
    botao_icone_quadrado,
    envolver_shad_theme,
    fab_quadrado_brutal,
    obter_paleta,
    sombra_brutal,
)
from viewmodels.notas_viewmodel import NotasViewModel


OPCOES_CORES_PASTA = [
    ("Vinho", "CRIMSON", "#7A181B"),
    ("Floresta", "GREEN", "#1E4F2D"),
    ("Ameixa", "PLUM", "#4B2040"),
    ("Âmbar", "AMBER_400", "#B45309"),
    ("Azul", "BLUE_400", "#1D4ED8"),
    ("Ardósia", "SLATE", "#334155"),
]

_MAPA_CORES_PASTA = {chave: hex_cor for _, chave, hex_cor in OPCOES_CORES_PASTA}
_MAPA_CORES_PASTA.update(
    {
        "RED_400": "#7A181B",
        "GREEN_400": "#1E4F2D",
        "PURPLE_400": "#4B2040",
        "CYAN_400": "#0E7490",
    }
)


def resolver_cor_pasta(nome_cor: str | None) -> str:
    if not nome_cor:
        return "#7A181B"
    return _MAPA_CORES_PASTA.get(nome_cor, "#7A181B")


def formatar_data_curta(dt) -> str:
    if isinstance(dt, datetime.datetime):
        return dt.strftime("%d/%m/%Y %H:%M")
    if isinstance(dt, datetime.date):
        return dt.strftime("%d/%m/%Y")
    return str(dt or "")


def mostrar_snackbar(texto: str, cor="#1E4F2D"):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto, color="#FFFFFF"), open=True, bgcolor=cor)
    )
    ft.context.page.update()


@ft.component
def PastaFiltroPill(
    rotulo: str,
    quantidade: int,
    selecionado: bool,
    icone,
    cor_pill: str,
    pal: PaletaTema,
    on_click,
):
    cor_borda = (
        ("#111111" if not pal.is_dark else "#FFFFFF")
        if selecionado
        else pal.border
    )
    return ft.Container(
        on_click=on_click,
        ink=True,
        bgcolor=cor_pill,
        border=ft.Border.all(2.2 if selecionado else 1.5, cor_borda),
        shadow=sombra_brutal(pal, 2, 2),
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=12, vertical=7),
        content=ft.Row(
            tight=True,
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(icone, size=14, color="#FFFFFF"),
                ft.Text(
                    rotulo,
                    size=12,
                    weight=ft.FontWeight.W_800
                    if selecionado
                    else ft.FontWeight.W_600,
                    color="#FFFFFF",
                ),
                ft.Container(
                    bgcolor="#FFFFFF" if not pal.is_dark else "#141519",
                    border_radius=10,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=1),
                    content=ft.Text(
                        str(quantidade),
                        size=11,
                        weight=ft.FontWeight.BOLD,
                        color="#141414" if not pal.is_dark else "#FFFFFF",
                    ),
                ),
            ],
        ),
    )


@ft.component
def BannerAcaoNota(
    titulo: str,
    subtitulo: str,
    icone,
    bgcolor: str,
    pal: PaletaTema,
    on_click,
):
    return ft.Container(
        on_click=on_click,
        ink=True,
        bgcolor=bgcolor,
        border_radius=12,
        border=ft.Border.all(
            2, "#141414" if not pal.is_dark else pal.border_strong
        ),
        shadow=sombra_brutal(pal, 3, 3),
        padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=14,
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(icone, color="#FFFFFF", size=22),
                        ft.Column(
                            spacing=2,
                            expand=True,
                            controls=[
                                ft.Text(
                                    titulo,
                                    size=15,
                                    weight=ft.FontWeight.W_800,
                                    color="#FFFFFF",
                                ),
                                ft.Text(
                                    subtitulo,
                                    size=12,
                                    color="#E8E3D8",
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Container(
                    width=30,
                    height=30,
                    border_radius=7,
                    bgcolor="#181A1F",
                    border=ft.Border.all(
                        1.5, "#141414" if not pal.is_dark else pal.border
                    ),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        shad.LucideIcons.CHEVRON_RIGHT,
                        size=16,
                        color="#FFFFFF",
                    ),
                ),
            ],
        ),
    )


@ft.component
def AnotacaoCard(
    nota: Anotacao,
    vm: NotasViewModel,
    pal: PaletaTema,
    on_abrir,
    on_mover,
    on_excluir,
):
    eh_tarefa = nota.tipo == "tarefa"
    pasta = vm.obter_pasta_por_id(nota.pasta_id)
    nome_pasta = pasta.nome if pasta else "Sem pasta"
    cor_pasta = resolver_cor_pasta(pasta.cor) if pasta else pal.plum

    detalhes_controles: list[ft.Control] = []

    if eh_tarefa:
        concluidas, total = vm.resumo_tarefas_anotacao(nota.id)
        tudo_pronto = total > 0 and concluidas == total
        cor_box = pal.green if tudo_pronto else pal.crimson
        icone_tipo = shad.LucideIcons.LIST_TODO
        rotulo_tipo = "Tarefas"

        if total == 0:
            detalhes_controles.append(
                ft.Text(
                    "Nenhuma tarefa adicionada ainda.",
                    size=12,
                    color=pal.text_muted,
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
                                color=pal.text_muted,
                            ),
                            ft.Text(
                                item.texto,
                                size=13,
                                color=pal.text_secondary,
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
                            "Lista concluída!"
                            if tudo_pronto
                            else f"{concluidas} de {total} concluída(s)",
                            size=12,
                            color=pal.green
                            if (tudo_pronto and not pal.is_dark)
                            else ("#4ADE80" if tudo_pronto else pal.crimson_text_accent),
                            weight=ft.FontWeight.W_700,
                        ),
                        ft.Text(
                            f"{progresso * 100:.0f}%",
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=pal.text_muted,
                        ),
                    ],
                )
            )
            detalhes_controles.append(
                ft.ProgressBar(
                    value=progresso,
                    color=pal.green if tudo_pronto else pal.crimson,
                    bgcolor=pal.card_alt_bg,
                    bar_height=6,
                    border_radius=3,
                )
            )
    else:
        cor_box = pal.green if not pal.is_dark else pal.plum
        icone_tipo = shad.LucideIcons.FILE_TEXT
        rotulo_tipo = "Documento"
        texto_limpo = (nota.conteudo or "").strip()
        palavras = len(texto_limpo.split()) if texto_limpo else 0
        if texto_limpo:
            detalhes_controles.append(
                ft.Text(
                    texto_limpo,
                    size=13,
                    color=pal.text_secondary,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                )
            )
        else:
            detalhes_controles.append(
                ft.Text(
                    "Documento em branco — toque para escrever.",
                    size=12,
                    color=pal.text_muted,
                    italic=True,
                )
            )
        detalhes_controles.append(
            ft.Text(
                f"{palavras} palavra(s)",
                size=11,
                color=pal.text_muted,
            )
        )

    return ft.Container(
        on_click=lambda e: on_abrir(nota),
        ink=True,
        bgcolor=pal.card_bg,
        border_radius=12,
        border=borda_brutal(pal, largura=1.8),
        shadow=sombra_brutal(pal, 3, 3),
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
                                    width=38,
                                    height=38,
                                    border_radius=9,
                                    bgcolor=cor_box,
                                    border=ft.Border.all(1.5, "#141414"),
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(
                                        icone_tipo, color="#FFFFFF", size=19
                                    ),
                                ),
                                ft.Column(
                                    spacing=2,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            nota.titulo,
                                            size=16,
                                            weight=ft.FontWeight.W_800,
                                            color=pal.text_primary,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Row(
                                            spacing=6,
                                            controls=[
                                                ft.Text(
                                                    rotulo_tipo,
                                                    size=11,
                                                    color=pal.text_secondary,
                                                    weight=ft.FontWeight.W_600,
                                                ),
                                                ft.Text(
                                                    "•",
                                                    size=11,
                                                    color=pal.text_muted,
                                                ),
                                                ft.Icon(
                                                    shad.LucideIcons.FOLDER,
                                                    size=12,
                                                    color=cor_pasta
                                                    if not pal.is_dark
                                                    else "#E2DCE8",
                                                ),
                                                ft.Text(
                                                    nome_pasta,
                                                    size=11,
                                                    color=pal.text_secondary,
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
                            icon_color=pal.text_primary,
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
                            color=pal.text_muted,
                        )
                    ],
                ),
            ],
        ),
    )


@ft.component
def NotesView():
    """
    Tela principal de Anotações & Tarefas (/notes) em estilo Neo-Brutalist Shadcn.
    """
    app_state = AppState()
    vm = NotasViewModel()

    _, set_atualizar = ft.use_state(False)
    filtro_tipo, set_filtro_tipo = ft.use_state("todos")
    busca, set_busca = ft.use_state("")

    modal, set_modal = ft.use_state(None)
    campo_nome_pasta, set_campo_nome_pasta = ft.use_state("")
    cor_pasta_escolhida, set_cor_pasta_escolhida = ft.use_state("CRIMSON")

    novo_tipo_nota, set_novo_tipo_nota = ft.use_state("tarefa")
    novo_titulo_nota, set_novo_titulo_nota = ft.use_state("")
    pasta_destino_id, set_pasta_destino_id = ft.use_state("sem_pasta")

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    filtro_pasta = app_state.pasta_filtro_ativa
    pasta_ativa_obj = (
        vm.obter_pasta_por_id(filtro_pasta)
        if isinstance(filtro_pasta, int)
        else None
    )

    def abrir_nota(nota: Anotacao):
        if nota.tipo == "tarefa":
            ft.context.page.navigate(f"/notes/task/{nota.id}")
        else:
            ft.context.page.navigate(f"/notes/doc/{nota.id}")

    # ---- Ações de Pastas ----
    def abrir_modal_criar_pasta(e=None):
        set_campo_nome_pasta("")
        set_cor_pasta_escolhida("CRIMSON")
        set_modal({"tipo": "criar_pasta"})

    def abrir_modal_editar_pasta(e=None):
        if pasta_ativa_obj is None:
            return
        set_campo_nome_pasta(pasta_ativa_obj.nome)
        set_cor_pasta_escolhida(pasta_ativa_obj.cor or "CRIMSON")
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
            mostrar_snackbar("Digite um nome para a pasta!", pal.crimson)
            return
        if modal and modal["tipo"] == "criar_pasta":
            nova = app_state.criar_pasta(nome=nome, cor=cor_pasta_escolhida)
            app_state.definir_pasta_filtro(nova.id)
            set_modal(None)
            mostrar_snackbar(f"Pasta '{nova.nome}' criada!", pal.green)
        elif modal and modal["tipo"] == "editar_pasta":
            app_state.atualizar_pasta(
                id_pasta=modal["pasta_id"],
                nome=nome,
                cor=cor_pasta_escolhida,
            )
            set_modal(None)
            mostrar_snackbar("Pasta atualizada!", pal.green)

    def confirmar_excluir_pasta(e=None):
        if modal and modal["tipo"] == "excluir_pasta":
            nome = modal["nome"]
            app_state.remover_pasta(modal["pasta_id"])
            set_modal(None)
            mostrar_snackbar(
                f"Pasta '{nome}' excluída (notas movidas para 'Sem pasta').",
                pal.green,
            )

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
        set_pasta_destino_id(
            str(nota.pasta_id) if nota.pasta_id is not None else "sem_pasta"
        )
        set_modal(
            {"tipo": "mover_nota", "nota_id": nota.id, "titulo": nota.titulo}
        )

    def confirmar_mover_nota(e=None):
        if modal and modal["tipo"] == "mover_nota":
            pid = (
                None
                if pasta_destino_id == "sem_pasta"
                else int(pasta_destino_id)
            )
            app_state.mover_anotacao_pasta(
                id_anotacao=modal["nota_id"], pasta_id=pid
            )
            set_modal(None)
            mostrar_snackbar("Anotação movida com sucesso!", pal.green)

    def abrir_modal_excluir_nota(nota: Anotacao):
        set_modal(
            {"tipo": "excluir_nota", "nota_id": nota.id, "titulo": nota.titulo}
        )

    def confirmar_excluir_nota(e=None):
        if modal and modal["tipo"] == "excluir_nota":
            titulo = modal["titulo"]
            app_state.remover_anotacao(modal["nota_id"])
            set_modal(None)
            mostrar_snackbar(f"'{titulo}' excluída!", pal.green)

    # ---- Diálogos ----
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
                    bgcolor=hex_cor,
                    tooltip=rotulo_cor,
                    border=ft.Border.all(
                        3 if cor_pasta_escolhida == chave_cor else 1.5,
                        pal.text_primary
                        if cor_pasta_escolhida == chave_cor
                        else pal.border,
                    ),
                    on_click=lambda e, c=chave_cor: set_cor_pasta_escolhida(c),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.CHECK, size=16, color="#FFFFFF")
                    if cor_pasta_escolhida == chave_cor
                    else None,
                )
                for rotulo_cor, chave_cor, hex_cor in OPCOES_CORES_PASTA
            ]
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Nova Pasta"
                    if tipo_modal == "criar_pasta"
                    else "Editar Pasta",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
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
                            on_change=lambda e: set_campo_nome_pasta(
                                e.control.value
                            ),
                            on_submit=confirmar_salvar_pasta,
                        ),
                        ft.Text(
                            "Cor da pasta:",
                            size=13,
                            color=pal.text_secondary,
                        ),
                        ft.Row(spacing=10, controls=seletores_cor),
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Salvar",
                        bgcolor=pal.crimson,
                        color="#FFFFFF",
                        on_click=confirmar_salvar_pasta,
                    ),
                ],
            )

        elif tipo_modal == "excluir_pasta":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Excluir Pasta",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Text(
                    f"Deseja excluir a pasta '{modal['nome']}'?\n\n"
                    "Suas anotações não serão apagadas — elas ficarão em 'Sem pasta'.",
                    color=pal.text_secondary,
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Excluir Pasta",
                        bgcolor=pal.crimson,
                        color="#FFFFFF",
                        on_click=confirmar_excluir_pasta,
                    ),
                ],
            )

        elif tipo_modal == "nova_nota":
            eh_t = novo_tipo_nota == "tarefa"
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Nova Anotação",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Text(
                            "Escolha o estilo da anotação:",
                            size=13,
                            color=pal.text_secondary,
                        ),
                        ft.Row(
                            spacing=10,
                            controls=[
                                ft.Container(
                                    expand=True,
                                    ink=True,
                                    on_click=lambda e: set_novo_tipo_nota(
                                        "tarefa"
                                    ),
                                    padding=12,
                                    border_radius=10,
                                    bgcolor=pal.crimson
                                    if eh_t
                                    else pal.card_alt_bg,
                                    border=ft.Border.all(
                                        2,
                                        "#141414"
                                        if not pal.is_dark
                                        else pal.border_strong,
                                    ),
                                    content=ft.Column(
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=4,
                                        controls=[
                                            ft.Icon(
                                                shad.LucideIcons.LIST_TODO,
                                                color="#FFFFFF"
                                                if eh_t
                                                else pal.text_primary,
                                                size=24,
                                            ),
                                            ft.Text(
                                                "Tarefas",
                                                weight=ft.FontWeight.BOLD,
                                                size=13,
                                                color="#FFFFFF"
                                                if eh_t
                                                else pal.text_primary,
                                            ),
                                            ft.Text(
                                                "To-Do / Checklist",
                                                size=11,
                                                color="#EAE5D7"
                                                if eh_t
                                                else pal.text_muted,
                                                text_align=ft.TextAlign.CENTER,
                                            ),
                                        ],
                                    ),
                                ),
                                ft.Container(
                                    expand=True,
                                    ink=True,
                                    on_click=lambda e: set_novo_tipo_nota(
                                        "documento"
                                    ),
                                    padding=12,
                                    border_radius=10,
                                    bgcolor=(
                                        pal.green
                                        if not pal.is_dark
                                        else pal.plum
                                    )
                                    if not eh_t
                                    else pal.card_alt_bg,
                                    border=ft.Border.all(
                                        2,
                                        "#141414"
                                        if not pal.is_dark
                                        else pal.border_strong,
                                    ),
                                    content=ft.Column(
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=4,
                                        controls=[
                                            ft.Icon(
                                                shad.LucideIcons.FILE_TEXT,
                                                color="#FFFFFF"
                                                if not eh_t
                                                else pal.text_primary,
                                                size=24,
                                            ),
                                            ft.Text(
                                                "Documento",
                                                weight=ft.FontWeight.BOLD,
                                                size=13,
                                                color="#FFFFFF"
                                                if not eh_t
                                                else pal.text_primary,
                                            ),
                                            ft.Text(
                                                "Estilo Word",
                                                size=11,
                                                color="#EAE5D7"
                                                if not eh_t
                                                else pal.text_muted,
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
                            on_change=lambda e: set_novo_titulo_nota(
                                e.control.value
                            ),
                            on_submit=confirmar_criar_nota,
                        ),
                        ft.Dropdown(
                            label="Guardar na pasta",
                            value=pasta_destino_id,
                            options=opcoes_dropdown_pastas,
                            on_select=lambda e: set_pasta_destino_id(
                                e.control.value
                            ),
                        ),
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Criar e Abrir",
                        bgcolor=pal.crimson,
                        color="#FFFFFF",
                        on_click=confirmar_criar_nota,
                    ),
                ],
            )

        elif tipo_modal == "mover_nota":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Mover Anotação",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Text(
                            f"Selecione a pasta para '{modal['titulo']}':",
                            size=13,
                            color=pal.text_secondary,
                        ),
                        ft.Dropdown(
                            label="Pasta de destino",
                            value=pasta_destino_id,
                            options=opcoes_dropdown_pastas,
                            on_select=lambda e: set_pasta_destino_id(
                                e.control.value
                            ),
                        ),
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Mover",
                        bgcolor=pal.green,
                        color="#FFFFFF",
                        on_click=confirmar_mover_nota,
                    ),
                ],
            )

        elif tipo_modal == "excluir_nota":
            dialog_ativo = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Excluir Anotação",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Text(
                    f"Tem certeza que deseja excluir '{modal['titulo']}' permanentemente?",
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
                        on_click=confirmar_excluir_nota,
                    ),
                ],
            )

    ft.use_dialog(dialog_ativo)

    # ---- Pills de Pastas ----
    pills_pastas: list[ft.Control] = [
        PastaFiltroPill(
            rotulo="Todas",
            quantidade=vm.contar_anotacoes_na_pasta("todas"),
            selecionado=filtro_pasta == "todas",
            icone=ft.Icons.ALL_INBOX_ROUNDED,
            cor_pill=pal.green,
            pal=pal,
            on_click=lambda e: app_state.definir_pasta_filtro("todas"),
        ),
        PastaFiltroPill(
            rotulo="Sem pasta",
            quantidade=vm.contar_anotacoes_na_pasta("sem_pasta"),
            selecionado=filtro_pasta == "sem_pasta",
            icone=ft.Icons.FOLDER_OFF_OUTLINED,
            cor_pill=pal.plum,
            pal=pal,
            on_click=lambda e: app_state.definir_pasta_filtro("sem_pasta"),
        ),
    ]

    for p in vm.pastas:
        pills_pastas.append(
            PastaFiltroPill(
                rotulo=p.nome,
                quantidade=vm.contar_anotacoes_na_pasta(p.id),
                selecionado=filtro_pasta == p.id,
                icone=shad.LucideIcons.FOLDER,
                cor_pill=resolver_cor_pasta(p.cor),
                pal=pal,
                on_click=lambda e, pid=p.id: app_state.definir_pasta_filtro(
                    pid
                ),
            )
        )

    pills_pastas.append(
        ft.Container(
            on_click=abrir_modal_criar_pasta,
            ink=True,
            bgcolor=pal.card_bg,
            border_radius=20,
            border=ft.Border.all(1.6, pal.border),
            padding=ft.Padding.symmetric(horizontal=12, vertical=7),
            content=ft.Row(
                tight=True,
                spacing=4,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        shad.LucideIcons.PLUS,
                        size=14,
                        color=pal.text_primary,
                    ),
                    ft.Text(
                        "Nova Pasta",
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=pal.text_primary,
                    ),
                ],
            ),
        )
    )

    notas_filtradas = vm.filtrar_anotacoes(
        filtro_pasta=filtro_pasta,
        filtro_tipo=filtro_tipo,
        busca=busca,
    )

    # Barra Segmentada conectada (Todos | Tarefas | Documentos) igual aos mockups
    def _segmento_tipo(idx: int, valor: str, rotulo: str, icone) -> ft.Control:
        ativo = filtro_tipo == valor
        cor_txt = "#FFFFFF" if ativo else pal.text_primary
        borda_esq = (
            ft.BorderSide(1.5, pal.border)
            if idx > 0
            else ft.BorderSide(0, pal.card_bg)
        )
        return ft.Container(
            expand=True,
            ink=True,
            on_click=lambda e: set_filtro_tipo(valor),
            bgcolor=pal.crimson if ativo else pal.card_bg,
            border=ft.Border.only(left=borda_esq),
            padding=ft.Padding.symmetric(horizontal=8, vertical=9),
            alignment=ft.Alignment.CENTER,
            content=ft.Row(
                tight=True,
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(icone, size=14, color=cor_txt),
                    ft.Text(
                        rotulo,
                        size=12,
                        weight=ft.FontWeight.W_800
                        if ativo
                        else ft.FontWeight.W_600,
                        color=cor_txt,
                    ),
                ],
            ),
        )

    barra_segmentada = ft.Container(
        border_radius=8,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        border=borda_brutal(pal, largura=1.8),
        shadow=sombra_brutal(pal, 2, 2),
        content=ft.Row(
            spacing=0,
            controls=[
                _segmento_tipo(
                    0, "todos", "Todos", shad.LucideIcons.LAYOUT_GRID
                ),
                _segmento_tipo(
                    1, "tarefa", "Tarefas", shad.LucideIcons.LIST_TODO
                ),
                _segmento_tipo(
                    2, "documento", "Documentos", shad.LucideIcons.FILE_TEXT
                ),
            ],
        ),
    )

    barra_pasta_selecionada: list[ft.Control] = []
    if pasta_ativa_obj is not None:
        barra_pasta_selecionada.append(
            ft.Container(
                bgcolor=pal.card_bg,
                border_radius=10,
                border=borda_brutal(pal, largura=1.6),
                shadow=sombra_brutal(pal, 2, 2),
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(
                                    shad.LucideIcons.FOLDER,
                                    color=resolver_cor_pasta(
                                        pasta_ativa_obj.cor
                                    ),
                                    size=17,
                                ),
                                ft.Text(
                                    f"Pasta: {pasta_ativa_obj.nome}",
                                    size=13,
                                    weight=ft.FontWeight.W_800,
                                    color=pal.text_primary,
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
                                    tooltip="Renomear ou mudar cor da pasta",
                                    tamanho=30,
                                    icon_size=14,
                                    on_click=abrir_modal_editar_pasta,
                                ),
                                botao_icone_quadrado(
                                    icone=shad.LucideIcons.TRASH_2,
                                    pal=pal,
                                    bgcolor=pal.crimson,
                                    icon_color="#FFFFFF",
                                    tooltip="Excluir pasta",
                                    tamanho=30,
                                    icon_size=14,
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
            pal=pal,
            on_abrir=abrir_nota,
            on_mover=abrir_modal_mover_nota,
            on_excluir=abrir_modal_excluir_nota,
        )
        for nota in notas_filtradas
    ]

    if not controles_lista:
        controles_lista.append(
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=2, vertical=18),
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        ft.Container(
                            width=56,
                            height=56,
                            border_radius=12,
                            bgcolor=pal.card_bg,
                            border=borda_brutal(pal, largura=1.8),
                            shadow=sombra_brutal(pal, 2, 2),
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.ASSIGNMENT_OUTLINED,
                                size=30,
                                color=pal.text_primary,
                            ),
                        ),
                        ft.Text(
                            "Nenhuma anotação encontrada aqui.",
                            size=14,
                            weight=ft.FontWeight.W_800,
                            color=pal.text_primary,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Column(
                            spacing=10,
                            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                            controls=[
                                BannerAcaoNota(
                                    titulo="Nova Lista de Tarefas",
                                    subtitulo="Checklist To-Do com confirmação de conclusão",
                                    icone=shad.LucideIcons.LIST_TODO,
                                    bgcolor=pal.crimson,
                                    pal=pal,
                                    on_click=lambda e: abrir_modal_nova_nota(
                                        "tarefa"
                                    ),
                                ),
                                BannerAcaoNota(
                                    titulo="Novo Documento",
                                    subtitulo="Editor de texto estilo Word com formatação",
                                    icone=shad.LucideIcons.FILE_TEXT,
                                    bgcolor=pal.plum
                                    if pal.is_dark
                                    else pal.green,
                                    pal=pal,
                                    on_click=lambda e: abrir_modal_nova_nota(
                                        "documento"
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            )
        )

    bg_busca = pal.card_bg if pal.is_dark else pal.slate
    corpo = ft.SafeArea(
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                barra_topo_brutal(
                    titulo="Anotações & Tarefas",
                    pal=pal,
                    on_leading=lambda e: ft.context.page.navigate("/hub"),
                    actions=[
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.FOLDER_PLUS,
                            pal=pal,
                            bgcolor=pal.crimson,
                            icon_color="#FFFFFF",
                            tooltip="Criar Nova Pasta",
                            on_click=abrir_modal_criar_pasta,
                        )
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
                                scroll=ft.ScrollMode.AUTO,
                                spacing=8,
                                controls=pills_pastas,
                            ),
                            *barra_pasta_selecionada,
                            # Barra de Busca escura Neo-Brutalist igual aos mockups
                            ft.Container(
                                bgcolor=bg_busca,
                                border_radius=10,
                                border=ft.Border.all(
                                    2,
                                    "#141414"
                                    if not pal.is_dark
                                    else pal.border_strong,
                                ),
                                shadow=sombra_brutal(pal, 2, 2),
                                padding=ft.Padding.symmetric(horizontal=6),
                                content=ft.TextField(
                                    hint_text="Buscar anotações ou tarefas...",
                                    hint_style=ft.TextStyle(
                                        color="#B8BDC8", size=13
                                    ),
                                    text_style=ft.TextStyle(
                                        color="#FFFFFF", size=13
                                    ),
                                    prefix_icon=shad.LucideIcons.SEARCH,
                                    value=busca,
                                    dense=True,
                                    border=ft.NoInputBorder(),
                                    on_change=lambda e: set_busca(
                                        e.control.value
                                    ),
                                    suffix=ft.IconButton(
                                        icon=ft.Icons.CLEAR,
                                        icon_size=16,
                                        icon_color="#FFFFFF",
                                        tooltip="Limpar busca",
                                        on_click=lambda e: set_busca(""),
                                    )
                                    if busca
                                    else None,
                                ),
                            ),
                            barra_segmentada,
                            ft.Column(
                                expand=True,
                                scroll=ft.ScrollMode.AUTO,
                                spacing=10,
                                controls=controles_lista,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.View(
        route="/notes",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        floating_action_button=fab_quadrado_brutal(
            icone=shad.LucideIcons.PLUS,
            bgcolor=pal.crimson,
            pal=pal,
            tooltip="Nova Anotação",
            on_click=lambda e: abrir_modal_nova_nota("tarefa"),
        ),
        controls=[envolver_shad_theme(pal, corpo)],
    )
