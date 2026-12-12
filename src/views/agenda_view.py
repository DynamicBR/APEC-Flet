import datetime
import re
import flet as ft
import flet_shadcn_ui as shad
from models.lembrete import OPCOES_ANTECEDENCIA, Lembrete
from services.notification_service import ReminderNotificationService
from state.app_state import AppState
from theme.design_system import (
    PaletaTema,
    barra_topo_brutal,
    borda_brutal,
    botao_icone_quadrado,
    envolver_shad_theme,
    fab_quadrado_brutal,
    obter_paleta,
    sombra_brutal,
)
from viewmodels.agenda_viewmodel import (
    NOMES_DIAS_SEMANA_CURTOS,
    NOMES_MESES,
    AgendaViewModel,
    formatar_data_extenso,
)


_RE_HORA = re.compile(r"^(\d{1,2}):(\d{2})$")


def _notificar(texto: str, cor="#1E4F2D"):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto, color="#FFFFFF"), open=True, bgcolor=cor)
    )
    ft.context.page.update()


def validar_e_normalizar_hora(valor: str) -> str | None:
    """Valida string 'H:MM' ou 'HH:MM' e retorna 'HH:MM' ou None se inválida."""
    limpo = (valor or "").strip()
    m = _RE_HORA.match(limpo)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return None
    return f"{h:02d}:{mi:02d}"


def _hora_padrao_sugerida() -> str:
    agora = datetime.datetime.now() + datetime.timedelta(hours=1)
    minuto = 0 if agora.minute < 30 else 30
    return f"{agora.hour:02d}:{minuto:02d}"


def descrever_avisos_programados(
    data_ev: datetime.date, hora_str: str, antecedencia_min: int
) -> str:
    hora_norm = validar_e_normalizar_hora(hora_str)
    if not hora_norm:
        return "Informe um horário válido no formato HH:MM (ex: 14:30)."

    h, mi = (int(x) for x in hora_norm.split(":"))
    dt_ev = datetime.datetime.combine(data_ev, datetime.time(hour=h, minute=mi))
    ev_fmt = f"{dt_ev.strftime('%d/%m')} às {dt_ev.strftime('%H:%M')}"

    if antecedencia_min <= 0:
        return f"Notificação programada: {ev_fmt} (na hora exata)."

    dt_av = dt_ev - datetime.timedelta(minutes=antecedencia_min)
    av_fmt = f"{dt_av.strftime('%d/%m')} às {dt_av.strftime('%H:%M')}"
    return f"Notificações: {av_fmt} (aviso antecipado) e {ev_fmt} (na hora)."


@ft.component
def LembreteCard(
    lembrete: Lembrete,
    pal: PaletaTema,
    on_alternar_concluido,
    on_editar,
    on_excluir,
    mostrar_data: bool = False,
):
    concluido = bool(lembrete.concluido)
    dt_av = lembrete.datetime_aviso_antecipado

    if lembrete.antecedencia_minutos > 0 and dt_av is not None:
        av_hora = (
            dt_av.strftime("%d/%m %H:%M")
            if dt_av.date() != lembrete.data_pura
            else dt_av.strftime("%H:%M")
        )
        texto_alarme = f"{lembrete.rotulo_antecedencia} ({av_hora}) + na hora"
    else:
        texto_alarme = "Apenas na hora exata"

    prefixo_data = (
        f"{lembrete.data_pura.strftime('%d/%m')} • " if mostrar_data else ""
    )

    return ft.Container(
        bgcolor=pal.card_alt_bg if concluido else pal.card_bg,
        border=ft.Border.all(
            1.8,
            pal.green if concluido else pal.border,
        ),
        shadow=sombra_brutal(pal, 2, 2),
        border_radius=10,
        padding=12,
        content=ft.Column(
            spacing=6,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=8,
                            expand=True,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Checkbox(
                                    value=concluido,
                                    active_color=pal.green,
                                    check_color="#FFFFFF",
                                    tooltip="Marcar lembrete como concluído",
                                    on_change=lambda e: on_alternar_concluido(
                                        lembrete, e.control.value
                                    ),
                                ),
                                ft.Container(
                                    bgcolor=pal.green
                                    if not concluido
                                    else pal.slate,
                                    border=ft.Border.all(1.4, "#141414"),
                                    border_radius=7,
                                    padding=ft.Padding.symmetric(
                                        horizontal=8, vertical=3
                                    ),
                                    content=ft.Text(
                                        f"{prefixo_data}{lembrete.hora_evento}",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                ),
                                ft.Text(
                                    lembrete.titulo,
                                    size=15,
                                    weight=ft.FontWeight.W_800,
                                    expand=True,
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    style=ft.TextStyle(
                                        decoration=ft.TextDecoration.LINE_THROUGH
                                        if concluido
                                        else ft.TextDecoration.NONE,
                                        color=pal.text_muted
                                        if concluido
                                        else pal.text_primary,
                                    ),
                                ),
                            ],
                        ),
                        ft.Row(
                            tight=True,
                            spacing=6,
                            controls=[
                                botao_icone_quadrado(
                                    icone=shad.LucideIcons.PENCIL,
                                    pal=pal,
                                    tooltip="Editar lembrete",
                                    tamanho=30,
                                    icon_size=14,
                                    on_click=lambda e: on_editar(lembrete),
                                ),
                                botao_icone_quadrado(
                                    icone=shad.LucideIcons.TRASH_2,
                                    pal=pal,
                                    bgcolor=pal.crimson,
                                    icon_color="#FFFFFF",
                                    tooltip="Excluir lembrete",
                                    tamanho=30,
                                    icon_size=14,
                                    on_click=lambda e: on_excluir(lembrete),
                                ),
                            ],
                        ),
                    ],
                ),
                *(
                    [
                        ft.Container(
                            padding=ft.Padding.only(left=40),
                            content=ft.Text(
                                lembrete.descricao,
                                size=12,
                                color=pal.text_secondary,
                            ),
                        )
                    ]
                    if lembrete.descricao
                    else []
                ),
                ft.Container(
                    padding=ft.Padding.only(left=40),
                    content=ft.Row(
                        spacing=5,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(
                                shad.LucideIcons.BELL
                                if not concluido
                                else shad.LucideIcons.CHECK,
                                size=13,
                                color=pal.crimson_text_accent
                                if not concluido
                                else (
                                    pal.green if not pal.is_dark else "#4ADE80"
                                ),
                            ),
                            ft.Text(
                                "Concluído" if concluido else texto_alarme,
                                size=11,
                                weight=ft.FontWeight.W_600,
                                color=(
                                    pal.green if not pal.is_dark else "#4ADE80"
                                )
                                if concluido
                                else pal.text_secondary,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


@ft.component
def AgendaView():
    """
    Tela de Agenda & Lembretes (/agenda) em estilo Neo-Brutalist Shadcn (White e Dark).
    """
    app_state = AppState()
    vm = AgendaViewModel()

    _, set_atualizar = ft.use_state(False)

    def ao_mudar_estado():
        set_atualizar(lambda x: not x)

    def gerenciar_inscricao():
        app_state.add_listener(ao_mudar_estado)
        return lambda: app_state.remove_listener(ao_mudar_estado)

    ft.use_effect(gerenciar_inscricao, [])

    pal = obter_paleta()
    hoje = datetime.date.today()
    ano_visivel, set_ano_visivel = ft.use_state(hoje.year)
    mes_visivel, set_mes_visivel = ft.use_state(hoje.month)
    data_selecionada, set_data_selecionada = ft.use_state(hoje)

    modal, set_modal = ft.use_state(None)
    campo_titulo, set_campo_titulo = ft.use_state("")
    campo_hora, set_campo_hora = ft.use_state(_hora_padrao_sugerida())
    campo_antecedencia, set_campo_antecedencia = ft.use_state("15")
    campo_descricao, set_campo_descricao = ft.use_state("")
    mostrar_relogio, set_mostrar_relogio = ft.use_state(False)

    def mudar_mes(delta: int):
        novo_mes = mes_visivel + delta
        novo_ano = ano_visivel
        if novo_mes < 1:
            novo_mes = 12
            novo_ano -= 1
        elif novo_mes > 12:
            novo_mes = 1
            novo_ano += 1
        set_mes_visivel(novo_mes)
        set_ano_visivel(novo_ano)

    def ir_para_hoje(e=None):
        atual_hoje = datetime.date.today()
        set_ano_visivel(atual_hoje.year)
        set_mes_visivel(atual_hoje.month)
        set_data_selecionada(atual_hoje)

    def selecionar_dia(d: datetime.date):
        set_data_selecionada(d)
        if d.year != ano_visivel or d.month != mes_visivel:
            set_ano_visivel(d.year)
            set_mes_visivel(d.month)

    async def testar_notificacao(e=None):
        servico = ReminderNotificationService.obter_para_pagina(ft.context.page)
        if servico is not None:
            await servico.enviar_notificacao_teste()
        else:
            _notificar("Serviço de notificações ativo!", pal.green)

    def abrir_modal_novo(e=None):
        set_campo_titulo("")
        set_campo_hora(_hora_padrao_sugerida())
        set_campo_antecedencia("15")
        set_campo_descricao("")
        set_modal({"tipo": "criar"})

    def abrir_modal_editar(lembrete: Lembrete):
        selecionar_dia(lembrete.data_pura)
        set_campo_titulo(lembrete.titulo)
        set_campo_hora(lembrete.hora_evento)
        set_campo_antecedencia(str(lembrete.antecedencia_minutos))
        set_campo_descricao(lembrete.descricao or "")
        set_modal({"tipo": "editar", "id": lembrete.id})

    def abrir_modal_excluir(lembrete: Lembrete):
        set_modal(
            {"tipo": "excluir", "id": lembrete.id, "titulo": lembrete.titulo}
        )

    def ao_escolher_no_relogio(e):
        val = e.control.value
        if isinstance(val, datetime.time):
            set_campo_hora(f"{val.hour:02d}:{val.minute:02d}")
        set_mostrar_relogio(False)

    def confirmar_salvar_lembrete(e=None):
        titulo_limpo = campo_titulo.strip()
        if not titulo_limpo:
            _notificar("Digite um título para o lembrete!", pal.crimson)
            return

        hora_norm = validar_e_normalizar_hora(campo_hora)
        if not hora_norm:
            _notificar(
                "Horário inválido! Use o formato HH:MM (ex: 09:00 ou 14:30).",
                pal.crimson,
            )
            return

        antec = int(campo_antecedencia)
        agora = datetime.datetime.now()

        if modal and modal["tipo"] == "criar":
            novo = app_state.criar_lembrete(
                titulo=titulo_limpo,
                data_evento=data_selecionada,
                hora_evento=hora_norm,
                antecedencia_minutos=antec,
                descricao=campo_descricao.strip(),
            )
            set_modal(None)
            dt_av = novo.datetime_aviso_antecipado
            if dt_av is not None and dt_av <= agora < novo.datetime_evento:
                _notificar(
                    f"Lembrete salvo! (O horário de {novo.rotulo_antecedencia} já passou; você será avisado às {hora_norm})",
                    pal.green,
                )
            else:
                _notificar(
                    f"Lembrete agendado para {data_selecionada.strftime('%d/%m/%Y')} às {hora_norm}!",
                    pal.green,
                )

        elif modal and modal["tipo"] == "editar":
            existente = app_state.db_manager.obter_lembrete(modal["id"])
            if existente is not None:
                existente.titulo = titulo_limpo
                existente.data_evento = data_selecionada
                existente.hora_evento = hora_norm
                existente.antecedencia_minutos = antec
                existente.descricao = campo_descricao.strip()
                app_state.salvar_lembrete(
                    existente, recalcular_notificacoes=True
                )
            set_modal(None)
            _notificar("Lembrete atualizado!", pal.green)

    def confirmar_excluir_lembrete(e=None):
        if modal and modal["tipo"] == "excluir":
            nome = modal["titulo"]
            app_state.remover_lembrete(modal["id"])
            set_modal(None)
            _notificar(f"Lembrete '{nome}' excluído!", pal.green)

    # ---- TimePicker Dialog ----
    hora_inicial_picker = datetime.time(9, 0)
    hora_valida_atual = validar_e_normalizar_hora(campo_hora)
    if hora_valida_atual:
        ph, pm = (int(x) for x in hora_valida_atual.split(":"))
        hora_inicial_picker = datetime.time(ph, pm)

    time_picker_dialog = (
        ft.TimePicker(
            value=hora_inicial_picker,
            hour_format=ft.TimePickerHourFormat.H24,
            help_text="Escolha o horário do lembrete",
            confirm_text="Confirmar",
            cancel_text="Cancelar",
            on_change=ao_escolher_no_relogio,
            on_dismiss=lambda e: set_mostrar_relogio(False),
        )
        if mostrar_relogio
        else None
    )

    # ---- Modal Principal ----
    dialog_principal = None
    if modal is not None:
        if modal["tipo"] in ("criar", "editar"):
            resumo_avisos = descrever_avisos_programados(
                data_selecionada, campo_hora, int(campo_antecedencia)
            )
            dialog_principal = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Novo Lembrete"
                    if modal["tipo"] == "criar"
                    else "Editar Lembrete",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Container(
                            bgcolor=pal.green,
                            border=ft.Border.all(1.5, "#141414"),
                            border_radius=8,
                            padding=ft.Padding.symmetric(
                                horizontal=12, vertical=8
                            ),
                            content=ft.Row(
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(
                                        shad.LucideIcons.CALENDAR,
                                        size=16,
                                        color="#FFFFFF",
                                    ),
                                    ft.Text(
                                        f"Data: {data_selecionada.strftime('%d/%m/%Y')}",
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                ],
                            ),
                        ),
                        ft.TextField(
                            label="O que você quer lembrar?",
                            hint_text="Ex: Reunião, Consulta, Pagar conta...",
                            value=campo_titulo,
                            autofocus=True,
                            dense=True,
                            on_change=lambda e: set_campo_titulo(
                                e.control.value
                            ),
                            on_submit=confirmar_salvar_lembrete,
                        ),
                        ft.Row(
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.TextField(
                                    expand=True,
                                    label="Horário (HH:MM)",
                                    hint_text="Ex: 14:30",
                                    value=campo_hora,
                                    dense=True,
                                    on_change=lambda e: set_campo_hora(
                                        e.control.value
                                    ),
                                ),
                                botao_icone_quadrado(
                                    icone=shad.LucideIcons.CLOCK,
                                    pal=pal,
                                    bgcolor=pal.crimson,
                                    icon_color="#FFFFFF",
                                    tooltip="Escolher horário no relógio",
                                    tamanho=40,
                                    on_click=lambda e: set_mostrar_relogio(
                                        True
                                    ),
                                ),
                            ],
                        ),
                        ft.Dropdown(
                            label="Enviar lembrete",
                            value=campo_antecedencia,
                            dense=True,
                            options=[
                                ft.dropdown.Option(key=str(minutos), text=rotulo)
                                for minutos, rotulo in OPCOES_ANTECEDENCIA
                            ],
                            on_select=lambda e: set_campo_antecedencia(
                                e.control.value
                            ),
                        ),
                        ft.TextField(
                            label="Observação (opcional)",
                            hint_text="Detalhes adicionais...",
                            value=campo_descricao,
                            dense=True,
                            on_change=lambda e: set_campo_descricao(
                                e.control.value
                            ),
                        ),
                        ft.Container(
                            bgcolor=pal.card_alt_bg,
                            border=ft.Border.all(1.4, pal.border),
                            border_radius=8,
                            padding=10,
                            content=ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(
                                        shad.LucideIcons.BELL,
                                        size=15,
                                        color=pal.crimson_text_accent,
                                    ),
                                    ft.Text(
                                        resumo_avisos,
                                        size=11,
                                        color=pal.text_secondary,
                                        expand=True,
                                    ),
                                ],
                            ),
                        ),
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Agendar",
                        bgcolor=pal.green,
                        color="#FFFFFF",
                        on_click=confirmar_salvar_lembrete,
                    ),
                ],
            )

        elif modal["tipo"] == "excluir":
            dialog_principal = ft.AlertDialog(
                modal=True,
                bgcolor=pal.card_bg,
                title=ft.Text(
                    "Excluir Lembrete",
                    weight=ft.FontWeight.BOLD,
                    color=pal.text_primary,
                ),
                content=ft.Text(
                    f"Deseja excluir o lembrete '{modal['titulo']}'?",
                    color=pal.text_secondary,
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Excluir",
                        bgcolor=pal.crimson,
                        color="#FFFFFF",
                        on_click=confirmar_excluir_lembrete,
                    ),
                ],
            )

    ft.use_dialog(dialog_principal)
    ft.use_dialog(time_picker_dialog)

    # ---- Grade Mensal Neo-Brutalist (idêntica aos mockups 1 e 10) ----
    semanas = vm.gerar_grade_mes(ano_visivel, mes_visivel)
    resumo_mes = vm.resumo_dias_no_mes(ano_visivel, mes_visivel)

    cabecalho_dias_semana = ft.Container(
        border=ft.Border.only(
            top=ft.BorderSide(1.8, pal.border),
            bottom=ft.BorderSide(1.8, pal.border),
        ),
        bgcolor=pal.card_alt_bg if not pal.is_dark else pal.topbar_bg,
        content=ft.Row(
            spacing=0,
            controls=[
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    padding=ft.Padding.symmetric(vertical=7),
                    border=ft.Border.only(
                        left=ft.BorderSide(1.4, pal.border)
                        if idx > 0
                        else ft.BorderSide(0, pal.card_bg)
                    ),
                    content=ft.Text(
                        nome_dia,
                        size=12,
                        weight=ft.FontWeight.W_800,
                        color=pal.crimson_text_accent
                        if idx == 0
                        else pal.text_secondary,
                    ),
                )
                for idx, nome_dia in enumerate(NOMES_DIAS_SEMANA_CURTOS)
            ],
        ),
    )

    linhas_calendario: list[ft.Control] = []
    for semana in semanas:
        celulas_semana: list[ft.Control] = []
        for dia in semana:
            if dia is None:
                celulas_semana.append(
                    ft.Container(
                        expand=True,
                        height=42,
                        bgcolor=pal.empty_cell_bg,
                        border_radius=7,
                        border=ft.Border.all(
                            1,
                            "#2A2D35" if pal.is_dark else "#C5BFAF",
                        ),
                    )
                )
                continue

            eh_selecionado = dia == data_selecionada
            eh_hoje = dia == hoje
            info_dia = resumo_mes.get(dia.day)

            if eh_selecionado:
                cor_fundo = pal.green
                borda = ft.Border.all(
                    2, "#141414" if not pal.is_dark else pal.border_strong
                )
                cor_numero = "#FFFFFF"
                sombra_cel = sombra_brutal(pal, 2, 2)
            elif eh_hoje:
                cor_fundo = pal.card_alt_bg
                borda = ft.Border.all(2, pal.crimson)
                cor_numero = pal.crimson_text_accent
                sombra_cel = None
            else:
                cor_fundo = pal.card_bg
                borda = ft.Border.all(1.4, pal.border)
                cor_numero = pal.text_primary
                sombra_cel = None

            indicadores_dia: list[ft.Control] = []
            if info_dia is not None:
                pendentes_dia, total_dia = info_dia
                cor_bolinha = (
                    ("#FFFFFF" if eh_selecionado else pal.crimson_text_accent)
                    if pendentes_dia > 0
                    else ("#A7F3D0" if eh_selecionado else pal.green)
                )
                qtd_bolinhas = min(3, total_dia)
                indicadores_dia.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=2,
                        controls=[
                            ft.Container(
                                width=5,
                                height=5,
                                border_radius=3,
                                bgcolor=cor_bolinha,
                            )
                            for _ in range(qtd_bolinhas)
                        ],
                    )
                )
            else:
                indicadores_dia.append(ft.Container(height=5))

            celulas_semana.append(
                ft.Container(
                    expand=True,
                    height=42,
                    ink=True,
                    bgcolor=cor_fundo,
                    border=borda,
                    shadow=sombra_cel,
                    border_radius=7,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda e, d=dia: selecionar_dia(d),
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=2,
                        controls=[
                            ft.Text(
                                str(dia.day),
                                size=13,
                                weight=ft.FontWeight.W_900
                                if (eh_selecionado or eh_hoje)
                                else ft.FontWeight.W_700,
                                color=cor_numero,
                            ),
                            *indicadores_dia,
                        ],
                    ),
                )
            )
        linhas_calendario.append(ft.Row(spacing=6, controls=celulas_semana))

    # ---- Lembretes do Dia e Próximos ----
    lembretes_dia = vm.lembretes_do_dia(data_selecionada)
    proximos = [
        lmb
        for lmb in vm.proximos_lembretes(limite=5)
        if lmb.data_pura != data_selecionada
    ]

    controles_dia: list[ft.Control] = [
        LembreteCard(
            lembrete=lmb,
            pal=pal,
            on_alternar_concluido=lambda item, val: app_state.alternar_conclusao_lembrete(
                item.id, val
            ),
            on_editar=abrir_modal_editar,
            on_excluir=abrir_modal_excluir,
        )
        for lmb in lembretes_dia
    ]

    if not controles_dia:
        controles_dia.append(
            ft.Container(
                width=float("inf"),
                bgcolor=pal.card_bg,
                border=borda_brutal(pal, largura=1.8),
                shadow=sombra_brutal(pal, 2, 2),
                border_radius=10,
                padding=ft.Padding.symmetric(horizontal=16, vertical=18),
                alignment=ft.Alignment.CENTER,
                content=ft.Row(
                    tight=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            shad.LucideIcons.BELL,
                            size=16,
                            color=pal.text_muted,
                        ),
                        ft.Text(
                            "Nenhum lembrete marcado para esta data.",
                            size=13,
                            color=pal.text_secondary,
                            italic=True,
                        ),
                    ],
                ),
            )
        )

    secao_proximos: list[ft.Control] = []
    if proximos:
        secao_proximos.extend(
            [
                ft.Container(height=4),
                ft.Text(
                    "Próximos Lembretes",
                    size=15,
                    weight=ft.FontWeight.W_800,
                    color=pal.text_primary,
                ),
                *[
                    LembreteCard(
                        lembrete=lmb,
                        pal=pal,
                        mostrar_data=True,
                        on_alternar_concluido=lambda item, val: app_state.alternar_conclusao_lembrete(
                            item.id, val
                        ),
                        on_editar=abrir_modal_editar,
                        on_excluir=abrir_modal_excluir,
                    )
                    for lmb in proximos
                ],
            ]
        )

    bg_banner_marcar = pal.crimson if pal.is_dark else pal.green

    corpo = ft.SafeArea(
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                barra_topo_brutal(
                    titulo="Agenda & Lembretes",
                    pal=pal,
                    fundo_crimson=not pal.is_dark,
                    leading_bgcolor=pal.crimson
                    if pal.is_dark
                    else pal.plum_dark,
                    on_leading=lambda e: ft.context.page.navigate("/hub"),
                    actions=[
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.CALENDAR,
                            pal=pal,
                            bgcolor=pal.plum_dark
                            if not pal.is_dark
                            else pal.card_alt_bg,
                            icon_color="#FFFFFF"
                            if not pal.is_dark
                            else pal.text_primary,
                            tooltip="Ir para Hoje",
                            on_click=ir_para_hoje,
                        ),
                        botao_icone_quadrado(
                            icone=shad.LucideIcons.BELL,
                            pal=pal,
                            bgcolor=pal.slate
                            if not pal.is_dark
                            else pal.card_alt_bg,
                            icon_color="#FFFFFF"
                            if not pal.is_dark
                            else pal.text_primary,
                            tooltip="Enviar notificação de teste",
                            on_click=testar_notificacao,
                        ),
                    ],
                ),
                ft.Container(
                    padding=16,
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=12,
                        controls=[
                            # Cartão Neo-Brutalist do Calendário Mensal
                            ft.Container(
                                bgcolor=pal.card_bg,
                                border=borda_brutal(pal, largura=2),
                                shadow=sombra_brutal(pal, 3, 3),
                                border_radius=12,
                                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                                content=ft.Column(
                                    spacing=0,
                                    controls=[
                                        ft.Container(
                                            padding=ft.Padding.symmetric(
                                                horizontal=12, vertical=10
                                            ),
                                            content=ft.Row(
                                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    botao_icone_quadrado(
                                                        icone=shad.LucideIcons.CHEVRON_LEFT,
                                                        pal=pal,
                                                        bgcolor=pal.plum_dark
                                                        if not pal.is_dark
                                                        else pal.card_alt_bg,
                                                        icon_color="#FFFFFF"
                                                        if not pal.is_dark
                                                        else pal.text_primary,
                                                        tooltip="Mês anterior",
                                                        tamanho=30,
                                                        icon_size=15,
                                                        on_click=lambda e: mudar_mes(
                                                            -1
                                                        ),
                                                    ),
                                                    ft.Text(
                                                        f"{NOMES_MESES[mes_visivel]} {ano_visivel}",
                                                        size=16,
                                                        weight=ft.FontWeight.W_900,
                                                        color=pal.text_primary,
                                                    ),
                                                    botao_icone_quadrado(
                                                        icone=shad.LucideIcons.CHEVRON_RIGHT,
                                                        pal=pal,
                                                        bgcolor=pal.slate
                                                        if not pal.is_dark
                                                        else pal.card_alt_bg,
                                                        icon_color="#FFFFFF"
                                                        if not pal.is_dark
                                                        else pal.text_primary,
                                                        tooltip="Próximo mês",
                                                        tamanho=30,
                                                        icon_size=15,
                                                        on_click=lambda e: mudar_mes(
                                                            1
                                                        ),
                                                    ),
                                                ],
                                            ),
                                        ),
                                        cabecalho_dias_semana,
                                        ft.Container(
                                            padding=10,
                                            content=ft.Column(
                                                spacing=6,
                                                controls=linhas_calendario,
                                            ),
                                        ),
                                    ],
                                ),
                            ),
                            # Data Selecionada sublinhada + Barra de Marcar Lembrete
                            ft.Column(
                                spacing=8,
                                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                                controls=[
                                    ft.Column(
                                        spacing=2,
                                        controls=[
                                            ft.Text(
                                                formatar_data_extenso(
                                                    data_selecionada
                                                ),
                                                size=13,
                                                weight=ft.FontWeight.W_800,
                                                color=pal.text_primary,
                                            ),
                                            ft.Container(
                                                width=210,
                                                height=2,
                                                bgcolor=pal.border_strong,
                                            ),
                                        ],
                                    ),
                                    ft.Container(
                                        ink=True,
                                        on_click=abrir_modal_novo,
                                        bgcolor=bg_banner_marcar,
                                        border=ft.Border.all(
                                            2,
                                            "#141414"
                                            if not pal.is_dark
                                            else pal.border_strong,
                                        ),
                                        shadow=sombra_brutal(pal, 3, 3),
                                        border_radius=10,
                                        padding=ft.Padding.symmetric(
                                            horizontal=14, vertical=11
                                        ),
                                        content=ft.Row(
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                            controls=[
                                                ft.Row(
                                                    spacing=10,
                                                    controls=[
                                                        ft.Icon(
                                                            shad.LucideIcons.BELL,
                                                            color="#FFFFFF",
                                                            size=17,
                                                        ),
                                                        ft.Text(
                                                            f"Marcar lembrete em {data_selecionada.strftime('%d/%m/%Y')}",
                                                            size=13,
                                                            weight=ft.FontWeight.W_700,
                                                            color="#FFFFFF",
                                                        ),
                                                    ],
                                                ),
                                                ft.Icon(
                                                    shad.LucideIcons.CHEVRON_RIGHT,
                                                    color="#FFFFFF",
                                                    size=17,
                                                ),
                                            ],
                                        ),
                                    ),
                                ],
                            ),
                            *controles_dia,
                            *secao_proximos,
                            ft.Container(height=56),
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.View(
        route="/agenda",
        bgcolor=pal.bg,
        padding=0,
        spacing=0,
        floating_action_button=fab_quadrado_brutal(
            icone=ft.Icons.ADD_ALARM_ROUNDED,
            bgcolor=pal.crimson,
            pal=pal,
            tooltip="Novo Lembrete na Data Selecionada",
            on_click=abrir_modal_novo,
        ),
        controls=[envolver_shad_theme(pal, corpo)],
    )
