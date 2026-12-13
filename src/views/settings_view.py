import flet as ft
import flet_shadcn_ui as shad
from components.custom_navigation_bar import CustomNavigationBar
from models.configuracao import Configuracao
from state.app_state import AppState
from theme.design_system import (
    barra_topo_brutal,
    borda_brutal,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)


@ft.component
def SettingsView():
    """
    Tela de Configurações (/settings) em estilo Neo-Brutalist Shadcn,
    incluindo seletor explícito entre tema White (Claro) e Dark (Escuro).
    """
    app_state = AppState()
    _, set_atualizar = ft.use_state(False)

    def ao_mudar():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar)
        return lambda: app_state.remove_listener(ao_mudar)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    config_atual = app_state.config

    salario_ref = ft.Ref[ft.TextField]()
    periodo_ref = ft.Ref[ft.Dropdown]()

    def salvar_configuracoes(e):
        try:
            novo_salario = float(
                (salario_ref.current.value or "0").replace(",", ".")
            )
        except ValueError:
            ft.context.page.overlay.append(
                ft.SnackBar(
                    ft.Text("Valor inválido! Digite apenas números."),
                    open=True,
                    bgcolor=pal.crimson,
                )
            )
            ft.context.page.update()
            return

        tema_atual = "dark" if app_state.is_dark else "light"
        if config_atual is None:
            nova_config = Configuracao(
                id=1,
                salario=novo_salario,
                periodo=periodo_ref.current.value,
                tema=tema_atual,
            )
            app_state.salvar_configuracao(nova_config)
        else:
            config_atual.salario = novo_salario
            config_atual.periodo = periodo_ref.current.value
            app_state.salvar_configuracao(config_atual)

        ft.context.page.overlay.append(
            ft.SnackBar(
                ft.Text("Configurações atualizadas com sucesso!"),
                open=True,
                bgcolor=pal.green,
            )
        )
        ft.context.page.update()
        ft.context.page.navigate("/expenses")

    corpo = ft.GestureDetector(
        on_horizontal_drag_end=lambda e: (
            ft.context.page.navigate("/expenses/stats")
            if e.primary_velocity and e.primary_velocity > 300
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
                        titulo="Configurações",
                        pal=pal,
                        on_leading=lambda e: ft.context.page.navigate("/"),
                    ),
                    ft.Container(
                        padding=18,
                        expand=True,
                        content=ft.Column(
                            scroll=ft.ScrollMode.AUTO,
                            expand=True,
                            spacing=16,
                            controls=[
                                ft.Text(
                                    "Configurações",
                                    size=28,
                                    weight=ft.FontWeight.W_900,
                                    color=pal.text_primary,
                                ),
                                # Card Minhas Finanças
                                ft.Container(
                                    width=float("inf"),
                                    bgcolor=pal.card_bg,
                                    border_radius=12,
                                    border=borda_brutal(pal, largura=2),
                                    shadow=sombra_brutal(pal, 3, 3),
                                    padding=18,
                                    content=ft.Column(
                                        spacing=14,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Text(
                                                        "Minhas Finanças",
                                                        size=17,
                                                        weight=ft.FontWeight.W_800,
                                                        color=pal.text_primary,
                                                    ),
                                                    ft.Icon(
                                                        shad.LucideIcons.PIGGY_BANK,
                                                        size=17,
                                                        color=pal.green
                                                        if not pal.is_dark
                                                        else "#4ADE80",
                                                    ),
                                                ],
                                            ),
                                            ft.TextField(
                                                ref=salario_ref,
                                                label="Meu Salário / Orçamento (R$)",
                                                value=f"{config_atual.salario:.2f}"
                                                if config_atual
                                                else "0.00",
                                                keyboard_type=ft.KeyboardType.NUMBER,
                                                bgcolor=pal.input_bg,
                                                border=ft.OutlineInputBorder(
                                                    border_radius=8,
                                                    side=ft.BorderSide(
                                                        1.8, pal.border
                                                    ),
                                                ),
                                                text_style=ft.TextStyle(
                                                    weight=ft.FontWeight.BOLD,
                                                    color=pal.text_primary,
                                                ),
                                            ),
                                            ft.Dropdown(
                                                ref=periodo_ref,
                                                label="Período do Orçamento",
                                                value=config_atual.periodo
                                                if config_atual
                                                else "Mensal",
                                                filled=True,
                                                fill_color=pal.input_bg,
                                                border=ft.OutlineInputBorder(
                                                    border_radius=8,
                                                    side=ft.BorderSide(
                                                        1.8, pal.border
                                                    ),
                                                ),
                                                text_style=ft.TextStyle(
                                                    weight=ft.FontWeight.BOLD,
                                                    color=pal.text_primary,
                                                ),
                                                options=[
                                                    ft.dropdown.Option("Mensal"),
                                                    ft.dropdown.Option("Quinzenal"),
                                                    ft.dropdown.Option("Semanal"),
                                                ],
                                            ),
                                        ],
                                    ),
                                ),
                                # Card Aparência (Tema White / Dark com shad.Switch)
                                ft.Container(
                                    width=float("inf"),
                                    bgcolor=pal.card_bg,
                                    border_radius=12,
                                    border=borda_brutal(pal, largura=2),
                                    shadow=sombra_brutal(pal, 3, 3),
                                    padding=16,
                                    content=ft.Row(
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Row(
                                                spacing=10,
                                                expand=True,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Icon(
                                                        shad.LucideIcons.MOON
                                                        if pal.is_dark
                                                        else shad.LucideIcons.SUN,
                                                        size=20,
                                                        color="#F5C542"
                                                        if pal.is_dark
                                                        else pal.crimson,
                                                    ),
                                                    ft.Column(
                                                        spacing=2,
                                                        expand=True,
                                                        controls=[
                                                            ft.Text(
                                                                "Tema da Aplicação",
                                                                size=15,
                                                                weight=ft.FontWeight.W_800,
                                                                color=pal.text_primary,
                                                            ),
                                                            ft.Text(
                                                                "Modo Dark (Escuro) ativo"
                                                                if pal.is_dark
                                                                else "Modo White (Paper Claro) ativo",
                                                                size=12,
                                                                color=pal.text_muted,
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            ),
                                            shad.Switch(
                                                value=pal.is_dark,
                                                on_change=lambda e: app_state.definir_tema(
                                                    "dark"
                                                    if (
                                                        e.data
                                                        if isinstance(
                                                            e.data, bool
                                                        )
                                                        else (not pal.is_dark)
                                                    )
                                                    else "light",
                                                    page=ft.context.page,
                                                ),
                                            ),
                                        ],
                                    ),
                                ),
                                # Botão Salvar Configurações Crimson Neo-Brutalist
                                ft.Container(
                                    width=float("inf"),
                                    ink=True,
                                    on_click=salvar_configuracoes,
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
                                        horizontal=18, vertical=14
                                    ),
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Row(
                                        tight=True,
                                        spacing=10,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Icon(
                                                shad.LucideIcons.SAVE,
                                                color="#FFFFFF",
                                                size=18,
                                            ),
                                            ft.Text(
                                                "Salvar Configurações",
                                                size=15,
                                                weight=ft.FontWeight.W_800,
                                                color="#FFFFFF",
                                            ),
                                        ],
                                    ),
                                ),
                            ],
                        ),
                    ),
                    CustomNavigationBar(),
                ],
            ),
        ),
    )

    return ft.View(
        route=ft.use_view_path() or "/expenses/settings",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
