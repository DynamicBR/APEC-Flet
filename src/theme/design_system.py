from dataclasses import dataclass
import flet as ft
import flet_shadcn_ui as shad
from state.app_state import AppState


@dataclass(frozen=True)
class PaletaTema:
    is_dark: bool
    bg: str
    bg_outer_frame: str
    card_bg: str
    card_alt_bg: str
    input_bg: str
    topbar_bg: str
    nav_bg: str
    border: str
    border_strong: str
    shadow_color: str
    text_primary: str
    text_secondary: str
    text_muted: str
    # Acentos editoriais das telas (Vinho/Crimson, Ameixa/Plum, Floresta/Green, Ardósia/Slate)
    crimson: str
    crimson_dark: str
    crimson_border: str
    crimson_text_accent: str
    plum: str
    plum_dark: str
    plum_border: str
    green: str
    green_dark: str
    green_border: str
    slate: str
    empty_cell_bg: str


PALETA_DARK = PaletaTema(
    is_dark=True,
    bg="#121317",
    bg_outer_frame="#181A1F",
    card_bg="#1B1D23",
    card_alt_bg="#21242C",
    input_bg="#181A20",
    topbar_bg="#1D1F25",
    nav_bg="#191B20",
    border="#727782",
    border_strong="#8C919E",
    shadow_color="#3E424B",
    text_primary="#F4F1EA",
    text_secondary="#C2C6D0",
    text_muted="#8A8F9C",
    crimson="#7A181B",
    crimson_dark="#5A1113",
    crimson_border="#9E262A",
    crimson_text_accent="#C93338",
    plum="#4B2040",
    plum_dark="#36152E",
    plum_border="#703360",
    green="#1F4F2D",
    green_dark="#15371F",
    green_border="#307544",
    slate="#272A32",
    empty_cell_bg="#17191E",
)

PALETA_LIGHT = PaletaTema(
    is_dark=False,
    bg="#EAE5D7",
    bg_outer_frame="#EFECE1",
    card_bg="#E6E1D3",
    card_alt_bg="#DDD7C7",
    input_bg="#ECE7DA",
    topbar_bg="#E4DFD1",
    nav_bg="#E2DDD0",
    border="#161616",
    border_strong="#111111",
    shadow_color="#141414",
    text_primary="#141414",
    text_secondary="#3A3730",
    text_muted="#666156",
    crimson="#7A181B",
    crimson_dark="#561012",
    crimson_border="#141414",
    crimson_text_accent="#B8252A",
    plum="#4A1F3D",
    plum_dark="#34142B",
    plum_border="#141414",
    green="#1D4729",
    green_dark="#13311C",
    green_border="#141414",
    slate="#282B30",
    empty_cell_bg="#DAD4C5",
)


def obter_paleta() -> PaletaTema:
    return PALETA_DARK if AppState().is_dark else PALETA_LIGHT


def sombra_brutal(pal: PaletaTema, dx: float = 3, dy: float = 3) -> ft.BoxShadow:
    return ft.BoxShadow(
        spread_radius=0,
        blur_radius=0,
        color=pal.shadow_color,
        offset=ft.Offset(dx, dy),
    )


def borda_brutal(pal: PaletaTema, cor: str | None = None, largura: float = 1.8) -> ft.Border:
    return ft.Border.all(largura, cor or pal.border)


def envolver_shad_theme(pal: PaletaTema, content: ft.Control) -> shad.Theme:
    """Envolve a tela no provedor oficial shad.Theme sincronizado com White/Dark."""
    return shad.Theme(
        color_scheme=shad.ColorScheme.ROSE,
        brightness=ft.Brightness.DARK if pal.is_dark else ft.Brightness.LIGHT,
        radius=10,
        expand=True,
        content=content,
    )


def botao_icone_quadrado(
    icone,
    pal: PaletaTema,
    on_click=None,
    tooltip: str = "",
    bgcolor: str | None = None,
    icon_color: str | None = None,
    tamanho: int = 36,
    icon_size: int = 18,
) -> ft.Control:
    cor_fundo = bgcolor or (pal.card_alt_bg if pal.is_dark else pal.card_bg)
    cor_icone = icon_color or (
        "#FFFFFF" if bgcolor else pal.text_primary
    )
    return ft.Container(
        width=tamanho,
        height=tamanho,
        ink=True,
        on_click=on_click,
        tooltip=tooltip,
        bgcolor=cor_fundo,
        border_radius=8,
        border=borda_brutal(pal, largura=1.6),
        shadow=sombra_brutal(pal, 2, 2),
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(icone, size=icon_size, color=cor_icone),
    )


def botao_alternar_tema(pal: PaletaTema) -> ft.Control:
    """Botão rápido Sol/Lua para alternar entre versão White e Dark."""
    icone = shad.LucideIcons.SUN if pal.is_dark else shad.LucideIcons.MOON
    rotulo = (
        "Mudar para tema White (Claro)"
        if pal.is_dark
        else "Mudar para tema Dark (Escuro)"
    )
    return botao_icone_quadrado(
        icone=icone,
        pal=pal,
        tooltip=rotulo,
        bgcolor=pal.plum if not pal.is_dark else pal.card_alt_bg,
        icon_color="#FFFFFF" if not pal.is_dark else "#F5C542",
        on_click=lambda e: AppState().alternar_tema(page=ft.context.page),
    )


def barra_topo_brutal(
    titulo: str,
    pal: PaletaTema,
    on_leading=None,
    leading_icon=None,
    leading_tooltip: str = "Voltar ao Hub Principal",
    leading_bgcolor: str | None = None,
    actions: list[ft.Control] | None = None,
    fundo_crimson: bool = False,
) -> ft.Control:
    bg_barra = pal.crimson_dark if fundo_crimson else pal.topbar_bg
    cor_titulo = "#FFFFFF" if fundo_crimson else pal.text_primary

    controles_esq: list[ft.Control] = []
    if on_leading is not None:
        controles_esq.append(
            botao_icone_quadrado(
                icone=leading_icon or shad.LucideIcons.LAYOUT_GRID,
                pal=pal,
                tooltip=leading_tooltip,
                bgcolor=leading_bgcolor or pal.crimson,
                icon_color="#FFFFFF",
                on_click=on_leading,
            )
        )
    controles_esq.append(
        ft.Text(
            titulo,
            size=18,
            weight=ft.FontWeight.BOLD,
            color=cor_titulo,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
    )

    controles_dir: list[ft.Control] = [botao_alternar_tema(pal)]
    if actions:
        controles_dir.extend(actions)

    return ft.Container(
        bgcolor=bg_barra,
        padding=ft.Padding.symmetric(horizontal=14, vertical=10),
        border=ft.Border.only(
            bottom=ft.BorderSide(2, pal.border_strong if not pal.is_dark else pal.border)
        ),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=controles_esq,
                ),
                ft.Row(
                    tight=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=controles_dir,
                ),
            ],
        ),
    )


def badge_brutal(
    texto: str,
    pal: PaletaTema,
    icone=None,
    bgcolor: str | None = None,
    text_color: str = "#FFFFFF",
) -> ft.Control:
    cor_bg = bgcolor or pal.slate
    itens: list[ft.Control] = []
    if icone is not None:
        itens.append(ft.Icon(icone, size=13, color=text_color))
    itens.append(
        ft.Text(texto, size=11, weight=ft.FontWeight.W_600, color=text_color)
    )
    return ft.Container(
        bgcolor=cor_bg,
        border_radius=8,
        border=ft.Border.all(1.5, "#141414" if not pal.is_dark else pal.border),
        shadow=sombra_brutal(pal, 2, 2),
        padding=ft.Padding.symmetric(horizontal=9, vertical=4),
        content=ft.Row(tight=True, spacing=5, controls=itens),
    )


def fab_quadrado_brutal(
    icone,
    bgcolor: str,
    pal: PaletaTema,
    tooltip: str,
    on_click,
) -> ft.FloatingActionButton:
    return ft.FloatingActionButton(
        icon=icone,
        bgcolor=bgcolor,
        foreground_color="#FFFFFF",
        tooltip=tooltip,
        elevation=4,
        shape=ft.RoundedRectangleBorder(
            radius=12,
            side=ft.BorderSide(2, "#141414" if not pal.is_dark else pal.border_strong),
        ),
        on_click=on_click,
    )
