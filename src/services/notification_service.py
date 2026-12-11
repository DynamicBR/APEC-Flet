import asyncio
import datetime
import importlib
import shutil
import flet as ft
from models.lembrete import Lembrete
from state.app_state import AppState


class ReminderNotificationService:
    """
    Serviço de agendamento e envio de notificações da Agenda do APEC.
    Dispara notificações:
    1. Na antecedência configurada (15 min, 30 min, 1h ou 1 dia antes)
    2. Na hora exata do compromisso
    Funciona em Linux (notify-send + banner no app), Web/Android/iOS/Windows/macOS
    (flet-notifications com fallback seguro sem travar o cliente desktop light).
    """

    _instancias_por_pagina: dict[int, "ReminderNotificationService"] = {}

    def __init__(self, page: ft.Page):
        self.page = page
        self.app_state = AppState()
        self._rodando = False
        self._task_loop: asyncio.Task | None = None
        self._ftn_service = None
        self._ftn_keepalive = None
        self._ftn_disponivel = False

        self._inicializar_flet_notifications()
        self.app_state.registrar_sync_agenda(self.agendar_sincronizacao_nativa)
        ReminderNotificationService._instancias_por_pagina[id(page)] = self

    @classmethod
    def obter_para_pagina(cls, page: ft.Page) -> "ReminderNotificationService | None":
        return cls._instancias_por_pagina.get(id(page))

    def _inicializar_flet_notifications(self):
        # Em Linux desktop nativo com notify-send disponível, priorizamos notify-send
        # para não depender de `flet build` no cliente desktop light.
        eh_linux_desktop = (
            not self.page.web
            and self.page.platform == ft.PagePlatform.LINUX
            and shutil.which("notify-send") is not None
        )
        if eh_linux_desktop:
            self._ftn_disponivel = False
            return

        try:
            ftn = importlib.import_module("flet_notifications")

            def _ao_tocar_notificacao(e):
                self.page.navigate("/agenda")

            self._ftn_service = ftn.Notifications(on_tap=_ao_tocar_notificacao)
            # Mantém referência extra para que ServiceRegistry (sys.getrefcount > 4)
            # reconheça o serviço como ativo durante toda a vida útil da sessão.
            self._ftn_keepalive = (self._ftn_service,)
            self._ftn_disponivel = True
        except Exception:
            self._ftn_service = None
            self._ftn_keepalive = None
            self._ftn_disponivel = False

    def iniciar(self):
        """Inicia o monitor assíncrono em segundo plano na sessão da página."""
        if self._rodando:
            return
        self._rodando = True
        self._task_loop = self.page.run_task(self._loop_monitoramento)
        self.agendar_sincronizacao_nativa()

    def parar(self):
        self._rodando = False
        if self._task_loop and not self._task_loop.done():
            self._task_loop.cancel()
        ReminderNotificationService._instancias_por_pagina.pop(id(self.page), None)

    def agendar_sincronizacao_nativa(self):
        """Sincroniza alarmes nativos em plataformas móveis/Windows se suportado."""
        if not self._ftn_disponivel or self._ftn_service is None:
            return
        plataformas_schedule = {
            ft.PagePlatform.ANDROID,
            ft.PagePlatform.ANDROID_TV,
            ft.PagePlatform.IOS,
            ft.PagePlatform.MACOS,
            ft.PagePlatform.WINDOWS,
        }
        if self.page.web or self.page.platform not in plataformas_schedule:
            return
        try:
            self.page.run_task(self._sincronizar_alarmes_nativos)
        except Exception:
            pass

    async def _sincronizar_alarmes_nativos(self):
        if self._ftn_service is None:
            return
        try:
            permissao = await asyncio.wait_for(
                self._ftn_service.request_permissions(), timeout=2.5
            )
            if not permissao:
                return
            await asyncio.wait_for(self._ftn_service.cancel_all(), timeout=2.5)
            agora = datetime.datetime.now()
            for lmb in list(self.app_state.lembretes):
                if lmb.concluido:
                    continue
                dt_av = lmb.datetime_aviso_antecipado
                if (
                    dt_av is not None
                    and not lmb.notificado_antecedencia
                    and dt_av > agora
                ):
                    await asyncio.wait_for(
                        self._ftn_service.schedule(
                            id=lmb.id * 2,
                            when=dt_av,
                            title=f"Lembrete ({lmb.rotulo_antecedencia}): {lmb.titulo}",
                            body=f"Marcado para {lmb.data_pura.strftime('%d/%m/%Y')} às {lmb.hora_evento}",
                            payload=f"agenda:{lmb.id}",
                        ),
                        timeout=2.5,
                    )
                dt_ev = lmb.datetime_evento
                if not lmb.notificado_hora_exata and dt_ev > agora:
                    await asyncio.wait_for(
                        self._ftn_service.schedule(
                            id=lmb.id * 2 + 1,
                            when=dt_ev,
                            title=f"Agora ({lmb.hora_evento}): {lmb.titulo}",
                            body=lmb.descricao or "Horário do seu compromisso na Agenda APEC!",
                            payload=f"agenda:{lmb.id}",
                        ),
                        timeout=2.5,
                    )
        except Exception:
            pass

    async def _loop_monitoramento(self):
        """Verifica lembretes pendentes a cada 5 segundos enquanto o app está aberto."""
        while self._rodando:
            try:
                await self.verificar_lembretes_pendentes()
            except asyncio.CancelledError:
                break
            except Exception:
                pass
            await asyncio.sleep(5)

    async def verificar_lembretes_pendentes(
        self, agora: datetime.datetime | None = None
    ) -> list[tuple[int, str]]:
        """
        Verifica todos os lembretes ativos e dispara notificações devidas.
        Retorna lista de (lembrete_id, tipo_disparo) disparados nesta verificação.
        """
        instante = agora or datetime.datetime.now()
        disparados: list[tuple[int, str]] = []

        for lmb in list(self.app_state.lembretes):
            if lmb.concluido:
                continue

            dt_ev = lmb.datetime_evento
            dt_av = lmb.datetime_aviso_antecipado

            # 1. Notificação de antecedência (se configurada e antes da hora exata)
            if (
                dt_av is not None
                and not lmb.notificado_antecedencia
                and instante >= dt_av
            ):
                self.app_state.marcar_lembrete_notificado(lmb.id, "antecedencia")
                # Só emite o alerta antecipado se o horário exato ainda não chegou;
                # caso contrário, o bloco abaixo já emitirá o alerta da hora exata.
                if instante < dt_ev:
                    titulo_notif = f"🔔 Em breve ({lmb.rotulo_antecedencia}): {lmb.titulo}"
                    detalhe = f"Compromisso em {lmb.data_pura.strftime('%d/%m/%Y')} às {lmb.hora_evento}"
                    if lmb.descricao:
                        detalhe = f"{detalhe} — {lmb.descricao}"
                    await self.disparar_notificacao(
                        notif_id=lmb.id * 2,
                        titulo=titulo_notif,
                        corpo=detalhe,
                    )
                    disparados.append((lmb.id, "antecedencia"))

            # 2. Notificação na hora exata do compromisso
            if not lmb.notificado_hora_exata and instante >= dt_ev:
                self.app_state.marcar_lembrete_notificado(lmb.id, "exato")
                titulo_notif = f"⏰ Hora do lembrete ({lmb.hora_evento}): {lmb.titulo}"
                corpo_notif = (
                    lmb.descricao
                    if lmb.descricao
                    else f"Agendado para hoje ({lmb.data_pura.strftime('%d/%m/%Y')}) às {lmb.hora_evento}."
                )
                await self.disparar_notificacao(
                    notif_id=lmb.id * 2 + 1,
                    titulo=titulo_notif,
                    corpo=corpo_notif,
                )
                disparados.append((lmb.id, "exato"))

        return disparados

    async def enviar_notificacao_teste(self):
        """Envia uma notificação imediata para o usuário validar o funcionamento."""
        agora_str = datetime.datetime.now().strftime("%H:%M")
        await self.disparar_notificacao(
            notif_id=999991,
            titulo="🔔 Notificações da Agenda APEC ativas!",
            corpo=f"Teste enviado às {agora_str}. Seus lembretes avisarão no horário programado.",
        )

    async def disparar_notificacao(self, notif_id: int, titulo: str, corpo: str):
        """Envia notificação nativa do sistema operacional + alerta visual dentro do app."""
        enviou_nativo = False

        # Tentativa 1: flet-notifications (Web, Mobile, Windows, macOS ou build customizado)
        if self._ftn_disponivel and self._ftn_service is not None:
            try:
                permissao = await asyncio.wait_for(
                    self._ftn_service.request_permissions(), timeout=2.0
                )
                if permissao:
                    await asyncio.wait_for(
                        self._ftn_service.show(
                            id=notif_id,
                            title=titulo,
                            body=corpo,
                            payload="agenda",
                        ),
                        timeout=2.0,
                    )
                    enviou_nativo = True
            except Exception:
                enviou_nativo = False

        # Tentativa 2: notify-send nativo do Linux Desktop
        if not enviou_nativo and not self.page.web:
            bin_notify = shutil.which("notify-send")
            if bin_notify is not None:
                try:
                    proc = await asyncio.create_subprocess_exec(
                        bin_notify,
                        "-a",
                        "APEC Agenda",
                        "-i",
                        "appointment-soon",
                        titulo,
                        corpo,
                    )
                    await asyncio.wait_for(proc.wait(), timeout=2.0)
                    enviou_nativo = True
                except Exception:
                    pass

        # Sempre exibe também o alerta visual dentro do Flet para garantia total
        try:
            self.page.overlay.append(
                ft.SnackBar(
                    content=ft.Column(
                        tight=True,
                        spacing=2,
                        controls=[
                            ft.Text(
                                titulo,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(corpo, size=12, color=ft.Colors.WHITE_70),
                        ],
                    ),
                    bgcolor=ft.Colors.TEAL_800,
                    duration=7000,
                    open=True,
                    action="Ver Agenda",
                    on_action=lambda e: self.page.navigate("/agenda"),
                )
            )
            self.page.update()
        except Exception:
            pass
