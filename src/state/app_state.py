from collections import defaultdict
from database.database_manager import DatabaseManager
from models.gasto import Gasto
from models.configuracao import Configuracao
from models.pasta import Pasta
from models.anotacao import Anotacao
from models.item_tarefa import ItemTarefa
from models.lembrete import Lembrete


class AppState:
    _instance = None

    def __new__(cls):
        # O AppState também é um Singleton mas com um Observer
        if cls._instance is None:
            cls._instance = super(AppState, cls).__new__(cls)
            cls._instance._inicializado = False
        return cls._instance

    def __init__(self):
        if not self._inicializado:
            self.db_manager = DatabaseManager()

            self.gastos: list[Gasto] = []
            self.config: Configuracao | None = None

            self.pastas: list[Pasta] = []
            self.anotacoes: list[Anotacao] = []
            self.itens_por_anotacao: dict[int, list[ItemTarefa]] = {}
            self.lembretes: list[Lembrete] = []

            # Filtro de pasta selecionado na seção de anotações ("todas", "sem_pasta", ou int id da pasta)
            self.pasta_filtro_ativa: str | int = "todas"

            self._listeners = []
            self._agenda_sync_callback = None
            self._inicializado = True

    def add_listener(self, listener_callback):
        """Sintoniza uma tela para ouvir as atualizações de estado"""
        if listener_callback not in self._listeners:
            self._listeners.append(listener_callback)

    def remove_listener(self, listener_callback):
        """Remove a tela dos ouvintes"""
        if listener_callback in self._listeners:
            self._listeners.remove(listener_callback)

    def notificar_listeners(self):
        """Avisa todas as telas sintonizadas que elas precisam se atualizar"""
        for listener in list(self._listeners):
            listener()

    def fetch_dados(self):
        """Busca os dados mais recentes do banco e atualiza a memória"""
        self.gastos = self.db_manager.listar_gastos()
        self.config = self.db_manager.obter_configuracao()

        self.pastas = self.db_manager.listar_pastas()
        self.anotacoes = self.db_manager.listar_anotacoes()
        self.lembretes = self.db_manager.listar_lembretes()

        agrupados: dict[int, list[ItemTarefa]] = defaultdict(list)
        for item in self.db_manager.listar_todos_itens_tarefa():
            agrupados[item.anotacao_id].append(item)
        self.itens_por_anotacao = dict(agrupados)

        if isinstance(self.pasta_filtro_ativa, int):
            ids_existentes = {p.id for p in self.pastas}
            if self.pasta_filtro_ativa not in ids_existentes:
                self.pasta_filtro_ativa = "todas"

        self.notificar_listeners()

    # ========================
    # Gastos e Configurações
    # ========================

    def adicionar_gasto(self, gasto: Gasto):
        """Salva no banco, busca a lista atualizada e avisa as telas"""
        self.db_manager.inserir_gasto(gasto)
        self.fetch_dados()

    def remover_gasto(self, id_gasto: int):
        """Remove do banco, busca a lista atualizada e avisa as telas"""
        self.db_manager.excluir_gasto(id_gasto)
        self.fetch_dados()

    def salvar_configuracao(self, nova_config: Configuracao):
        """Atualiza as configurações no banco e avisa as telas"""
        self.db_manager.salvar_configuracao(nova_config)
        self.fetch_dados()

    @property
    def is_dark(self) -> bool:
        if self.config is None:
            return True
        return (getattr(self.config, "tema", "dark") or "dark") != "light"

    def definir_tema(self, modo: str, page=None):
        """Define 'dark' ou 'light', persiste no SQLite e atualiza a página Flet."""
        novo_tema = "light" if modo == "light" else "dark"
        cfg = self.config or self.db_manager.obter_configuracao()
        cfg.tema = novo_tema
        self.db_manager.salvar_configuracao(cfg)
        self.fetch_dados()
        if page is not None:
            import flet as ft

            page.theme_mode = (
                ft.ThemeMode.LIGHT if novo_tema == "light" else ft.ThemeMode.DARK
            )
            page.update()

    def alternar_tema(self, page=None):
        """Alterna entre a versão Dark e a versão White (Paper Light)."""
        proximo = "light" if self.is_dark else "dark"
        self.definir_tema(proximo, page=page)

    # ========================
    # Pastas
    # ========================

    def definir_pasta_filtro(self, filtro: str | int):
        self.pasta_filtro_ativa = filtro
        self.notificar_listeners()

    def criar_pasta(self, nome: str, cor: str = "BLUE_400") -> Pasta:
        pasta = self.db_manager.criar_pasta(nome=nome, cor=cor)
        self.fetch_dados()
        return pasta

    def atualizar_pasta(self, id_pasta: int, nome: str, cor: str | None = None):
        self.db_manager.atualizar_pasta(id_pasta=id_pasta, nome=nome, cor=cor)
        self.fetch_dados()

    def remover_pasta(self, id_pasta: int):
        if self.pasta_filtro_ativa == id_pasta:
            self.pasta_filtro_ativa = "todas"
        self.db_manager.excluir_pasta(id_pasta)
        self.fetch_dados()

    # ========================
    # Anotações
    # ========================

    def criar_anotacao(
        self,
        titulo: str,
        tipo: str,
        pasta_id: int | None = None,
        conteudo: str = "",
    ) -> Anotacao:
        nota = self.db_manager.criar_anotacao(
            titulo=titulo,
            tipo=tipo,
            pasta_id=pasta_id,
            conteudo=conteudo,
        )
        self.fetch_dados()
        return nota

    def salvar_anotacao(self, anotacao: Anotacao):
        self.db_manager.salvar_anotacao(anotacao)
        self.fetch_dados()

    def mover_anotacao_pasta(self, id_anotacao: int, pasta_id: int | None):
        self.db_manager.mover_anotacao_pasta(id_anotacao=id_anotacao, pasta_id=pasta_id)
        self.fetch_dados()

    def remover_anotacao(self, id_anotacao: int):
        self.db_manager.excluir_anotacao(id_anotacao)
        self.fetch_dados()

    # ========================
    # Itens de Tarefa
    # ========================

    def adicionar_item_tarefa(self, id_anotacao: int, texto: str) -> ItemTarefa:
        item = self.db_manager.adicionar_item_tarefa(id_anotacao=id_anotacao, texto=texto)
        self.fetch_dados()
        return item

    def alternar_item_tarefa(self, id_item: int, concluida: bool | None = None):
        self.db_manager.alternar_item_tarefa(id_item=id_item, concluida=concluida)
        self.fetch_dados()

    def editar_item_tarefa(self, id_item: int, novo_texto: str):
        self.db_manager.editar_item_tarefa(id_item=id_item, novo_texto=novo_texto)
        self.fetch_dados()

    def remover_item_tarefa(self, id_item: int):
        self.db_manager.excluir_item_tarefa(id_item)
        self.fetch_dados()

    def limpar_itens_concluidos(self, id_anotacao: int):
        self.db_manager.limpar_itens_concluidos(id_anotacao)
        self.fetch_dados()

    # ========================
    # Agenda e Lembretes
    # ========================

    def registrar_sync_agenda(self, callback):
        self._agenda_sync_callback = callback

    def _disparar_sync_agenda(self):
        if self._agenda_sync_callback is not None:
            self._agenda_sync_callback()

    def criar_lembrete(
        self,
        titulo: str,
        data_evento,
        hora_evento: str,
        antecedencia_minutos: int = 15,
        descricao: str = "",
    ) -> Lembrete:
        lembrete = self.db_manager.criar_lembrete(
            titulo=titulo,
            data_evento=data_evento,
            hora_evento=hora_evento,
            antecedencia_minutos=antecedencia_minutos,
            descricao=descricao,
        )
        self.fetch_dados()
        self._disparar_sync_agenda()
        return lembrete

    def salvar_lembrete(
        self, lembrete: Lembrete, recalcular_notificacoes: bool = True
    ):
        self.db_manager.salvar_lembrete(
            lembrete, recalcular_notificacoes=recalcular_notificacoes
        )
        self.fetch_dados()
        self._disparar_sync_agenda()

    def alternar_conclusao_lembrete(
        self, id_lembrete: int, concluido: bool | None = None
    ):
        self.db_manager.alternar_conclusao_lembrete(
            id_lembrete=id_lembrete, concluido=concluido
        )
        self.fetch_dados()
        self._disparar_sync_agenda()

    def marcar_lembrete_notificado(self, id_lembrete: int, tipo: str):
        self.db_manager.marcar_lembrete_notificado(id_lembrete=id_lembrete, tipo=tipo)
        self.fetch_dados()

    def remover_lembrete(self, id_lembrete: int):
        self.db_manager.excluir_lembrete(id_lembrete)
        self.fetch_dados()
        self._disparar_sync_agenda()
