# APEC — Aplicativo de Planejamento, Execução e Controle

Aplicativo multiplataforma (Desktop, Web e Android) desenvolvido em **Python** com **Flet `1.1.4`** (`@ft.component` / `page.render_views`), **`flet-shadcn-ui`** (`ShadTheme`), **`flet-notifications`**, **Peewee ORM + SQLite** e **Pendulum**, com identidade visual **Neo-Brutalista** e alternância entre temas **Light (`#EAE5D7`)** e **Dark (`#121317`)** persistida localmente.

---

## Stack Tecnológica

- **Linguagem:** Python `>=3.10`
- **Gerenciador de pacotes:** `uv`
- **Interface & UI:** `flet>=1.1.4`, `flet-shadcn-ui>=1.1.4`
- **Notificações locais:** `flet-notifications>=1.1.4` (com fallback `notify-send` no Linux e `SnackBar` in-app)
- **Persistência:** `peewee>=4.1.0` com SQLite (`gasto.db`)
- **Datas e horários:** `pendulum>=3.2.0`
- **Linting & Build:** `ruff>=0.15.20`, `flet-cli>=1.1.4`, `flet-desktop>=1.1.4`, `flet-web>=1.1.4`

---

## Funcionalidades

### 1. Splash & Hub Principal (`/`)
- **Tela de abertura animada (`SplashView`):** exibida apenas no *cold boot* com a marca APEC.
- **Hub Central (`HubView`):** apresenta resumo ao vivo de **saldo financeiro**, **anotações e tarefas pendentes** e **lembretes agendados**, além de botão rápido para alternar entre os modos **Light** e **Dark**.

### 2. Controle de Gastos (`/expenses`)
- **Painel Principal (`/expenses`):** acompanhamento do saldo em tempo real, lista de gastos recentes e botão flutuante (`+`) posicionado em `ft.Stack` acima da barra de navegação.
- **Registro de Despesas (`/expenses/add`):** adição rápida de gastos com valor, descrição e categoria.
- **Estatísticas (`/expenses/stats`):** total gasto no período, breakdown por categoria e maiores gastos com filtro de período.
- **Configurações (`/expenses/settings`):** definição de salário/orçamento, período do orçamento e preferência de tema.
- **Onboarding Inicial (`/welcome`):** configuração inicial guiada para novos usuários.

### 3. Anotações & Tarefas (`/notes`)
- **Organização e Filtros (`/notes`):** pastas de 1 nível (`Todas`, `Sem pasta` e pastas personalizadas), busca textual, filtro segmentado (`Todos` / `Tarefas` / `Documentos`) e ações em formato lista vertical (*FlatList*).
- **Checklists To-Do (`/notes/task/:note_id`):** lista de tarefas com confirmação de conclusão, barra de progresso e salvamento automático ao sair (*unmount*).
- **Editor de Documentos (`/notes/doc/:note_id`):** editor estilo Word com formatação por trecho selecionado (tamanho da fonte, negrito, itálico, sublinhado), alinhamento (incluindo **Justificado**), continuação automática de listas ao pressionar `Enter`, prévia formatada em tempo real, modo leitura e salvamento automático ao sair (*unmount*).

### 4. Agenda & Lembretes (`/agenda`)
- **Calendário Interativo:** grade mensal completa (`Dom` a `Sáb`) com destaque para o dia selecionado.
- **Agendamento & Notificações:** seleção de horário em formato 24h (`TimePicker` + entrada `HH:MM`) e antecedência configurável (**15 minutos**, **30 minutos**, **1 hora** ou **1 dia** antes), além de disparo na hora exata via `flet-notifications`, fallback `notify-send` no Linux e `SnackBar` in-app.

---

## Arquitetura

O projeto segue o padrão **MVVM** combinado com:
- **Estado Global Reativo (`AppState`):** Singleton/Observer que centraliza tema ativo, estado do orçamento e notificações de mudança para as views.
- **Banco SQLite Local (`DatabaseManager`):** utiliza `os.getenv("FLET_APP_STORAGE_DATA")` no Android/iOS (onde o diretório do pacote é somente leitura) com fallback para `./gasto.db` no desktop.
- **Roteamento Hierárquico (`src/router.py`):** baseado em `ft.Router` com `manage_views=True` e rotas aninhadas em `children=[...]` sob `/`, garantindo que o botão nativo **Voltar** do Android execute *pop* na pilha de views em vez de fechar o aplicativo.

### Estrutura de Diretórios (`src/`)

```text
src/
├── main.py                              # Ponto de entrada e inicialização da página/serviços
├── router.py                            # Árvore de rotas hierárquicas e controle de splash
├── assets/
│   ├── icon.png                         # Ícone do app
│   ├── logo_apec.png                    # Logo principal APEC (transparente)
│   ├── logo_emblema.png                 # Emblema APEC (transparente)
│   ├── splash.png                       # Splash padrão
│   └── splash_android.png               # Splash Android
├── components/
│   └── custom_navigation_bar.py         # Barra de navegação inferior neo-brutalista
├── database/
│   └── database_manager.py              # Conexão Peewee/SQLite e migrações/tabelas
├── models/
│   ├── __init__.py
│   ├── anotacao.py                      # Modelo de anotação/documento (doc_spans JSON, doc_align)
│   ├── configuracao.py                  # Salário, período e tema (light/dark)
│   ├── gasto.py                         # Registro de despesas
│   ├── item_tarefa.py                   # Itens de checklist To-Do
│   ├── lembrete.py                      # Lembretes da agenda
│   └── pasta.py                         # Pastas de 1 nível para anotações
├── services/
│   └── notification_service.py          # ReminderNotificationService (polling + flet-notifications)
├── state/
│   └── app_state.py                     # Singleton/Observer de estado compartilhado
├── theme/
│   └── design_system.py                 # Paletas Dark/Light, ShadTheme, sombras e bordas brutais
├── utils/
│   └── rich_text_utils.py               # Spans por seleção, TextSpan builder e listas no Enter
├── viewmodels/
│   ├── agenda_viewmodel.py              # Regras de calendário e lembretes
│   ├── estatisticas_viewmodel.py        # Agregações e filtros de despesas
│   ├── home_viewmodel.py                # Regras do módulo de gastos
│   └── notas_viewmodel.py               # Regras de pastas, tarefas e documentos
└── views/
    ├── add_expense_view.py              # Adicionar gasto
    ├── agenda_view.py                   # Calendário e lembretes
    ├── document_note_view.py            # Editor de documentos estilo Word
    ├── home_view.py                     # Tela inicial de controle de gastos
    ├── hub_view.py                      # Hub principal de seleção de módulos
    ├── notes_view.py                    # Listagem de pastas, tarefas e documentos
    ├── settings_view.py                 # Configurações e alternância de tema
    ├── splash_view.py                   # Tela splash animada (cold boot)
    ├── stats_view.py                    # Estatísticas financeiras
    ├── task_note_view.py                # Checklist de tarefas
    └── welcome_view.py                  # Onboarding inicial
```

### Hierarquia de Rotas

```text
/                                        # HubView (com SplashView no cold boot)
├── /welcome                             # WelcomeView (onboarding)
├── /expenses                            # HomeView (Controle de Gastos)
│   ├── /expenses/add                    # AddExpenseView
│   ├── /expenses/stats                  # StatsView
│   └── /expenses/settings               # SettingsView
├── /notes                               # NotesView (Anotações & Tarefas)
│   ├── /notes/task/:note_id             # TaskNoteView
│   └── /notes/doc/:note_id              # DocumentNoteView
└── /agenda                              # AgendaView (Agenda & Lembretes)
```

### Diagramas UML do Projeto

Os diagramas atualizados da arquitetura encontram-se na raiz do repositório:

- **[Diagrama de Componentes](./Diagrama_Componentes.png):** visão em camadas (`main.py` / `router.py`, Views por módulo, Design System & Utilitários UI, ViewModels & `ReminderNotificationService`, `AppState` e `DatabaseManager` / SQLite).
- **[Diagrama de Classes](./Diagrama_Classes.png):** modelagem completa dos 4 `ViewModels`, `ReminderNotificationService`, `AppState` (Singleton/Observer), `DatabaseManager` e das 6 entidades Peewee (`Configuracao`, `Gasto`, `Pasta`, `Anotacao`, `ItemTarefa`, `Lembrete`).
- **[Diagrama de Atividade](./Diagrama_Atividade.png):** fluxo de inicialização, *cold boot* (`SplashView`), roteamento hierárquico (`HubView` + pilha `Navigator` Android) e ciclo reativo.
- **[Diagrama de Sequência](./Diagrama_Sequencia.png):** fluxo reativo de persistência/Observer (`@ft.component` + `AppState` + SQLite) e agendamento/monitoramento assíncrono de notificações da Agenda.

---

## Como Executar e Fazer Build

### Instalar dependências

```bash
uv sync
```

### Executar em desenvolvimento

```bash
# Desktop
uv run flet run

# Web
uv run flet run --web
```

### Verificação de código (Lint)

```bash
uv run ruff check src
```

### Build para Android

```bash
# APK de teste / instalação direta
uv run flet build apk
```

### Build AAB assinado para Google Play Store

> **Importante:** informe o caminho absoluto para o keystore (`"$PWD/upload-keystore.jks"`), pois caminhos relativos são resolvidos a partir de `build/flutter/android/app/`, e envolva senhas com aspas simples (`'...'`) no Bash para evitar expansão de caracteres como `$` ou `!`.

```bash
uv run flet build aab \
  --android-signing-key-store "$PWD/upload-keystore.jks" \
  --android-signing-key-alias apec-key \
  --android-signing-key-store-password 'SUA_SENHA_STORE' \
  --android-signing-key-password 'SUA_SENHA_KEY'
```
