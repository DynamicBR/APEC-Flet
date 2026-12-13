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
    Árvore hierárquica de rotas com `manage_views=True`.

    Como cada submódulo é declarado dentro de `children` do Hub Principal (`/`),
    o Flet monta uma pilha real de `ft.View` no `Navigator` do Flutter/Android:
    - `/` -> [HubView] (raiz: botão Voltar do Android fecha o app normalmente)
    - `/expenses` -> [HubView, HomeView] (Voltar retorna ao Hub)
    - `/expenses/add`, `/expenses/stats`, `/expenses/settings` -> [HubView, HomeView, SubView]
      (Voltar retorna a Gastos e depois ao Hub)
    - `/notes` -> [HubView, NotesView] (Voltar retorna ao Hub)
    - `/notes/task/:note_id`, `/notes/doc/:note_id` -> [HubView, NotesView, EditorView]
      (Voltar retorna à lista de Anotações e depois ao Hub)
    - `/agenda` -> [HubView, AgendaView] (Voltar retorna ao Hub)
    """
    rota_inicial = ft.context.page.route or "/"
    exibir_splash, set_exibir_splash = ft.use_state(rota_inicial in ("", "/"))

    if exibir_splash and (ft.context.page.route in (None, "", "/")):
        return [SplashView(on_finish=lambda: set_exibir_splash(False))]

    return ft.Router(
        routes=[
            ft.Route(path="splash", component=SplashView),
            ft.Route(path="welcome", component=WelcomeView),
            # Raiz principal da aplicação (Hub) com rotas filhas empilhadas no Navigator
            ft.Route(
                component=HubView,
                children=[
                    ft.Route(path="hub", component=HubView),
                    ft.Route(path="home", component=HubView),
                    # Módulo de Controle de Gastos
                    ft.Route(
                        path="expenses",
                        component=HomeView,
                        children=[
                            ft.Route(path="add", component=AddExpenseView),
                            ft.Route(path="stats", component=StatsView),
                            ft.Route(path="settings", component=SettingsView),
                        ],
                    ),
                    # Aliases diretos de compatibilidade (também empilhados sobre o Hub)
                    ft.Route(path="add_expense", component=AddExpenseView),
                    ft.Route(path="stats", component=StatsView),
                    ft.Route(path="settings", component=SettingsView),
                    # Módulo de Anotações & Tarefas
                    ft.Route(
                        path="notes",
                        component=NotesView,
                        children=[
                            ft.Route(
                                path="task/:note_id", component=TaskNoteView
                            ),
                            ft.Route(
                                path="doc/:note_id", component=DocumentNoteView
                            ),
                        ],
                    ),
                    # Módulo de Agenda & Lembretes
                    ft.Route(path="agenda", component=AgendaView),
                ],
            ),
        ],
        manage_views=True,
    )
