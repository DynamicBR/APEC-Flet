import flet as ft
import flet_shadcn_ui as shad
from theme.design_system import obter_paleta


@ft.component
def CustomNavigationBar():
    """
    Barra inferior Neo-Brutalist de 3 colunas da seção de Gastos (White / Dark).
    """
    pal = obter_paleta()

    selected_index = 0
    if ft.is_route_active("/expenses/stats") or ft.is_route_active("/stats"):
        selected_index = 1
    elif ft.is_route_active("/expenses/settings") or ft.is_route_active(
        "/settings"
    ):
        selected_index = 2

    itens = [
        (0, "Gastos", shad.LucideIcons.WALLET, "/expenses", pal.crimson),
        (
            1,
            "Estatísticas",
            shad.LucideIcons.PIE_CHART,
            "/expenses/stats",
            pal.crimson,
        ),
        (
            2,
            "Ajustes",
            shad.LucideIcons.SETTINGS,
            "/expenses/settings",
            pal.plum,
        ),
    ]

    colunas: list[ft.Control] = []
    for idx, rotulo, icone, rota, cor_ativa in itens:
        ativo = selected_index == idx
        cor_texto = "#FFFFFF" if ativo else pal.text_primary
        borda_esq = (
            ft.BorderSide(1.5, pal.border)
            if idx > 0
            else ft.BorderSide(0, pal.nav_bg)
        )

        colunas.append(
            ft.Container(
                expand=True,
                height=58,
                ink=True,
                bgcolor=cor_ativa if ativo else pal.nav_bg,
                border=ft.Border.only(left=borda_esq),
                alignment=ft.Alignment.CENTER,
                on_click=lambda e, r=rota: ft.context.page.navigate(r),
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=3,
                    controls=[
                        ft.Icon(icone, size=18, color=cor_texto),
                        ft.Text(
                            rotulo,
                            size=11,
                            weight=ft.FontWeight.BOLD
                            if ativo
                            else ft.FontWeight.W_500,
                            color=cor_texto,
                        ),
                    ],
                ),
            )
        )

    return ft.Container(
        bgcolor=pal.nav_bg,
        border=ft.Border.only(top=ft.BorderSide(2, pal.border_strong)),
        content=ft.Row(spacing=0, controls=colunas),
    )
