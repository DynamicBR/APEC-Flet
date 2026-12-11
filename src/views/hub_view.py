import flet as ft
from state.app_state import AppState
from viewmodels.agenda_viewmodel import AgendaViewModel
from viewmodels.home_viewmodel import HomeViewModel
from viewmodels.notas_viewmodel import NotasViewModel


@ft.component
def ModuloCard(
    titulo: str,
    descricao: str,
    icone,
    cor_destaque,
    cor_fundo_icone,
    resumo_chips: list[ft.Control],
    on_click,
):
    return ft.Container(
        on_click=on_click,
        ink=True,
        bgcolor=ft.Colors.BLUE_GREY_900,
        border_radius=16,
        padding=20,
        border=ft.Border.all(1, ft.Colors.WHITE_12),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=14,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Container(
                                    width=52,
                                    height=52,
                                    border_radius=14,
                                    bgcolor=cor_fundo_icone,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(icone, color=cor_destaque, size=28),
                                ),
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text(
                                            titulo,
                                            size=19,
                                            weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.WHITE,
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.Icon(
                            ft.Icons.CHEVRON_RIGHT_ROUNDED,
                            color=ft.Colors.WHITE_54,
                            size=26,
                        ),
                    ],
                ),
                ft.Text(descricao, size=13, color=ft.Colors.WHITE_70),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    controls=resumo_chips,
                ),
            ],
        ),
    )


def _badge_resumo(texto: str, cor_texto=ft.Colors.WHITE_70, icone=None) -> ft.Control:
    itens = []
    if icone is not None:
        itens.append(ft.Icon(icone, size=14, color=cor_texto))
    itens.append(ft.Text(texto, size=12, color=cor_texto, weight=ft.FontWeight.W_500))
    return ft.Container(
        bgcolor=ft.Colors.BLACK_26,
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
        content=ft.Row(tight=True, spacing=5, controls=itens),
    )


@ft.component
def HubView():
    """
    Hub Principal do APEC: permite escolher entre a seção de Gastos e a seção de Anotações & Tarefas.
    """
    app_state = AppState()
    gastos_vm = HomeViewModel()
    notas_vm = NotasViewModel()
    agenda_vm = AgendaViewModel()

    _, set_atualizar = ft.use_state(False)

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    saldo = gastos_vm.saldo_total
    qtd_gastos = len(gastos_vm.gastos)
    cor_saldo = ft.Colors.GREEN_400 if saldo >= 0 else ft.Colors.RED_400

    qtd_pastas = len(notas_vm.pastas)
    qtd_notas = len(notas_vm.anotacoes)
    qtd_pendentes = notas_vm.total_tarefas_pendentes

    qtd_lembretes_ativos = agenda_vm.total_ativos
    qtd_lembretes_hoje = agenda_vm.pendentes_hoje

    return ft.View(
        route="/",
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Container(
                    padding=22,
                    expand=True,
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                        spacing=18,
                        controls=[
                            ft.Container(height=6),
                            ft.Row(
                                spacing=12,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Container(
                                        width=48,
                                        height=48,
                                        border_radius=14,
                                        bgcolor=ft.Colors.BLUE_900,
                                        alignment=ft.Alignment.CENTER,
                                        content=ft.Icon(
                                            ft.Icons.ACCOUNT_BALANCE_ROUNDED,
                                            color=ft.Colors.BLUE_300,
                                            size=26,
                                        ),
                                    ),
                                    ft.Column(
                                        spacing=2,
                                        controls=[
                                            ft.Text(
                                                "APEC",
                                                size=26,
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            ft.Text(
                                                "Planejamento, Execução e Controle",
                                                size=13,
                                                color=ft.Colors.WHITE_70,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Container(height=4),
                            ft.Text(
                                "Escolha uma seção para acessar:",
                                size=15,
                                color=ft.Colors.WHITE_70,
                                weight=ft.FontWeight.W_500,
                            ),
                            ModuloCard(
                                titulo="Controle de Gastos",
                                descricao="Acompanhe seu saldo, registre despesas por categoria e veja estatísticas do período.",
                                icone=ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
                                cor_destaque=ft.Colors.BLUE_300,
                                cor_fundo_icone=ft.Colors.BLUE_900,
                                resumo_chips=[
                                    _badge_resumo(
                                        f"Saldo: R$ {saldo:.2f}",
                                        cor_texto=cor_saldo,
                                        icone=ft.Icons.SAVINGS_OUTLINED,
                                    ),
                                    _badge_resumo(
                                        f"{qtd_gastos} gasto(s)",
                                        icone=ft.Icons.RECEIPT_LONG_OUTLINED,
                                    ),
                                ],
                                on_click=lambda e: ft.context.page.navigate("/expenses"),
                            ),
                            ModuloCard(
                                titulo="Anotações & Tarefas",
                                descricao="Crie checklists com confirmação de conclusão, escreva documentos formatados e organize em pastas.",
                                icone=ft.Icons.EDIT_NOTE_ROUNDED,
                                cor_destaque=ft.Colors.AMBER_300,
                                cor_fundo_icone=ft.Colors.BROWN_900,
                                resumo_chips=[
                                    _badge_resumo(
                                        f"{qtd_pastas} pasta(s)",
                                        icone=ft.Icons.FOLDER_OUTLINED,
                                    ),
                                    _badge_resumo(
                                        f"{qtd_notas} anotação(ões)",
                                        icone=ft.Icons.DESCRIPTION_OUTLINED,
                                    ),
                                    _badge_resumo(
                                        f"{qtd_pendentes} pendente(s)",
                                        cor_texto=ft.Colors.AMBER_300
                                        if qtd_pendentes > 0
                                        else ft.Colors.GREEN_400,
                                        icone=ft.Icons.CHECK_CIRCLE_OUTLINE,
                                    ),
                                ],
                                on_click=lambda e: ft.context.page.navigate("/notes"),
                            ),
                            ModuloCard(
                                titulo="Agenda & Lembretes",
                                descricao="Visualize o calendário completo, toque em uma data e agende lembretes com notificações.",
                                icone=ft.Icons.CALENDAR_MONTH_ROUNDED,
                                cor_destaque=ft.Colors.TEAL_200,
                                cor_fundo_icone=ft.Colors.TEAL_900,
                                resumo_chips=[
                                    _badge_resumo(
                                        f"{qtd_lembretes_ativos} agendado(s)",
                                        icone=ft.Icons.EVENT_AVAILABLE_OUTLINED,
                                    ),
                                    _badge_resumo(
                                        f"{qtd_lembretes_hoje} para hoje",
                                        cor_texto=ft.Colors.AMBER_300
                                        if qtd_lembretes_hoje > 0
                                        else ft.Colors.TEAL_200,
                                        icone=ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED,
                                    ),
                                ],
                                on_click=lambda e: ft.context.page.navigate("/agenda"),
                            ),
                        ],
                    ),
                ),
            )
        ],
    )
