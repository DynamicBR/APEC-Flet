import flet as ft

from router import AppRouter
from services.notification_service import ReminderNotificationService
from state.app_state import AppState


def main(page: ft.Page):
    app_state = AppState()
    app_state.fetch_dados()

    eh_dark = app_state.is_dark

    # 1. Configurações da Janela e Tema Inicial (White / Dark)
    page.title = "APEC - Planejamento, Execução e Controle"
    page.theme_mode = ft.ThemeMode.DARK if eh_dark else ft.ThemeMode.LIGHT

    page.theme = ft.Theme(
        page_transitions=ft.PageTransitionsTheme(
            android=ft.PageTransitionTheme.NONE,
            ios=ft.PageTransitionTheme.NONE,
            windows=ft.PageTransitionTheme.NONE,
            macos=ft.PageTransitionTheme.NONE,
        )
    )

    page.window.width = 430
    page.window.height = 820

    # 2. Inicializa o serviço de notificações da Agenda em segundo plano
    servico_notificacoes = ReminderNotificationService(page)
    servico_notificacoes.iniciar()
    page.on_close = lambda e: servico_notificacoes.parar()

    # 3. Renderiza toda a aplicação passando a bola para o AppRouter
    page.render_views(AppRouter)


if __name__ == "__main__":
    ft.run(main)
