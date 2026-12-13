import flet as ft
import flet_shadcn_ui as shad
from components.custom_navigation_bar import CustomNavigationBar
from models.gasto import Gasto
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
from viewmodels.home_viewmodel import HomeViewModel


@ft.component
def GastoItem(gasto: Gasto, pal: PaletaTema, on_delete):
    return ft.Container(
        bgcolor=pal.card_bg,
        border_radius=10,
        border=borda_brutal(pal),
        shadow=sombra_brutal(pal, 2, 2),
        padding=ft.Padding.symmetric(horizontal=14, vertical=10),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=12,
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            width=38,
                            height=38,
                            border_radius=8,
                            bgcolor=pal.crimson,
                            border=ft.Border.all(1.5, "#141414"),
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                shad.LucideIcons.RECEIPT,
                                color="#FFFFFF",
                                size=18,
                            ),
                        ),
                        ft.Column(
                            spacing=2,
                            expand=True,
                            controls=[
                                ft.Text(
                                    gasto.descricao,
                                    size=15,
                                    weight=ft.FontWeight.BOLD,
                                    color=pal.text_primary,
                                ),
                                ft.Text(
                                    f"{gasto.categoria} • {gasto.data.strftime('%d/%m/%Y')}",
                                    size=12,
                                    color=pal.text_muted,
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    tight=True,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            f"R$ {gasto.valor:.2f}",
                            size=15,
                            weight=ft.FontWeight.W_800,
                            color=pal.crimson_text_accent,
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.TRASH_2,
                            pal=pal,
                            tooltip="Excluir gasto",
                            bgcolor=pal.crimson_dark,
                            icon_color="#FFFFFF",
                            tamanho=32,
                            icon_size=15,
                            on_click=lambda e: on_delete(gasto),
                        ),
                    ],
                ),
            ],
        ),
    )


@ft.component
def HomeView():
    """
    Tela principal do Controle de Gastos (/expenses) em estilo Neo-Brutalist Shadcn.
    """
    app_state = AppState()
    vm = HomeViewModel()

    _, set_atualizar = ft.use_state(False)

    def ao_mudar_estado_global():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado_global)
        return lambda: app_state.remove_listener(ao_mudar_estado_global)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    saldo = vm.saldo_total
    gastos_lista = vm.gastos

    def handle_delete(gasto: Gasto):
        vm.handle_excluir(gasto.id)
        ft.context.page.overlay.append(
            ft.SnackBar(
                ft.Text(f"'{gasto.descricao}' excluído!"),
                open=True,
                bgcolor=pal.green,
            )
        )
        ft.context.page.update()

    if gastos_lista:
        conteudo_recentes: ft.Control = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[
                *[
                    GastoItem(gasto=g, pal=pal, on_delete=handle_delete)
                    for g in gastos_lista
                ],
                ft.Container(height=72),
            ],
        )
    else:
        conteudo_recentes = ft.Container(
            width=float("inf"),
            bgcolor=pal.card_alt_bg if not pal.is_dark else pal.card_bg,
            border_radius=12,
            border=borda_brutal(pal, largura=1.8),
            shadow=sombra_brutal(pal, 3, 3),
            padding=ft.Padding.symmetric(horizontal=18, vertical=24),
            alignment=ft.Alignment.CENTER,
            content=ft.Container(
                bgcolor=pal.plum if not pal.is_dark else pal.card_alt_bg,
                border_radius=8,
                border=ft.Border.all(
                    1.5, "#141414" if not pal.is_dark else pal.plum_border
                ),
                shadow=sombra_brutal(pal, 2, 2),
                padding=ft.Padding.symmetric(horizontal=16, vertical=10),
                content=ft.Row(
                    tight=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            shad.LucideIcons.RECEIPT,
                            size=15,
                            color="#FFFFFF",
                        ),
                        ft.Text(
                            "Nenhum gasto registrado ainda.",
                            size=13,
                            italic=True,
                            weight=ft.FontWeight.W_600,
                            color="#FFFFFF",
                        ),
                    ],
                ),
            ),
        )

    corpo = ft.GestureDetector(
        on_horizontal_drag_end=lambda e: (
            ft.context.page.navigate("/expenses/stats")
            if e.primary_velocity and e.primary_velocity < -300
            else None
        ),
        expand=True,
        content=ft.SafeArea(
            expand=True,
            content=ft.Column(
                expand=True,
                spacing=0,
                controls=[
                    barra_topo_brutal(
                        titulo="Controle de Gastos",
                        pal=pal,
                        on_leading=lambda e: ft.context.page.navigate("/"),
                    ),
                    ft.Stack(
                        expand=True,
                        controls=[
                            ft.Container(
                                padding=18,
                                expand=True,
                                content=ft.Column(
                                    expand=True,
                                    spacing=16,
                                    controls=[
                                        # Hero Card MEU SALDO
                                        ft.Container(
                                            width=float("inf"),
                                            bgcolor=pal.crimson,
                                            border_radius=12,
                                            border=ft.Border.all(
                                                2,
                                                "#141414"
                                                if not pal.is_dark
                                                else pal.border_strong,
                                            ),
                                            shadow=sombra_brutal(pal, 4, 4),
                                            padding=ft.Padding.symmetric(
                                                horizontal=22, vertical=20
                                            ),
                                            content=ft.Column(
                                                spacing=4,
                                                controls=[
                                                    ft.Text(
                                                        "MEU SALDO",
                                                        size=12,
                                                        weight=ft.FontWeight.W_800,
                                                        color="#E8E3D8",
                                                    ),
                                                    ft.Text(
                                                        f"R$ {saldo:.2f}",
                                                        size=42,
                                                        weight=ft.FontWeight.W_900,
                                                        color="#F4EFE6",
                                                    ),
                                                ],
                                            ),
                                        ),
                                        # Título Gastos Recentes com sublinhado de destaque
                                        ft.Column(
                                            spacing=3,
                                            controls=[
                                                ft.Text(
                                                    "Gastos Recentes",
                                                    size=19,
                                                    weight=ft.FontWeight.W_800,
                                                    color=pal.text_primary,
                                                ),
                                                ft.Container(
                                                    width=58,
                                                    height=3,
                                                    border_radius=2,
                                                    bgcolor=pal.crimson,
                                                ),
                                            ],
                                        ),
                                        conteudo_recentes,
                                    ],
                                ),
                            ),
                            # Botão verde "+" posicionado acima da barra inferior (sem cobrir Ajustes)
                            ft.Container(
                                right=16,
                                bottom=16,
                                width=54,
                                height=54,
                                ink=True,
                                tooltip="Adicionar Gasto",
                                bgcolor=pal.green,
                                border_radius=12,
                                border=ft.Border.all(
                                    2,
                                    "#141414"
                                    if not pal.is_dark
                                    else pal.border_strong,
                                ),
                                shadow=sombra_brutal(pal, 3, 3),
                                alignment=ft.Alignment.CENTER,
                                on_click=lambda e: ft.context.page.navigate(
                                    "/expenses/add"
                                ),
                                content=ft.Icon(
                                    shad.LucideIcons.PLUS,
                                    size=24,
                                    color="#FFFFFF",
                                ),
                            ),
                        ],
                    ),
                    CustomNavigationBar(),
                ],
            ),
        ),
    )

    return ft.View(
        route="/expenses",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
