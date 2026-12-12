import flet as ft
import flet_shadcn_ui as shad
from state.app_state import AppState
from theme.design_system import (
    borda_brutal,
    botao_alternar_tema,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)


@ft.component
def WelcomeView():
    """
    Tela de boas-vindas padronizada no estilo Neo-Brutalist Shadcn (White e Dark).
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

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Container(
            padding=18,
            expand=True,
            content=ft.Container(
                expand=True,
                bgcolor=pal.bg_outer_frame,
                border_radius=14,
                border=borda_brutal(pal, largura=2),
                shadow=sombra_brutal(pal, 4, 4),
                padding=24,
                content=ft.Column(
                    expand=True,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.END,
                            controls=[botao_alternar_tema(pal)],
                        ),
                        ft.Container(
                            expand=True,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Column(
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=16,
                                controls=[
                                    ft.Image(
                                        src="logo_apec.png",
                                        height=190,
                                        fit=ft.BoxFit.CONTAIN,
                                    ),
                                    ft.Text(
                                        value="Bem-vindo ao APEC",
                                        size=30,
                                        weight=ft.FontWeight.W_900,
                                        color=pal.text_primary,
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                    ft.Text(
                                        value="Aplicativo de Planejamento, Execução e Controle",
                                        size=15,
                                        color=pal.text_secondary,
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                    ft.Container(height=12),
                                    ft.Container(
                                        ink=True,
                                        on_click=lambda e: ft.context.page.navigate(
                                            "/hub"
                                        ),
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
                                            horizontal=28, vertical=13
                                        ),
                                        content=ft.Row(
                                            tight=True,
                                            spacing=10,
                                            controls=[
                                                ft.Text(
                                                    "Começar",
                                                    size=15,
                                                    weight=ft.FontWeight.W_800,
                                                    color="#FFFFFF",
                                                ),
                                                ft.Icon(
                                                    shad.LucideIcons.ARROW_RIGHT,
                                                    size=18,
                                                    color="#FFFFFF",
                                                ),
                                            ],
                                        ),
                                    ),
                                ],
                            ),
                        ),
                    ],
                ),
            ),
        ),
    )

    return ft.View(
        route="/welcome",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
