# Codex Python workflow template

Plantilla progresiva para proyectos Python trabajados con Codex. El núcleo es vanilla:
instrucciones breves, un revisor, herramientas Python deterministas y CI. Los registros
persistentes y el guardrail estricto se activan solo cuando el proyecto o la tarea los
justifican.

## Puesta en marcha

1. Instala `uv` y ejecuta `uv sync`.
2. Instala los hooks con `uv run pre-commit install`.
3. Revisa `.codex/`, `.agents/skills/` y cualquier MCP antes de marcar el repositorio
   como confiable.
4. Si usas Context7, guarda su credencial fuera del repositorio; nunca la añadas a
   `.codex/config.toml` ni a un archivo de tarea.
5. Sustituye `codex_harness` por el nombre real del paquete cuando uses esta plantilla
   para un proyecto nuevo.

## Flujo

Las tareas pequeñas y normales permanecen en el agente principal. Cuando el trabajo
necesita estado durable, revisión independiente o una implementación delegada:

```text
principal -> explorer? -> plan -> worker? -> reviewer -> quality-gate -> cierre
```

- `$task-workflow` mantiene estado en `tasks/active/` solo para trabajo multi-sesión,
  arquitectura o contratos públicos, migraciones, seguridad, auditoría o handoffs que
  deban sobrevivir a la conversación.
- El `explorer` integrado inspecciona código y documentación cuando esa investigación
  añadiría ruido al hilo principal.
- El agente principal decide requisitos, arquitectura y plan.
- El `worker` integrado puede implementar un alcance cerrado; no es obligatorio.
- `reviewer` analiza el diff sin modificarlo.
- `$quality-gate` ejecuta las comprobaciones finales.
- `$architecture-decision` compara estructuras y documenta decisiones arquitectónicas
  materiales sin imponer Hexagonal o DDD por defecto.

No se permiten escritores concurrentes en el mismo checkout. Si un trabajo necesita
paralelismo de implementación, usa worktrees explícitos y revisados.

## Directorios de Codex

| Ruta | Responsabilidad |
|---|---|
| `AGENTS.md` | Normas duraderas específicas del repositorio |
| `.codex/config.toml` | Sandbox y aprobaciones del proyecto |
| `.codex/agents/` | Solo roles especializados que añaden valor recurrente |
| `.agents/skills/` | Workflows reutilizables descubiertos por Codex |
| `tasks/active/` | Estado operativo local, ignorado por Git |
| `tasks/records/` | Historial seleccionado y saneado |
| `docs/adr/` | Decisiones arquitectónicas duraderas |
| `profiles/strict_safety/` | Hook destructivo opcional para repositorios sensibles |

## Arquitectura Python

Invoca `$architecture-decision` al crear o reorganizar límites de módulos, separar
modelos de dominio y persistencia, introducir repositorios como puertos o valorar una
separación en servicios. La skill parte de módulos cohesivos y monolito modular por
feature; añade puertos y adaptadores únicamente alrededor de fronteras externas reales.

Tener `src/`, modelos de datos y clases `Repository` no convierte por sí solo el sistema
en Hexagonal. Para hablar de Hexagonal, el núcleo debe controlar sus contratos, no
depender de ORM, frameworks o SDKs concretos, y los adaptadores deben depender del núcleo.
No copies el árbol de ejemplo como scaffold: crea carpetas cuando exista comportamiento
que ubicar en ellas.

## Comandos canónicos

Durante el desarrollo:

```bash
uv run ruff format .
uv run ruff check --fix .
uv run pytest
```

Antes de cerrar una tarea:

```bash
uv lock --check
uv run --frozen pre-commit run --all-files
uv run --frozen mypy
uv run --frozen pytest
```

La CI reproduce estas comprobaciones en un checkout efímero y nunca publica correcciones.

## Aplicación o librería

El baseline asume una aplicación en Python 3.12 y ejecuta CI en esa versión. Para una
librería publicada, declara explícitamente las versiones soportadas y sustituye el único
job por una matriz que pruebe como mínimo la versión mínima y la más reciente soportada.
No anuncies compatibilidad que CI no verifique.

## Seguridad progresiva

El baseline usa instrucciones, sandbox y aprobaciones. Los repositorios con bases de
datos, infraestructura o acceso a producción pueden activar
[`profiles/strict_safety/`](profiles/strict_safety/README.md), que incorpora el hook
destructivo y sus tests. El hook sigue siendo una defensa adicional, no una frontera de
seguridad.

Configura manualmente en GitHub la rama `main` como protegida, exige el job `quality`
y deshabilita force-push y eliminación. Activa también secret scanning cuando esté
disponible. Usa roles de base de datos de solo lectura y mantén credenciales fuera del
repositorio.

Las skills externas se versionan y revisan como código. No deben recuperar instrucciones
remotas en tiempo de ejecución. Los MCP y sus credenciales pertenecen a la configuración
del usuario, no a esta plantilla.
