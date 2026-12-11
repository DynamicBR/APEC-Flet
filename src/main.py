import flet as ft

from router import AppRouter
from state.app_state import AppState

def main(page: ft.Page):
    # 1. Configurações da Janela
    page.title = "APEC - Planejamento, Execução e Controle"
    page.theme_mode = ft.ThemeMode.DARK

    page.theme = ft.Theme(page_transitions=ft.PageTransitionsTheme(
        android=ft.PageTransitionTheme.NONE,
        ios=ft.PageTransitionTheme.NONE,
        windows=ft.PageTransitionTheme.NONE,
        macos=ft.PageTransitionTheme.NONE,
    ))

    page.window.width = 400
    page.window.height = 800

    app_state = AppState()

    app_state.fetch_dados()

    #Renderiza toda a aplicação passando a bola para o novo AppRouter!
    page.render_views(AppRouter)

if __name__ == '__main__':
    ft.run(main)
