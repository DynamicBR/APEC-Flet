# Contexto do Projeto — APEC (`apec-flet`)

Guia técnico de referência para agentes de IA que forem manter, depurar ou expandir este repositório.

---

## 1. Identidade & Stack

- **Nome do produto:** `APEC` (*Aplicativo de Planejamento, Execução e Controle*)
- **Identificador Android (`pyproject.toml`):** `org = "br.com.dynamicbr"`, `product = "APEC"` → pacote `br.com.dynamicbr.apec`
- **Python:** `>=3.10` (gerenciado com `uv` e `.venv`)
- **Dependências principais (`pyproject.toml`):**
  - `flet>=1.1.4` (arquitetura declarativa `@ft.component` + `page.render_views`)
  - `flet-shadcn-ui>=1.1.4` (`ShadTheme`, componentes `shad.*`)
  - `flet-notifications>=1.1.4` (`Notifications`)
  - `peewee>=4.1.0` (ORM SQLite)
  - `pendulum>=3.2.0` (manipulação de datas/horas)
- **Dependências de desenvolvimento:** `flet-cli>=1.1.4`, `flet-desktop>=1.1.4`, `flet-web>=1.1.4`, `ruff>=0.15.20`

---

## 2. Mapa da Arquitetura por Camada

| Camada | Arquivos | Responsabilidade |
| :--- | :--- | :--- |
| **Entrypoint** | `src/main.py` | Inicializa `DatabaseManager`, `AppState`, `ReminderNotificationService`, `page.run_task` do loop de notificações e `page.render_views(AppRouter)`. |
| **Roteamento** | `src/router.py` | Configura `ft.Router` (`manage_views=True`) com árvore hierárquica sob `HubView` (`/`) e estado de *cold boot* (`exibir_splash`) para `SplashView`. |
| **Banco de Dados** | `src/database/database_manager.py` | Gerencia conexão SQLite (`gasto.db`), criação/migração de tabelas e resolução de caminho gravável via `os.getenv("FLET_APP_STORAGE_DATA")` no Android/iOS. |
| **Modelos (Peewee)** | `src/models/configuracao.py`, `gasto.py`, `pasta.py`, `anotacao.py`, `item_tarefa.py`, `lembrete.py` | `Configuracao` (salário, período, `tema`), `Gasto`, `Pasta` (1 nível), `Anotacao` (`doc_spans` JSON + `doc_align`), `ItemTarefa`, `Lembrete`. |
| **Estado Global** | `src/state/app_state.py` | Singleton/Observer reativo para orçamento, tema atual (`dark`/`light`) e sincronização entre views. |
| **ViewModels (MVVM)** | `src/viewmodels/home_viewmodel.py`, `estatisticas_viewmodel.py`, `notas_viewmodel.py`, `agenda_viewmodel.py` | Lógica de negócio, filtros, agregações e operações CRUD desacopladas das views. |
| **Serviços** | `src/services/notification_service.py` | `ReminderNotificationService`: verifica lembretes a cada 5s (`page.run_task`), dispara aviso antecipado (`15m`, `30m`, `1h`, `1d`) e na hora exata via `flet-notifications`, fallback `notify-send` (Linux) e `SnackBar`. |
| **Design System** | `src/theme/design_system.py` | Paletas Neo-Brutalistas `PALETA_DARK` (`#121317`) e `PALETA_LIGHT` (`#EAE5D7`), acentos Crimson (`#7A181B`), Plum (`#4B2040`), Forest Green (`#1F4F2D`), `envolver_shad_theme`, `barra_topo_brutal`, `botao_alternar_tema`, `sombra_brutal`, `borda_brutal`. |
| **Rich Text** | `src/utils/rich_text_utils.py` | Spans por seleção (tamanho, negrito, itálico, sublinhado), ajuste de offsets ao editar texto, `construir_text_spans` (com suporte a `TextAlign.JUSTIFY` e `text_color` do tema), e continuação/saída de listas ao pressionar `Enter`. |
| **Componentes** | `src/components/custom_navigation_bar.py` | Barra inferior customizada do módulo de gastos (`Gastos`, `Estatísticas`, `Ajustes`). |
| **Views** | `src/views/*.py` | `splash_view.py`, `hub_view.py`, `welcome_view.py`, `home_view.py`, `add_expense_view.py`, `stats_view.py`, `settings_view.py`, `notes_view.py`, `task_note_view.py`, `document_note_view.py`, `agenda_view.py`. |
| **Assets** | `src/assets/*.png` | `icon.png`, `splash.png`, `splash_android.png`, `logo_apec.png`, `logo_emblema.png` (todos PNG com fundo transparente). |

---

## 3. Contrato de Navegação & Botão Voltar (Android)

1. **`src/router.py` deve manter rotas aninhadas (`children=[...]`) sob `/` (`HubView`)** com `manage_views=True`:
   - Nunca achatar todas as rotas no nível raiz. Se `len(page.views) == 1`, pressionar o botão nativo **Voltar** (triângulo) no Android fecha o aplicativo em vez de executar *pop* da view (`on_view_pop`).
   - Árvore atual: `/` -> `/welcome`, `/expenses` (`add`, `stats`, `settings`), `/notes` (`task/:note_id`, `doc/:note_id`), `/agenda`.
2. **`SplashView` não é rota:** é controlada por estado local de *cold boot* (`exibir_splash`) no componente raiz para não interferir na pilha de navegação nem reaparecer ao voltar para `/`.
3. **Auto-save em unmount nos editores:** `task_note_view.py` e `document_note_view.py` salvam alterações no cleanup do `ft.use_effect`, garantindo que nada se perca caso o usuário saia pelo botão nativo **Voltar** do Android.

---

## 4. Regras Críticas e Armadilhas do Flet `1.1.4`

Estas restrições foram encontradas e validadas diretamente neste projeto — **não as viole**:

1. **Controles congelados (`RuntimeError: Frozen controls cannot be updated`):**
   - Em componentes `@ft.component` / `page.render_views`, **nunca** atribua `page.bgcolor = ...` imperativamente após renderizar (isso altera `self.__root_view().bgcolor` em uma `View` congelada).
   - Defina `bgcolor=pal.bg` declarativamente em **cada** `ft.View`.
2. **`shad.Switch` em modo `@ft.component`:**
   - `e.control` chega congelado no evento `on_change`; leia sempre o novo booleano em **`e.data`**.
3. **Enums com underscore no Flet `1.1.4`:**
   - Use `ft.Colors.WHITE_70` e `ft.Colors.WHITE_54` (não `WHITE70` / `WHITE54`).
   - Use `ft.BoxFit.CONTAIN` (não `ft.ImageFit`).
4. **Bordas de `TextField`:**
   - Use `ft.NoInputBorder()` (não `ft.InputBorder.NONE`).
   - Use `ft.OutlineInputBorder(border_radius=..., side=ft.BorderSide(...))` (não `border_side=`).
5. **Foco assíncrono:**
   - `TextField.focus()` é `async def`; sempre use `await` dentro de um handler `async def` (nunca em `lambda` síncrona).
6. **Barra de navegação + FAB em `/expenses`:**
   - `ft.View.navigation_bar` aceita apenas `NavigationBar | CupertinoNavigationBar | None`. Por isso `CustomNavigationBar` fica no `Column` principal e o botão verde `+` fica dentro de um `ft.Stack` **acima** da `CustomNavigationBar` para não sobrepor a aba *Ajustes*.
7. **`ServiceRegistry` e `flet-notifications`:**
   - `ServiceRegistry.unregister_services()` remove serviços quando `sys.getrefcount(service) <= 4`.
   - `ReminderNotificationService` mantém `self._ftn_keepalive = (self._ftn_service,)` para impedir que `flet_notifications.Notifications` seja desregistrado silenciosamente.
8. **Rich Text com temas (`src/utils/rich_text_utils.py`):**
   - `construir_text_spans` recebe `text_color` dinâmico da paleta ativa para manter contraste correto em Light e Dark.
   - Spans são persistidos como JSON em `Anotacao.doc_spans` e o alinhamento em `Anotacao.doc_align`.
9. **SQLite no Android:**
   - O diretório do pacote no Android é somente leitura; `DatabaseManager` prioriza `os.getenv("FLET_APP_STORAGE_DATA")` para gravar `gasto.db`.
10. **Testes e Builds Android:**
    - `flet-shadcn-ui` (`ShadTheme`) **não** está presente no app genérico "Flet" da Play Store; rodar `flet run --android` exibirá `Unknown control: ShadTheme`. Valide no celular compilando o APK (`uv run flet build apk`).
    - Para assinar `.aab`/`.apk`, use sempre o caminho absoluto `"$PWD/upload-keystore.jks"` (caminhos relativos resolvem dentro de `build/flutter/android/app/`) e senhas entre aspas simples `'...'` no Bash para evitar expansão de `$` ou `!`.
    - Caso `flet-ads` (Google AdMob) volte a ser instalado no futuro, é **obrigatório** adicionar `[tool.flet.android.meta_data]` com `"com.google.android.gms.ads.APPLICATION_ID"` no `pyproject.toml`, senão `MobileAdsInitProvider` derruba o APK imediatamente ao abrir.
    - Nunca commitar `*.jks`, `*.keystore` ou `key.properties` (já listados no `.gitignore`).

---

## 5. Comandos Padrão

```bash
uv sync                  # Instalar/sincronizar dependências
uv run flet run          # Executar no desktop
uv run flet run --web    # Executar no navegador
uv run ruff check src    # Checar lint e estilo
uv run flet build apk    # Gerar APK Android
uv run flet build aab    # Gerar App Bundle para Play Store (com flags de assinatura)
```
