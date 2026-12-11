import datetime
import re
import flet as ft
from models.lembrete import OPCOES_ANTECEDENCIA, Lembrete
from services.notification_service import ReminderNotificationService
from state.app_state import AppState
from viewmodels.agenda_viewmodel import (
    NOMES_DIAS_SEMANA_CURTOS,
    NOMES_MESES,
    AgendaViewModel,
    formatar_data_extenso,
)


_RE_HORA = re.compile(r"^(\d{1,2}):(\d{2})$")


def _notificar(texto: str, cor=ft.Colors.GREEN_700):
    ft.context.page.overlay.append(
        ft.SnackBar(ft.Text(texto), open=True, bgcolor=cor)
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
        bgcolor=ft.Colors.BLACK_26 if concluido else ft.Colors.BLUE_GREY_900,
        border=ft.Border.all(
            1,
            ft.Colors.GREEN_800 if concluido else ft.Colors.WHITE_12,
        ),
        border_radius=12,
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
                                    active_color=ft.Colors.GREEN_400,
                                    check_color=ft.Colors.BLACK,
                                    tooltip="Marcar lembrete como concluído",
                                    on_change=lambda e: on_alternar_concluido(
                                        lembrete, e.control.value
                                    ),
                                ),
                                ft.Container(
                                    bgcolor=ft.Colors.TEAL_900
                                    if not concluido
                                    else ft.Colors.BLACK_38,
                                    border_radius=8,
                                    padding=ft.Padding.symmetric(
                                        horizontal=8, vertical=4
                                    ),
                                    content=ft.Text(
                                        f"{prefixo_data}{lembrete.hora_evento}",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.TEAL_200
                                        if not concluido
                                        else ft.Colors.WHITE_54,
                                    ),
                                ),
                                ft.Text(
                                    lembrete.titulo,
                                    size=15,
                                    weight=ft.FontWeight.BOLD,
                                    expand=True,
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    style=ft.TextStyle(
                                        decoration=ft.TextDecoration.LINE_THROUGH
                                        if concluido
                                        else ft.TextDecoration.NONE,
                                        color=ft.Colors.WHITE_54
                                        if concluido
                                        else ft.Colors.WHITE,
                                    ),
                                ),
                            ],
                        ),
                        ft.Row(
                            tight=True,
                            spacing=0,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    icon_size=18,
                                    icon_color=ft.Colors.WHITE_54,
                                    tooltip="Editar lembrete",
                                    on_click=lambda e: on_editar(lembrete),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_size=18,
                                    icon_color=ft.Colors.RED_300,
                                    tooltip="Excluir lembrete",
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
                                color=ft.Colors.WHITE_70,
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
                                ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED
                                if not concluido
                                else ft.Icons.CHECK_CIRCLE_OUTLINE,
                                size=13,
                                color=ft.Colors.AMBER_300
                                if not concluido
                                else ft.Colors.GREEN_400,
                            ),
                            ft.Text(
                                "Concluído" if concluido else texto_alarme,
                                size=11,
                                color=ft.Colors.GREEN_400
                                if concluido
                                else ft.Colors.WHITE_70,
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
    Tela de Agenda & Lembretes com calendário mensal interativo,
    agendamento por data/horário e escolha de antecedência da notificação.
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

    hoje = datetime.date.today()
    ano_visivel, set_ano_visivel = ft.use_state(hoje.year)
    mes_visivel, set_mes_visivel = ft.use_state(hoje.month)
    data_selecionada, set_data_selecionada = ft.use_state(hoje)

    # Estados do modal de criar/editar/excluir lembrete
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
            _notificar("Serviço de notificações ativo!")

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
            _notificar("Digite um título para o lembrete!", ft.Colors.RED_700)
            return

        hora_norm = validar_e_normalizar_hora(campo_hora)
        if not hora_norm:
            _notificar(
                "Horário inválido! Use o formato HH:MM (ex: 09:00 ou 14:30).",
                ft.Colors.RED_700,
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
                    f"Lembrete salvo! (O horário de {novo.rotulo_antecedencia} já passou; você será avisado às {hora_norm})"
                )
            else:
                _notificar(
                    f"Lembrete agendado para {data_selecionada.strftime('%d/%m/%Y')} às {hora_norm}!"
                )

        elif modal and modal["tipo"] == "editar":
            existente = app_state.db_manager.obter_lembrete(modal["id"])
            if existente is not None:
                existente.titulo = titulo_limpo
                existente.data_evento = data_selecionada
                existente.hora_evento = hora_norm
                existente.antecedencia_minutos = antec
                existente.descricao = campo_descricao.strip()
                app_state.salvar_lembrete(existente, recalcular_notificacoes=True)
            set_modal(None)
            _notificar("Lembrete atualizado!")

    def confirmar_excluir_lembrete(e=None):
        if modal and modal["tipo"] == "excluir":
            nome = modal["titulo"]
            app_state.remover_lembrete(modal["id"])
            set_modal(None)
            _notificar(f"Lembrete '{nome}' excluído!")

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

    # ---- Modal Principal (Criar / Editar / Excluir) ----
    dialog_principal = None
    if modal is not None:
        if modal["tipo"] in ("criar", "editar"):
            resumo_avisos = descrever_avisos_programados(
                data_selecionada, campo_hora, int(campo_antecedencia)
            )
            dialog_principal = ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Novo Lembrete"
                    if modal["tipo"] == "criar"
                    else "Editar Lembrete"
                ),
                content=ft.Column(
                    tight=True,
                    spacing=12,
                    controls=[
                        ft.Container(
                            bgcolor=ft.Colors.TEAL_900,
                            border_radius=10,
                            padding=ft.Padding.symmetric(
                                horizontal=12, vertical=8
                            ),
                            content=ft.Row(
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(
                                        ft.Icons.EVENT_ROUNDED,
                                        size=18,
                                        color=ft.Colors.TEAL_200,
                                    ),
                                    ft.Text(
                                        f"Data: {data_selecionada.strftime('%d/%m/%Y')}",
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.WHITE,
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
                            on_change=lambda e: set_campo_titulo(e.control.value),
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
                                ft.IconButton(
                                    icon=ft.Icons.ACCESS_TIME_ROUNDED,
                                    bgcolor=ft.Colors.TEAL_700,
                                    icon_color=ft.Colors.WHITE,
                                    tooltip="Escolher horário no relógio",
                                    on_click=lambda e: set_mostrar_relogio(True),
                                ),
                            ],
                        ),
                        ft.Dropdown(
                            label="Enviar lembrete",
                            leading_icon=ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED,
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
                            bgcolor=ft.Colors.BLACK_26,
                            border_radius=8,
                            padding=10,
                            content=ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(
                                        ft.Icons.INFO_OUTLINE,
                                        size=15,
                                        color=ft.Colors.AMBER_300,
                                    ),
                                    ft.Text(
                                        resumo_avisos,
                                        size=11,
                                        color=ft.Colors.WHITE_70,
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
                        bgcolor=ft.Colors.TEAL_600,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_salvar_lembrete,
                    ),
                ],
            )

        elif modal["tipo"] == "excluir":
            dialog_principal = ft.AlertDialog(
                modal=True,
                title=ft.Text("Excluir Lembrete"),
                content=ft.Text(
                    f"Deseja excluir o lembrete '{modal['titulo']}'?"
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar", on_click=lambda e: set_modal(None)
                    ),
                    ft.Button(
                        "Excluir",
                        bgcolor=ft.Colors.RED_700,
                        color=ft.Colors.WHITE,
                        on_click=confirmar_excluir_lembrete,
                    ),
                ],
            )

    ft.use_dialog(dialog_principal)
    ft.use_dialog(time_picker_dialog)

    # ---- Grade Mensal do Calendário ----
    semanas = vm.gerar_grade_mes(ano_visivel, mes_visivel)
    resumo_mes = vm.resumo_dias_no_mes(ano_visivel, mes_visivel)

    cabecalho_dias_semana = ft.Row(
        spacing=4,
        controls=[
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding.symmetric(vertical=4),
                content=ft.Text(
                    nome_dia,
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.RED_300
                    if idx == 0
                    else ft.Colors.WHITE_54,
                ),
            )
            for idx, nome_dia in enumerate(NOMES_DIAS_SEMANA_CURTOS)
        ],
    )

    linhas_calendario: list[ft.Control] = []
    for semana in semanas:
        celulas_semana: list[ft.Control] = []
        for dia in semana:
            if dia is None:
                celulas_semana.append(ft.Container(expand=True, height=44))
                continue

            eh_selecionado = dia == data_selecionada
            eh_hoje = dia == hoje
            info_dia = resumo_mes.get(dia.day)  # (pendentes, total) ou None

            if eh_selecionado:
                cor_fundo = ft.Colors.TEAL_700
                borda = ft.Border.all(1.5, ft.Colors.TEAL_200)
                cor_numero = ft.Colors.WHITE
            elif eh_hoje:
                cor_fundo = ft.Colors.BLACK_26
                borda = ft.Border.all(1.5, ft.Colors.BLUE_400)
                cor_numero = ft.Colors.BLUE_300
            else:
                cor_fundo = ft.Colors.TRANSPARENT
                borda = ft.Border.all(1, ft.Colors.WHITE_10)
                cor_numero = ft.Colors.WHITE

            indicadores_dia: list[ft.Control] = []
            if info_dia is not None:
                pendentes_dia, total_dia = info_dia
                cor_bolinha = (
                    ft.Colors.AMBER_300
                    if pendentes_dia > 0
                    else ft.Colors.GREEN_400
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
                    height=44,
                    ink=True,
                    bgcolor=cor_fundo,
                    border=borda,
                    border_radius=10,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda e, d=dia: selecionar_dia(d),
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=3,
                        controls=[
                            ft.Text(
                                str(dia.day),
                                size=13,
                                weight=ft.FontWeight.BOLD
                                if (eh_selecionado or eh_hoje or info_dia)
                                else ft.FontWeight.NORMAL,
                                color=cor_numero,
                            ),
                            *indicadores_dia,
                        ],
                    ),
                )
            )
        linhas_calendario.append(ft.Row(spacing=4, controls=celulas_semana))

    # ---- Lembretes da Data Selecionada ----
    lembretes_dia = vm.lembretes_do_dia(data_selecionada)
    proximos = [
        lmb
        for lmb in vm.proximos_lembretes(limite=5)
        if lmb.data_pura != data_selecionada
    ]

    controles_dia: list[ft.Control] = [
        LembreteCard(
            lembrete=lmb,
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
                bgcolor=ft.Colors.BLACK_26,
                border_radius=12,
                padding=16,
                alignment=ft.Alignment.CENTER,
                content=ft.Text(
                    "Nenhum lembrete marcado para esta data.",
                    size=13,
                    color=ft.Colors.WHITE_54,
                    italic=True,
                ),
            )
        )

    secao_proximos: list[ft.Control] = []
    if proximos:
        secao_proximos.extend(
            [
                ft.Container(height=6),
                ft.Text(
                    "Próximos Lembretes",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE_70,
                ),
                *[
                    LembreteCard(
                        lembrete=lmb,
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

    return ft.View(
        route="/agenda",
        appbar=ft.AppBar(
            leading=ft.IconButton(
                icon=ft.Icons.GRID_VIEW_ROUNDED,
                tooltip="Voltar ao Hub Principal",
                on_click=lambda e: ft.context.page.navigate("/"),
            ),
            automatically_imply_leading=False,
            title=ft.Text("Agenda & Lembretes"),
            bgcolor=ft.Colors.SURFACE_BRIGHT,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.TODAY_ROUNDED,
                    tooltip="Ir para Hoje",
                    on_click=ir_para_hoje,
                ),
                ft.IconButton(
                    icon=ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED,
                    tooltip="Enviar notificação de teste",
                    on_click=testar_notificacao,
                ),
            ],
        ),
        floating_action_button=ft.FloatingActionButton(
            icon=ft.Icons.ADD_ALARM_ROUNDED,
            tooltip="Novo Lembrete na Data Selecionada",
            bgcolor=ft.Colors.TEAL_600,
            on_click=abrir_modal_novo,
        ),
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Container(
                    padding=16,
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=12,
                        controls=[
                            # Cartão do Calendário Mensal
                            ft.Container(
                                bgcolor=ft.Colors.BLUE_GREY_900,
                                border=ft.Border.all(1, ft.Colors.WHITE_12),
                                border_radius=16,
                                padding=12,
                                content=ft.Column(
                                    spacing=8,
                                    controls=[
                                        ft.Row(
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                            controls=[
                                                ft.IconButton(
                                                    icon=ft.Icons.CHEVRON_LEFT_ROUNDED,
                                                    tooltip="Mês anterior",
                                                    on_click=lambda e: mudar_mes(-1),
                                                ),
                                                ft.Text(
                                                    f"{NOMES_MESES[mes_visivel]} {ano_visivel}",
                                                    size=17,
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                ft.IconButton(
                                                    icon=ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                                    tooltip="Próximo mês",
                                                    on_click=lambda e: mudar_mes(1),
                                                ),
                                            ],
                                        ),
                                        cabecalho_dias_semana,
                                        *linhas_calendario,
                                    ],
                                ),
                            ),
                            # Cabeçalho da Data Selecionada + Botão FlatList de Agendar
                            ft.Column(
                                spacing=8,
                                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                                controls=[
                                    ft.Text(
                                        formatar_data_extenso(data_selecionada),
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.TEAL_200,
                                    ),
                                    ft.Container(
                                        ink=True,
                                        on_click=abrir_modal_novo,
                                        bgcolor=ft.Colors.TEAL_900,
                                        border=ft.Border.all(1, ft.Colors.TEAL_400),
                                        border_radius=12,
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
                                                            ft.Icons.ADD_ALERT_ROUNDED,
                                                            color=ft.Colors.TEAL_200,
                                                            size=20,
                                                        ),
                                                        ft.Text(
                                                            f"Marcar lembrete em {data_selecionada.strftime('%d/%m/%Y')}",
                                                            size=14,
                                                            weight=ft.FontWeight.BOLD,
                                                            color=ft.Colors.WHITE,
                                                        ),
                                                    ],
                                                ),
                                                ft.Icon(
                                                    ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                                    color=ft.Colors.WHITE_70,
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
            )
        ],
    )
