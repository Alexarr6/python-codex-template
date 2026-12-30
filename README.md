# Codex Python workflow template

Plantilla progresiva para proyectos Python trabajados con Codex. El núcleo es vanilla:
instrucciones breves, un revisor, herramientas Python deterministas y CI. Los registros
persistentes y el guardrail estricto se activan solo cuando el proyecto o la tarea los
justifican.

## Qué copiar

| Situación | Opción |
| --- | --- |
| Proyecto Python nuevo | Usa el repositorio completo y sigue la puesta en marcha. |
| Proyecto existente con sus propias herramientas | Exporta las instrucciones, el revisor y las cuatro skills del núcleo. |
| Proyecto con interfaz web | Añade `--frontend` para diseño y revisión de accesibilidad. |
| Consultas de bibliotecas mediante MCP | Añade `--context7` para llevarte el ejemplo de configuración inactivo. |

## Exportar a otro proyecto

Desde la raíz de esta plantilla, con Python 3.12 y sin instalar dependencias, revisa
la vista previa. Repite el comando con `--apply` para crear los ficheros que faltan.

```bash
python3 tools/export_codex.py ../mi-proyecto
python3 tools/export_codex.py ../mi-proyecto --apply
```

Puedes combinar las opciones. Por ejemplo, para un proyecto con interfaz web y el
ejemplo de Context7:

```bash
python3 tools/export_codex.py ../mi-proyecto --frontend --context7
python3 tools/export_codex.py ../mi-proyecto --frontend --context7 --apply
```

- El núcleo incluye `AGENTS.md`, `reviewer`, las skills de tareas, arquitectura,
  documentación y verificación, y la estructura de tareas con su propio `.gitignore`.
  La exportación usa una lista explícita de archivos. Deja fuera el paquete de ejemplo,
  dependencias, CI, hooks, historial de tareas, credenciales y `.codex/config.toml`.
- Si ya hay un `AGENTS.md`, se conserva. Integra a mano las reglas que necesites,
  en especial el flujo de revisión y las comprobaciones del proyecto. Los ficheros
  idénticos se omiten. Si otro fichero difiere, la comprobación previa detiene
  la copia. Para comparar versiones, exporta a una carpeta nueva y revisa el diff.
- Usa un destino de confianza, fuera de la plantilla y sin escritores simultáneos.
  Se rechazan la raíz de tu carpeta personal y los perfiles de Context7 modificados.
  Revisa siempre los archivos de origen antes de compartirlos.
  Los ficheros se crean en modo exclusivo. Un error de escritura puede dejar una
  copia parcial. Revisa el resultado y repite el comando tras corregir la causa.
- Comprueba `git status --short` en el destino y abre una sesión nueva de Codex en
  su raíz. Verifica que reconoce las skills y aplica los comandos de ese proyecto.
  La exportación no configura un remoto ni modifica tus preferencias globales.

## Puesta en marcha de la plantilla completa

1. Instala `uv` y ejecuta `uv sync`.
2. Instala los hooks con `uv run pre-commit install`.
3. Revisa `.codex/`, `.agents/skills/` y cualquier MCP antes de marcar el repositorio
   como confiable.
4. Si usas [Context7](profiles/context7/README.md), configura la conexión a nivel
   de usuario. La plantilla y la CI funcionan sin ella.
5. Cambia `codex-harness` en los metadatos de `pyproject.toml` y `codex_harness`
   en la carpeta de `src/`, la ruta del wheel y `tests/test_package.py`.
   Actualiza el bloqueo con `uv lock`, sincroniza el entorno y verifica el nuevo nombre.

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
- `reviewer` recibe instrucciones para revisar sin editar. Los [subagentes de
  Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) heredan los
  permisos de la sesión principal. Para imponer solo lectura, selecciona ese modo
  en la sesión que realiza la revisión.
- `$library-docs` contrasta las APIs con las versiones instaladas y las fuentes
  oficiales. Puede consultar Context7 sin compartir código ni datos del proyecto.
- `$quality-gate` ejecuta las comprobaciones finales y vuelve a revisar el diff
  después de los hooks que pueden modificar archivos.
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
| `profiles/context7/` | Ejemplo opcional de MCP remoto con credencial por entorno |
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
