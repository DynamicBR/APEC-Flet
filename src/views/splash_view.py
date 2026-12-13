import asyncio
import flet as ft
from theme.design_system import envolver_shad_theme, obter_paleta, sombra_brutal


@ft.component
def SplashView(on_finish=None):
    """
    Tela Splash exibida ao iniciar o aplicativo com a logo oficial do APEC.
    """
    pal = obter_paleta()
    page = ft.context.page
    cancelado_ref = ft.use_ref(False)

    def concluir_splash(e=None):
        if not cancelado_ref.current:
            cancelado_ref.current = True
            if on_finish is not None:
                on_finish()
            else:
                page.navigate("/")

    def iniciar_timer():
        cancelado_ref.current = False

        async def _aguardar():
            try:
                await asyncio.sleep(1.8)
                if not cancelado_ref.current:
                    cancelado_ref.current = True
                    if on_finish is not None:
                        on_finish()
                    elif page.route in (None, "", "/", "/splash"):
                        page.navigate("/")
            except asyncio.CancelledError:
                pass
            except Exception:
                pass

        tarefa = page.run_task(_aguardar)

        def _limpar():
            cancelado_ref.current = True
            if tarefa and not tarefa.done():
                tarefa.cancel()

        return _limpar

    ft.use_effect(iniciar_timer, [])

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Container(
            expand=True,
            ink=True,
            on_click=concluir_splash,
            bgcolor=pal.bg,
            padding=24,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=24,
                controls=[
                    ft.Image(
                        src="logo_apec.png",
                        width=250,
                        height=315,
                        fit=ft.BoxFit.CONTAIN,
                    ),
                    ft.Container(
                        width=190,
                        padding=3,
                        bgcolor=pal.card_bg,
                        border_radius=8,
                        border=ft.Border.all(2, pal.border_strong),
                        shadow=sombra_brutal(pal, 2, 2),
                        content=ft.ProgressBar(
                            color=pal.crimson,
                            bgcolor=pal.card_alt_bg,
                            bar_height=7,
                            border_radius=4,
                        ),
                    ),
                ],
            ),
        ),
    )

    return ft.View(
        route="/splash",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        controls=[envolver_shad_theme(pal, corpo)],
    )
