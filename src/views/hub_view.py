import flet as ft
import flet_shadcn_ui as shad
from state.app_state import AppState
from theme.design_system import (
    PaletaTema,
    badge_brutal,
    borda_brutal,
    botao_alternar_tema,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)
from viewmodels.agenda_viewmodel import AgendaViewModel
from viewmodels.home_viewmodel import HomeViewModel
from viewmodels.notas_viewmodel import NotasViewModel


@ft.component
def ModuloCard(
    titulo: str,
    descricao: str,
    icone,
    cor_card_light: str,
    cor_borda_dark: str,
    cor_box_icone: str,
    pal: PaletaTema,
    resumo_chips: list[ft.Control],
    on_click,
):
    # Versão White: card preenchido com a cor editorial (Vinho / Ameixa / Floresta)
    # Versão Dark: card charcoal escuro com borda colorida + boxes de ícone/seta coloridos
    bg_card = pal.card_bg if pal.is_dark else cor_card_light
    borda_card = cor_borda_dark if pal.is_dark else "#141414"

    return ft.Container(
        on_click=on_click,
        ink=True,
        bgcolor=bg_card,
        border_radius=12,
        padding=18,
        border=ft.Border.all(2, borda_card),
        shadow=sombra_brutal(pal, 3, 3),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=14,
            controls=[
                ft.Container(
                    width=52,
                    height=52,
                    border_radius=10,
                    bgcolor=cor_box_icone,
                    border=ft.Border.all(1.8, "#141414"),
                    shadow=sombra_brutal(pal, 2, 2),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(icone, color="#FFFFFF", size=25),
                ),
                ft.Column(
                    expand=True,
                    spacing=6,
                    controls=[
                        ft.Text(
                            titulo,
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                        ft.Text(
                            descricao,
                            size=12,
                            color="#DCD8D0" if pal.is_dark else "#EFEAE0",
                        ),
                        ft.Row(
                            wrap=True,
                            spacing=8,
                            run_spacing=6,
                            controls=resumo_chips,
                        ),
                    ],
                ),
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=8,
                    bgcolor=cor_box_icone,
                    border=ft.Border.all(1.8, "#141414"),
                    shadow=sombra_brutal(pal, 2, 2),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        shad.LucideIcons.ARROW_RIGHT,
                        color="#FFFFFF",
                        size=18,
                    ),
                ),
            ],
        ),
    )


@ft.component
def HubView():
    """
    Hub Principal do APEC (estilo Neo-Brutalist Shadcn nas versões White e Dark).
    """
    app_state = AppState()
    gastos_vm = HomeViewModel()
    notas_vm = NotasViewModel()
    agenda_vm = AgendaViewModel()

    _, set_atualizar = ft.use_state(False)

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()

    saldo = gastos_vm.saldo_total
    qtd_gastos = len(gastos_vm.gastos)
    bg_saldo = (
        (pal.green if saldo >= 0 else pal.crimson)
        if pal.is_dark
        else ("#1B1E23" if saldo >= 0 else pal.crimson_dark)
    )

    qtd_pastas = len(notas_vm.pastas)
    qtd_notas = len(notas_vm.anotacoes)
    qtd_pendentes = notas_vm.total_tarefas_pendentes

    qtd_lembretes_ativos = agenda_vm.total_ativos
    qtd_lembretes_hoje = agenda_vm.pendentes_hoje

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Container(
            padding=14,
            expand=True,
            content=ft.Container(
                expand=True,
                bgcolor=pal.bg_outer_frame,
                border_radius=14,
                border=borda_brutal(pal, largura=2),
                shadow=sombra_brutal(pal, 4, 4),
                padding=20,
                content=ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                    spacing=16,
                    controls=[
                        # Cabeçalho com a Logo Oficial APEC (transparente) + Botão de Tema (White / Dark)
                        ft.Stack(
                            controls=[
                                ft.Container(
                                    width=float("inf"),
                                    padding=ft.Padding.symmetric(
                                        horizontal=12,
                                        vertical=4,
                                    ),
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Image(
                                        src="logo_apec.png",
                                        height=142,
                                        fit=ft.BoxFit.CONTAIN,
                                    ),
                                ),
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.END,
                                    controls=[botao_alternar_tema(pal)],
                                ),
                            ],
                        ),
                        ft.Container(height=2),
                        ft.Row(
                            spacing=6,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(
                                    shad.LucideIcons.LAYOUT_GRID,
                                    size=15,
                                    color=pal.text_primary,
                                ),
                                ft.Text(
                                    "Escolha uma seção para acessar:",
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color=pal.text_primary,
                                ),
                            ],
                        ),
                        ModuloCard(
                            titulo="Controle de Gastos",
                            descricao="Acompanhe seu saldo, registre despesas por categoria e veja estatísticas do período.",
                            icone=shad.LucideIcons.WALLET,
                            cor_card_light=pal.crimson,
                            cor_borda_dark=pal.crimson_border,
                            cor_box_icone=pal.crimson
                            if pal.is_dark
                            else pal.crimson_dark,
                            pal=pal,
                            resumo_chips=[
                                badge_brutal(
                                    f"Saldo: R$ {saldo:.2f}".replace(".", ","),
                                    pal=pal,
                                    icone=shad.LucideIcons.PIGGY_BANK,
                                    bgcolor=bg_saldo,
                                ),
                                badge_brutal(
                                    f"{qtd_gastos} gasto(s)",
                                    pal=pal,
                                    icone=shad.LucideIcons.RECEIPT,
                                    bgcolor=pal.plum
                                    if pal.is_dark
                                    else "#9E3B3E",
                                ),
                            ],
                            on_click=lambda e: ft.context.page.navigate("/expenses"),
                        ),
                        ModuloCard(
                            titulo="Anotações & Tarefas",
                            descricao="Crie checklists com confirmação de conclusão, escreva documentos formatados e organize em pastas.",
                            icone=shad.LucideIcons.LIST_TODO,
                            cor_card_light=pal.plum,
                            cor_borda_dark=pal.plum_border,
                            cor_box_icone=pal.plum if pal.is_dark else pal.plum_dark,
                            pal=pal,
                            resumo_chips=[
                                badge_brutal(
                                    f"{qtd_pastas} pasta(s)",
                                    pal=pal,
                                    icone=shad.LucideIcons.FOLDER,
                                    bgcolor="#5E636E"
                                    if pal.is_dark
                                    else "#7A526D",
                                ),
                                badge_brutal(
                                    f"{qtd_notas} anotação(ões)",
                                    pal=pal,
                                    icone=shad.LucideIcons.FILE_TEXT,
                                    bgcolor=pal.plum
                                    if pal.is_dark
                                    else "#D5CFDC",
                                    text_color="#FFFFFF"
                                    if pal.is_dark
                                    else "#141414",
                                ),
                                badge_brutal(
                                    f"{qtd_pendentes} pendente(s)",
                                    pal=pal,
                                    icone=shad.LucideIcons.CHECK,
                                    bgcolor=pal.green
                                    if qtd_pendentes == 0
                                    else pal.crimson,
                                ),
                            ],
                            on_click=lambda e: ft.context.page.navigate("/notes"),
                        ),
                        ModuloCard(
                            titulo="Agenda & Lembretes",
                            descricao="Visualize o calendário completo, toque em uma data e agende lembretes com notificações.",
                            icone=shad.LucideIcons.CALENDAR,
                            cor_card_light=pal.green,
                            cor_borda_dark=pal.green_border,
                            cor_box_icone=pal.green
                            if pal.is_dark
                            else pal.green_dark,
                            pal=pal,
                            resumo_chips=[
                                badge_brutal(
                                    f"{qtd_lembretes_ativos} agendado(s)",
                                    pal=pal,
                                    icone=shad.LucideIcons.CALENDAR,
                                    bgcolor="#5E636E"
                                    if pal.is_dark
                                    else "#4B6E55",
                                ),
                                badge_brutal(
                                    f"{qtd_lembretes_hoje} para hoje",
                                    pal=pal,
                                    icone=shad.LucideIcons.BELL,
                                    bgcolor=pal.crimson
                                    if pal.is_dark
                                    else "#5C6066",
                                ),
                            ],
                            on_click=lambda e: ft.context.page.navigate("/agenda"),
                        ),
                    ],
                ),
            ),
        ),
    )

    return ft.View(
        route=ft.use_view_path() or "/",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
