import datetime
import os
from peewee import SqliteDatabase

from models import db
from models.gasto import Gasto
from models.configuracao import Configuracao
from models.pasta import Pasta
from models.anotacao import Anotacao
from models.item_tarefa import ItemTarefa
from models.lembrete import Lembrete


class DatabaseManager:
    _instance = None

    def __new__(cls):
        # Implementação Singleton
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._inicializado = False
        return cls._instance

    def __init__(self):
        if not self._inicializado:
            self.init_db()
            self._inicializado = True

    def init_db(self):
        """Configurar banco SQLite, conectando ao Proxy e criando tabelas.
        No Android/iOS utiliza FLET_APP_STORAGE_DATA (diretório gravável do app),
        com fallback para a raiz do projeto no Desktop.
        """
        storage_dir = os.getenv("FLET_APP_STORAGE_DATA")
        if storage_dir:
            os.makedirs(storage_dir, exist_ok=True)
            db_path = os.path.join(storage_dir, "gasto.db")
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            db_path = os.path.join(base_dir, "gasto.db")

        self.sqlite_db = SqliteDatabase(db_path, pragmas={"foreign_keys": 1})

        db.initialize(self.sqlite_db)

        self.sqlite_db.connect(reuse_if_open=True)
        self.criar_tabelas()

    def criar_tabelas(self):
        """Cria as tabelas no banco de dados baseadas nos modelos e aplica migrações seguras"""
        self.sqlite_db.create_tables(
            [Gasto, Configuracao, Pasta, Anotacao, ItemTarefa, Lembrete]
        )
        self._migrar_esquema()

    def _migrar_esquema(self):
        """Adiciona colunas novas em bancos SQLite já existentes sem perder dados"""
        cursor = self.sqlite_db.execute_sql("PRAGMA table_info(anotacao)")
        colunas_anotacao = {row[1] for row in cursor.fetchall()}
        if colunas_anotacao and "doc_spans" not in colunas_anotacao:
            self.sqlite_db.execute_sql(
                "ALTER TABLE anotacao ADD COLUMN doc_spans TEXT NOT NULL DEFAULT '[]'"
            )

        cursor_cfg = self.sqlite_db.execute_sql("PRAGMA table_info(configuracao)")
        colunas_cfg = {row[1] for row in cursor_cfg.fetchall()}
        if colunas_cfg and "tema" not in colunas_cfg:
            self.sqlite_db.execute_sql(
                "ALTER TABLE configuracao ADD COLUMN tema TEXT NOT NULL DEFAULT 'dark'"
            )

    # ========================
    # Gastos e Configurações
    # ========================

    def listar_gastos(self):
        """Retorna todos os gastos ordenados do mais recente para o mais antigo"""
        return list(Gasto.select().order_by(Gasto.data.desc(), Gasto.id.desc()))

    def inserir_gasto(self, gasto: Gasto):
        """Salva a instância de um gasto no banco de dados"""
        gasto.save()

    def excluir_gasto(self, id_gasto: int):
        """Exclui um gasto pelo seu ID"""
        Gasto.delete_by_id(id_gasto)

    def obter_configuracao(self):
        """Retorna a configuração do usuário ou cria um padrão se não existir"""
        config, _ = Configuracao.get_or_create(
            id=1,
            defaults={
                "salario": 0.0,
                "frequencia": 1,
                "periodo": "Mensal",
                "tema": "dark",
            },
        )
        return config

    def salvar_configuracao(self, config: Configuracao):
        """Atualiza a configuração salva"""
        config.save()

    # ========================
    # Pastas de Anotações
    # ========================

    def listar_pastas(self) -> list[Pasta]:
        """Retorna todas as pastas ordenadas por nome"""
        return list(Pasta.select().order_by(Pasta.nome.asc(), Pasta.id.asc()))

    def criar_pasta(self, nome: str, cor: str = "BLUE_400") -> Pasta:
        """Cria e retorna uma nova pasta"""
        return Pasta.create(nome=nome.strip(), cor=cor)

    def atualizar_pasta(self, id_pasta: int, nome: str, cor: str | None = None):
        """Renomeia e/ou altera a cor de uma pasta"""
        pasta = Pasta.get_or_none(Pasta.id == id_pasta)
        if pasta is not None:
            pasta.nome = nome.strip()
            if cor is not None:
                pasta.cor = cor
            pasta.save()

    def excluir_pasta(self, id_pasta: int):
        """Remove a pasta mantendo suas anotações como 'Sem pasta'"""
        Anotacao.update(pasta=None).where(Anotacao.pasta == id_pasta).execute()
        Pasta.delete_by_id(id_pasta)

    # ========================
    # Anotações (Tarefas e Documentos)
    # ========================

    def listar_anotacoes(self) -> list[Anotacao]:
        """Retorna todas as anotações ordenadas da mais recente atualizada para a mais antiga"""
        return list(
            Anotacao.select().order_by(Anotacao.atualizado_em.desc(), Anotacao.id.desc())
        )

    def obter_anotacao(self, id_anotacao: int) -> Anotacao | None:
        """Busca uma anotação pelo ID"""
        return Anotacao.get_or_none(Anotacao.id == id_anotacao)

    def criar_anotacao(
        self,
        titulo: str,
        tipo: str,
        pasta_id: int | None = None,
        conteudo: str = "",
    ) -> Anotacao:
        """Cria uma nova anotação ('tarefa' ou 'documento')"""
        agora = datetime.datetime.now()
        return Anotacao.create(
            titulo=titulo.strip(),
            tipo=tipo,
            conteudo=conteudo,
            pasta=pasta_id,
            criado_em=agora,
            atualizado_em=agora,
        )

    def salvar_anotacao(self, anotacao: Anotacao):
        """Atualiza uma anotação existente e renova o timestamp"""
        anotacao.atualizado_em = datetime.datetime.now()
        anotacao.save()

    def mover_anotacao_pasta(self, id_anotacao: int, pasta_id: int | None):
        """Move uma anotação para outra pasta (ou None para 'Sem pasta')"""
        Anotacao.update(
            pasta=pasta_id,
            atualizado_em=datetime.datetime.now(),
        ).where(Anotacao.id == id_anotacao).execute()

    def excluir_anotacao(self, id_anotacao: int):
        """Exclui uma anotação e todos os itens de tarefa vinculados"""
        ItemTarefa.delete().where(ItemTarefa.anotacao == id_anotacao).execute()
        Anotacao.delete_by_id(id_anotacao)

    # ========================
    # Itens de Tarefa (Checklist / To-Do)
    # ========================

    def listar_todos_itens_tarefa(self) -> list[ItemTarefa]:
        """Retorna todos os itens de tarefas ordenados"""
        return list(
            ItemTarefa.select().order_by(ItemTarefa.ordem.asc(), ItemTarefa.id.asc())
        )

    def listar_itens_tarefa(self, id_anotacao: int) -> list[ItemTarefa]:
        """Retorna os itens de uma anotação específica"""
        return list(
            ItemTarefa.select()
            .where(ItemTarefa.anotacao == id_anotacao)
            .order_by(ItemTarefa.ordem.asc(), ItemTarefa.id.asc())
        )

    def _tocar_anotacao(self, id_anotacao: int):
        Anotacao.update(atualizado_em=datetime.datetime.now()).where(
            Anotacao.id == id_anotacao
        ).execute()

    def adicionar_item_tarefa(self, id_anotacao: int, texto: str) -> ItemTarefa:
        """Adiciona um novo item à lista de tarefas da anotação"""
        existentes = self.listar_itens_tarefa(id_anotacao)
        proxima_ordem = (max((i.ordem for i in existentes), default=-1)) + 1
        item = ItemTarefa.create(
            anotacao=id_anotacao,
            texto=texto.strip(),
            concluida=False,
            ordem=proxima_ordem,
        )
        self._tocar_anotacao(id_anotacao)
        return item

    def alternar_item_tarefa(self, id_item: int, concluida: bool | None = None):
        """Marca ou desmarca o bloco de confirmação de término de uma tarefa"""
        item = ItemTarefa.get_or_none(ItemTarefa.id == id_item)
        if item is not None:
            item.concluida = (not item.concluida) if concluida is None else bool(concluida)
            item.save()
            self._tocar_anotacao(item.anotacao_id)

    def editar_item_tarefa(self, id_item: int, novo_texto: str):
        """Atualiza o texto de um item de tarefa"""
        item = ItemTarefa.get_or_none(ItemTarefa.id == id_item)
        if item is not None:
            item.texto = novo_texto.strip()
            item.save()
            self._tocar_anotacao(item.anotacao_id)

    def excluir_item_tarefa(self, id_item: int):
        """Exclui um item de tarefa"""
        item = ItemTarefa.get_or_none(ItemTarefa.id == id_item)
        if item is not None:
            anotacao_id = item.anotacao_id
            ItemTarefa.delete_by_id(id_item)
            self._tocar_anotacao(anotacao_id)

    def limpar_itens_concluidos(self, id_anotacao: int):
        """Remove todos os itens já concluídos de uma anotação de tarefas"""
        ItemTarefa.delete().where(
            (ItemTarefa.anotacao == id_anotacao) & (ItemTarefa.concluida == True)
        ).execute()
        self._tocar_anotacao(id_anotacao)

    # ========================
    # Agenda e Lembretes
    # ========================

    def listar_lembretes(self) -> list[Lembrete]:
        """Retorna todos os lembretes ordenados por data e horário"""
        return list(
            Lembrete.select().order_by(
                Lembrete.data_evento.asc(),
                Lembrete.hora_evento.asc(),
                Lembrete.id.asc(),
            )
        )

    def obter_lembrete(self, id_lembrete: int) -> Lembrete | None:
        return Lembrete.get_or_none(Lembrete.id == id_lembrete)

    def criar_lembrete(
        self,
        titulo: str,
        data_evento: datetime.date,
        hora_evento: str,
        antecedencia_minutos: int = 15,
        descricao: str = "",
    ) -> Lembrete:
        agora = datetime.datetime.now()
        temp = Lembrete(
            titulo=titulo.strip(),
            descricao=descricao.strip(),
            data_evento=data_evento,
            hora_evento=hora_evento,
            antecedencia_minutos=antecedencia_minutos,
        )
        dt_ev = temp.datetime_evento
        dt_av = temp.datetime_aviso_antecipado

        notif_exata = dt_ev <= agora
        notif_antec = (dt_av is None) or (dt_av <= agora)

        return Lembrete.create(
            titulo=titulo.strip(),
            descricao=descricao.strip(),
            data_evento=data_evento,
            hora_evento=hora_evento,
            antecedencia_minutos=antecedencia_minutos,
            notificado_antecedencia=notif_antec,
            notificado_hora_exata=notif_exata,
            concluido=False,
            criado_em=agora,
        )

    def salvar_lembrete(self, lembrete: Lembrete, recalcular_notificacoes: bool = True):
        if recalcular_notificacoes:
            agora = datetime.datetime.now()
            dt_ev = lembrete.datetime_evento
            dt_av = lembrete.datetime_aviso_antecipado
            lembrete.notificado_hora_exata = dt_ev <= agora
            lembrete.notificado_antecedencia = (dt_av is None) or (dt_av <= agora)
        lembrete.save()

    def alternar_conclusao_lembrete(
        self, id_lembrete: int, concluido: bool | None = None
    ):
        lembrete = Lembrete.get_or_none(Lembrete.id == id_lembrete)
        if lembrete is not None:
            lembrete.concluido = (
                (not lembrete.concluido) if concluido is None else bool(concluido)
            )
            lembrete.save()

    def marcar_lembrete_notificado(self, id_lembrete: int, tipo: str):
        if tipo == "antecedencia":
            Lembrete.update(notificado_antecedencia=True).where(
                Lembrete.id == id_lembrete
            ).execute()
        elif tipo == "exato":
            Lembrete.update(notificado_hora_exata=True).where(
                Lembrete.id == id_lembrete
            ).execute()

    def excluir_lembrete(self, id_lembrete: int):
        Lembrete.delete_by_id(id_lembrete)
