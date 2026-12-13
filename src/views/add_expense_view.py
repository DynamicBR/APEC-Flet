import flet as ft
import flet_shadcn_ui as shad
from models.gasto import Gasto
from state.app_state import AppState
from theme.design_system import (
    barra_topo_brutal,
    borda_brutal,
    envolver_shad_theme,
    obter_paleta,
    sombra_brutal,
)


@ft.component
def AddExpenseView():
    """
    Formulário para adicionar um novo gasto em estilo Neo-Brutalist Shadcn.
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
    descricao_ref = ft.Ref[ft.TextField]()
    valor_ref = ft.Ref[ft.TextField]()
    categoria_ref = ft.Ref[ft.Dropdown]()

    def salvar_gasto(e):
        descricao = descricao_ref.current.value
        valor_str = valor_ref.current.value
        categoria = categoria_ref.current.value

        if not descricao or not valor_str or not categoria:
            ft.context.page.overlay.append(
                ft.SnackBar(
                    ft.Text("Por favor, preencha todos os campos!"),
                    open=True,
                    bgcolor=pal.crimson,
                )
            )
            ft.context.page.update()
            return

        try:
            valor = float(valor_str.replace(",", "."))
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

        novo_gasto = Gasto(descricao=descricao, categoria=categoria, valor=valor)
        app_state.adicionar_gasto(novo_gasto)

        ft.context.page.overlay.append(
            ft.SnackBar(
                ft.Text("Gasto salvo com sucesso!"),
                open=True,
                bgcolor=pal.green,
            )
        )
        ft.context.page.update()
        ft.context.page.navigate("/expenses")

    def cancelar(e):
        ft.context.page.navigate("/expenses")

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                barra_topo_brutal(
                    titulo="Adicionar Gasto",
                    pal=pal,
                    leading_icon=ft.Icons.ARROW_BACK_ROUNDED,
                    leading_tooltip="Voltar para Gastos",
                    on_leading=cancelar,
                ),
                ft.Container(
                    padding=18,
                    expand=True,
                    content=ft.Column(
                        spacing=16,
                        controls=[
                            ft.Container(
                                bgcolor=pal.card_bg,
                                border_radius=12,
                                border=borda_brutal(pal, largura=2),
                                shadow=sombra_brutal(pal, 3, 3),
                                padding=18,
                                content=ft.Column(
                                    spacing=14,
                                    controls=[
                                        ft.TextField(
                                            ref=descricao_ref,
                                            label="Descrição",
                                            hint_text="Ex: Pizza com amigos",
                                            autofocus=True,
                                            bgcolor=pal.input_bg,
                                            border=ft.OutlineInputBorder(
                                                border_radius=8,
                                                side=ft.BorderSide(
                                                    1.8, pal.border
                                                ),
                                            ),
                                            text_style=ft.TextStyle(
                                                color=pal.text_primary
                                            ),
                                        ),
                                        ft.TextField(
                                            ref=valor_ref,
                                            label="Valor (R$)",
                                            hint_text="0.00",
                                            keyboard_type=ft.KeyboardType.NUMBER,
                                            bgcolor=pal.input_bg,
                                            border=ft.OutlineInputBorder(
                                                border_radius=8,
                                                side=ft.BorderSide(
                                                    1.8, pal.border
                                                ),
                                            ),
                                            text_style=ft.TextStyle(
                                                color=pal.text_primary
                                            ),
                                        ),
                                        ft.Dropdown(
                                            ref=categoria_ref,
                                            label="Categoria",
                                            filled=True,
                                            fill_color=pal.input_bg,
                                            border=ft.OutlineInputBorder(
                                                border_radius=8,
                                                side=ft.BorderSide(
                                                    1.8, pal.border
                                                ),
                                            ),
                                            text_style=ft.TextStyle(
                                                color=pal.text_primary
                                            ),
                                            options=[
                                                ft.dropdown.Option("Alimentação"),
                                                ft.dropdown.Option("Transporte"),
                                                ft.dropdown.Option("Contas"),
                                                ft.dropdown.Option("Lazer"),
                                                ft.dropdown.Option("Saúde"),
                                                ft.dropdown.Option("Educação"),
                                                ft.dropdown.Option("Outros"),
                                            ],
                                        ),
                                    ],
                                ),
                            ),
                            ft.Row(
                                spacing=12,
                                controls=[
                                    ft.Container(
                                        expand=1,
                                        ink=True,
                                        on_click=cancelar,
                                        bgcolor=pal.card_bg,
                                        border_radius=10,
                                        border=borda_brutal(pal, largura=2),
                                        shadow=sombra_brutal(pal, 2, 2),
                                        padding=ft.Padding.symmetric(vertical=13),
                                        alignment=ft.Alignment.CENTER,
                                        content=ft.Text(
                                            "Cancelar",
                                            weight=ft.FontWeight.BOLD,
                                            color=pal.text_primary,
                                        ),
                                    ),
                                    ft.Container(
                                        expand=1,
                                        ink=True,
                                        on_click=salvar_gasto,
                                        bgcolor=pal.green,
                                        border_radius=10,
                                        border=ft.Border.all(
                                            2,
                                            "#141414"
                                            if not pal.is_dark
                                            else pal.border_strong,
                                        ),
                                        shadow=sombra_brutal(pal, 3, 3),
                                        padding=ft.Padding.symmetric(vertical=13),
                                        alignment=ft.Alignment.CENTER,
                                        content=ft.Row(
                                            tight=True,
                                            spacing=6,
                                            controls=[
                                                ft.Icon(
                                                    shad.LucideIcons.SAVE,
                                                    size=16,
                                                    color="#FFFFFF",
                                                ),
                                                ft.Text(
                                                    "Salvar",
                                                    weight=ft.FontWeight.W_800,
                                                    color="#FFFFFF",
                                                ),
                                            ],
                                        ),
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.View(
        route=ft.use_view_path() or "/expenses/add",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
