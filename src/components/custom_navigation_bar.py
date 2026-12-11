import flet as ft


@ft.component
def CustomNavigationBar():
    """
    Componente do rodapé reutilizável da seção de Gastos.
    """
    selected_index = 0
    if ft.is_route_active("/stats"):
        selected_index = 1
    elif ft.is_route_active("/settings"):
        selected_index = 2

    def handle_nav_change(e):
        """Muda a rota quando o usuário clica em um botão do rodapé"""
        index = e.control.selected_index

        if index == 0:
            ft.context.page.navigate("/expenses")
        elif index == 1:
            ft.context.page.navigate("/stats")
        elif index == 2:
            ft.context.page.navigate("/settings")

    return ft.NavigationBar(
        selected_index=selected_index,
        on_change=handle_nav_change,
        destinations=[
            ft.NavigationBarDestination(
                icon=ft.Icons.HOME_OUTLINED,
                selected_icon=ft.Icons.HOME,
                label="Gastos",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.PIE_CHART_OUTLINE,
                selected_icon=ft.Icons.PIE_CHART,
                label="Estatísticas",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.SETTINGS_OUTLINED,
                selected_icon=ft.Icons.SETTINGS,
                label="Ajustes",
            ),
        ],
    )
