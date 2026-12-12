import flet as ft
from views.splash_view import SplashView
from views.hub_view import HubView
from views.welcome_view import WelcomeView
from views.home_view import HomeView
from views.add_expense_view import AddExpenseView
from views.stats_view import StatsView
from views.settings_view import SettingsView
from views.notes_view import NotesView
from views.task_note_view import TaskNoteView
from views.document_note_view import DocumentNoteView
from views.agenda_view import AgendaView


@ft.component
def AppRouter():
    """
    Mapeia automaticamente os componentes para as URLs do APEC:
    - Tela Splash inicial (/, /splash) -> redireciona para o Hub Principal (/hub)
    - Hub Principal (/hub, /home)
    - Seção de Gastos (/expenses, /add_expense, /stats, /settings)
    - Seção de Anotações & Tarefas (/notes, /notes/task/:note_id, /notes/doc/:note_id)
    - Seção de Agenda & Lembretes (/agenda)
    """
    return ft.Router(
        routes=[
            ft.Route(index=True, component=SplashView),
            ft.Route(path="splash", component=SplashView),
            ft.Route(path="hub", component=HubView),
            ft.Route(path="home", component=HubView),
            ft.Route(path="welcome", component=WelcomeView),
            # Módulo de Controle de Gastos
            ft.Route(path="expenses", component=HomeView),
            ft.Route(path="add_expense", component=AddExpenseView),
            ft.Route(path="stats", component=StatsView),
            ft.Route(path="settings", component=SettingsView),
            # Módulo de Anotações & Tarefas
            ft.Route(path="notes", component=NotesView),
            ft.Route(path="notes/task/:note_id", component=TaskNoteView),
            ft.Route(path="notes/doc/:note_id", component=DocumentNoteView),
            # Módulo de Agenda & Lembretes
            ft.Route(path="agenda", component=AgendaView),
        ],
        manage_views=True,
    )
