import flet as ft
import flet_shadcn_ui as shad
from components.custom_navigation_bar import CustomNavigationBar
from state.app_state import AppState
from theme.design_system import (
    barra_topo_brutal,
    borda_brutal,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)
from viewmodels.estatisticas_viewmodel import EstatisticasViewModel


@ft.component
def StatsView():
    """
    Tela de Estatísticas de Gastos (/stats) em estilo Neo-Brutalist Shadcn.
    """
    app_state = AppState()
    vm = EstatisticasViewModel()
    filtro, set_filtro = ft.use_state("Todos")

    _, set_atualizar = ft.use_state(False)

    def ao_mudar():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar)
        return lambda: app_state.remove_listener(ao_mudar)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    vm.carregar_dados(filtro_strategy=filtro)

    categorias_dict = vm.categorias
    top5_gastos = vm.maiores_gastos
    total_gasto = vm.total

    cores_barras = [
        pal.crimson,
        pal.green,
        pal.plum,
        "#B86B1E",
        "#2563EB",
        "#0D9488",
    ]

    if total_gasto > 0:
        itens_cat: list[ft.Control] = []
        for i, (categoria, valor) in enumerate(categorias_dict.items()):
            porcentagem = valor / total_gasto
            cor_barra = cores_barras[i % len(cores_barras)]
            itens_cat.append(
                ft.Column(
                    spacing=6,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(
                                    categoria,
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF" if not pal.is_dark else pal.text_primary,
                                ),
                                ft.Text(
                                    f"R$ {valor:.2f} ({porcentagem * 100:.0f}%)",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color="#EAE5D7" if not pal.is_dark else pal.text_secondary,
                                ),
                            ],
                        ),
                        ft.ProgressBar(
                            value=porcentagem,
                            color=cor_barra if pal.is_dark else "#F4EFE6",
                            bgcolor="#2A2E38" if pal.is_dark else pal.green_dark,
                            bar_height=8,
                            border_radius=4,
                        ),
                    ],
                )
            )
        card_categorias = ft.Container(
            width=float("inf"),
            bgcolor=pal.card_bg if pal.is_dark else pal.green,
            border_radius=12,
            border=borda_brutal(pal, largura=2),
            shadow=sombra_brutal(pal, 3, 3),
            padding=16,
            content=ft.Column(spacing=12, controls=itens_cat),
        )
    else:
        card_categorias = ft.Container(
            width=float("inf"),
            bgcolor=pal.card_bg if pal.is_dark else pal.green,
            border_radius=12,
            border=borda_brutal(pal, largura=2),
            shadow=sombra_brutal(pal, 3, 3),
            padding=14,
            content=ft.Container(
                width=float("inf"),
                bgcolor="#241723" if pal.is_dark else pal.green_dark,
                border_radius=8,
                border=ft.Border.all(
                    1, "#5A3A52" if pal.is_dark else "#8EA895"
                ),
                padding=ft.Padding.symmetric(horizontal=14, vertical=16),
                alignment=ft.Alignment.CENTER,
                content=ft.Text(
                    "Nenhum gasto neste período.",
                    size=13,
                    color="#E2DCE8" if pal.is_dark else "#F4EFE6",
                ),
            ),
        )

    if top5_gastos:
        linhas_top5: list[ft.Control] = [
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=10, vertical=8),
                border_radius=8,
                bgcolor=pal.card_alt_bg if pal.is_dark else "#1E2025",
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=10,
                            expand=True,
                            controls=[
                                ft.Icon(
                                    shad.LucideIcons.RECEIPT,
                                    size=16,
                                    color="#F5C542",
                                ),
                                ft.Column(
                                    spacing=1,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            g.descricao,
                                            size=14,
                                            weight=ft.FontWeight.BOLD,
                                            color="#FFFFFF",
                                        ),
                                        ft.Text(
                                            g.categoria,
                                            size=11,
                                            color="#B8BDC8",
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.Text(
                            f"R$ {g.valor:.2f}",
                            size=14,
                            weight=ft.FontWeight.W_800,
                            color="#E04F54",
                        ),
                    ],
                ),
            )
            for g in top5_gastos
        ]
        card_top5 = ft.Container(
            width=float("inf"),
            bgcolor=pal.card_bg if pal.is_dark else pal.slate,
            border_radius=12,
            border=borda_brutal(pal, largura=2),
            shadow=sombra_brutal(pal, 3, 3),
            padding=14,
            content=ft.Column(spacing=8, controls=linhas_top5),
        )
    else:
        card_top5 = ft.Container(
            width=float("inf"),
            bgcolor=pal.card_bg if pal.is_dark else pal.slate,
            border_radius=12,
            border=borda_brutal(pal, largura=2),
            shadow=sombra_brutal(pal, 3, 3),
            padding=ft.Padding.symmetric(horizontal=16, vertical=16),
            content=ft.Text(
                "Nenhum gasto registrado.",
                size=13,
                color="#B8BDC8" if pal.is_dark else "#EAE5D7",
            ),
        )

    def handle_swipe(e):
        if e.primary_velocity and e.primary_velocity > 300:
            ft.context.page.navigate("/expenses")
        elif e.primary_velocity and e.primary_velocity < -300:
            ft.context.page.navigate("/expenses/settings")

    corpo = ft.GestureDetector(
        on_horizontal_drag_end=handle_swipe,
        expand=True,
        content=ft.SafeArea(
            expand=True,
            content=ft.Column(
                expand=True,
                spacing=0,
                controls=[
                    barra_topo_brutal(
                        titulo="Estatísticas",
                        pal=pal,
                        on_leading=lambda e: ft.context.page.navigate("/"),
                    ),
                    ft.Container(
                        padding=18,
                        expand=True,
                        content=ft.Column(
                            scroll=ft.ScrollMode.AUTO,
                            expand=True,
                            spacing=14,
                            controls=[
                                ft.Text(
                                    "Estatísticas",
                                    size=26,
                                    weight=ft.FontWeight.W_900,
                                    color=pal.text_primary,
                                ),
                                # Seletor Filtrar Período em caixa Crimson Neo-Brutalist
                                ft.Container(
                                    width=170,
                                    bgcolor=pal.crimson,
                                    border_radius=10,
                                    border=ft.Border.all(
                                        2,
                                        "#141414"
                                        if not pal.is_dark
                                        else pal.border_strong,
                                    ),
                                    shadow=sombra_brutal(pal, 3, 3),
                                    padding=ft.Padding.symmetric(
                                        horizontal=8, vertical=2
                                    ),
                                    content=ft.Dropdown(
                                        label="Filtrar Período",
                                        value=filtro,
                                        dense=True,
                                        border=ft.NoInputBorder(),
                                        text_style=ft.TextStyle(
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                            color="#FFFFFF",
                                        ),
                                        label_style=ft.TextStyle(
                                            size=11,
                                            color="#F4EFE6",
                                        ),
                                        options=[
                                            ft.dropdown.Option("Todos"),
                                            ft.dropdown.Option("Este Mês"),
                                            ft.dropdown.Option("Esta Semana"),
                                        ],
                                        on_select=lambda e: set_filtro(
                                            e.control.value
                                        ),
                                    ),
                                ),
                                # Card Total Gasto no Período
                                ft.Container(
                                    width=float("inf"),
                                    bgcolor=pal.card_bg if pal.is_dark else pal.plum_dark,
                                    border_radius=12,
                                    border=borda_brutal(pal, largura=2),
                                    shadow=sombra_brutal(pal, 3, 3),
                                    padding=20,
                                    content=ft.Column(
                                        spacing=6,
                                        controls=[
                                            ft.Text(
                                                "Total Gasto no Período",
                                                size=13,
                                                weight=ft.FontWeight.W_600,
                                                color="#D2D6DF"
                                                if pal.is_dark
                                                else "#EFECE1",
                                            ),
                                            ft.Row(
                                                spacing=10,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Text(
                                                        f"R$ {total_gasto:.2f}",
                                                        size=34,
                                                        weight=ft.FontWeight.W_900,
                                                        color="#C93338",
                                                    ),
                                                    ft.Icon(
                                                        shad.LucideIcons.WALLET,
                                                        size=20,
                                                        color="#C93338",
                                                    ),
                                                ],
                                            ),
                                        ],
                                    ),
                                ),
                                # Gastos por Categoria
                                ft.Row(
                                    spacing=8,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[
                                        ft.Icon(
                                            shad.LucideIcons.PIE_CHART,
                                            size=17,
                                            color=pal.plum
                                            if pal.is_dark
                                            else pal.text_primary,
                                        ),
                                        ft.Text(
                                            "Gastos por Categoria",
                                            size=16,
                                            weight=ft.FontWeight.W_800,
                                            color=pal.text_primary,
                                        ),
                                    ],
                                ),
                                card_categorias,
                                # Maiores Gastos
                                ft.Row(
                                    spacing=8,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[
                                        ft.Icon(
                                            shad.LucideIcons.RECEIPT,
                                            size=17,
                                            color=pal.crimson
                                            if pal.is_dark
                                            else pal.text_primary,
                                        ),
                                        ft.Text(
                                            "Maiores Gastos",
                                            size=16,
                                            weight=ft.FontWeight.W_800,
                                            color=pal.text_primary,
                                        ),
                                    ],
                                ),
                                card_top5,
                            ],
                        ),
                    ),
                    CustomNavigationBar(),
                ],
            ),
        ),
    )

    return ft.View(
        route=ft.use_view_path() or "/expenses/stats",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
