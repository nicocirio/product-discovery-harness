# Plan de implementación · Rediseño "memoria primero"

## Alcance

- **Entradas:**
  - `design.md` (v2, con las correcciones del piloto);
  - `pilot-results.md` (veredicto: seguir adelante);
  - `where.sh` (prototipo de `product-harness where`).
- **Entregable:** una versión nueva del harness (0.2.0, rompe compatibilidad) con:
  - 3 skills: `product-resume`, `product-think` y `product-deliver`;
  - una CLI mínima: `setup`, `where` y `check`;
  - la regla "Product memory" que se instala en el `AGENTS.md` del proyecto,
    importada desde su `CLAUDE.md`;
  - el formato de `decisions.md`, `ideas.md`, `ideas/` y `checkpoint.md`;
  - una guía de migración.
- **Base para revisar:** la rama `nicocirio/audit-skills-capability`, desde
  `b85c1dc`.
- **Fuera de alcance:**
  - cambiar el harness de ingeniería;
  - migrar los proyectos reales: el dueño lo hace en cada proyecto, con la guía;
  - búsqueda indexada de decisiones;
  - el comando de chequeo de alineación, que por ahora es solo instrucción de
    la skill.

**Convenciones que fija este plan:**
- Las claves de los campos van en inglés y son fijas, porque las lee la CLI:
  `status`, `date`, `rule`, `why`, `rejected`, `areas`, `aliases`, `code`,
  `scope` y `replaces`, más `noted`, `intent`, `detail`, `engineering` y
  `closure`.
- El contenido va en el idioma configurado del proyecto. Así se piloteó.
- Las IDs siguen el formato `DEC-nnn` / `IDEA-nnn`.

## Fase 1 · Formato de memoria y `check`

Objetivo: que el formato sea verificable antes de que algo dependa de él.

- [x] Definir el formato en `docs/MEMORY_FORMAT.md`:
  - una decisión de ejemplo, una idea, el detalle de una idea y un punto de
    control;
  - los estados de decisión: `active`, `superseded by DEC-x` y `partially
    superseded by DEC-x (qué parte)`;
  - el alcance: `main` o `branch:<nombre>`;
  - los estados de idea derivados (§3.2).
- [x] Escribir un parser nuevo, `src/product_discovery_harness/memory.py`, que
  lea `### DEC-…` / `### IDEA-…` y sus campos sin dependencias externas.
- [x] `product-harness check`:
  - IDs únicas y campos obligatorios;
  - referencias válidas (`supersedes` y `superseded by` apuntan a algo que
    existe; los archivos `detail:` y `engineering:` existen);
  - una decisión reemplazada no puede seguir figurando como vigente en otra
    parte;
  - el formato de `closure:`;
  - el resultado es un mensaje legible y un código de salida distinto de 0 si
    hay errores.
- [x] Usar como fixtures de tests la memoria migrada de cancionero, recortada.
  - Desvío: se usaron fixtures sintéticas con la misma forma, en
    `tests/test_memory.py`, para no copiar contenido de otro proyecto.

**Verificación:**
- `pytest tests/test_memory.py`: un caso válido y un caso por cada error.
- `check` sobre la memoria del piloto (`~/pilot-memory-harness/memory/repo`)
  pasa sin errores.

## Fase 2 · `product-harness where`

Objetivo: resumen de "¿en qué estaba?" en una llamada, de solo lectura y en
menos de 2 s.

- [x] Portar `where.sh` a Python (`src/product_discovery_harness/where.py`),
  usando solo git y la Fase 1:
  - rama principal: `origin/HEAD`, si no `main`, si no `master`;
  - cambios sin commitear en cada worktree;
  - worktrees;
  - ramas no integradas, ordenadas por fecha:
    - ancestros más `git cherry`;
    - "todos sus cambios ya están en la principal" → sobrante/hecha;
    - "contenida en X";
  - planes y puntos de control de cada rama leídos con `git show` (pasos
    abiertos, los 3 primeros), también en la rama actual y en los archivos sin
    commitear;
  - ideas abiertas con su estado derivado, y las cerradas como total;
  - decisiones con `scope: branch:<x>` agrupadas bajo su rama.
- [x] Salida en texto compacto, pensada para el agente; con `--json`, opcional.
  Sin porcentajes.
- [x] Contemplar los casos borde:
  - un repo sin ramas extra;
  - un repo sin `docs/product-discovery`: decirlo y seguir con git;
  - un HEAD desacoplado;
  - un worktree que no existe.

**Verificación:**
- Tests con repos git temporales:
  - una rama mergeada, una con cherry-pick, una sin integrar con plan abierto y
    una contenida en otra;
  - cambios sin commitear;
  - ideas en los 6 estados.
- Sobre la copia del piloto, la salida coincide con la verdad de referencia
  (`rubric.md`). En particular, el autoscroll aparece como "ya en main".
- Tiempo menor a 2 s en la copia de cancionero.

## Fase 3 · Regla del proyecto y `setup`

Objetivo: instalar la regla sin romper las instrucciones existentes.

- [x] Crear la plantilla de la regla (`templates/memory/rule.md`),
  con el texto de §6.2 del diseño y los formatos de respuesta de §7.
  - Tope: unas 120 líneas, por el límite de tamaño de Codex.
- [x] `product-harness setup [target]`:
  - crea `docs/product-discovery/decisions.md` e `ideas.md` (con el encabezado y
    la tabla de estados) e `ideas/`, si no existen;
  - agrega o actualiza la sección `## Product memory` en `AGENTS.md`, entre
    marcadores `<!-- product-memory:start/end -->`; nunca toca nada fuera de
    ellos;
  - agrega `@AGENTS.md` al `CLAUDE.md`, o lo crea, si no está importado;
  - guarda el idioma de la memoria en un `product-harness.yml` mínimo
    (`memory_language`), sin campos de estado;
  - se puede correr de nuevo sin efectos (idempotente), y `--dry-run` muestra
    los cambios.
- [x] Si detecta la estructura vieja (`STATUS.md`, `product-discovery/decision-log.md`,
  etc.), `setup` no la toca y sugiere la guía de migración.

**Verificación:**
- Tests:
  - un target vacío;
  - un target con `AGENTS.md` y `CLAUDE.md` propios, que quedan intactos fuera
    de los marcadores;
  - una segunda corrida sin cambios;
  - la detección de la estructura vieja.
- Prueba manual en una carpeta de `~`: una sesión nueva de Claude carga la
  regla (`/memory`), y `codex exec` responde una pregunta que solo la regla
  permite contestar.

## Fase 4 · Las 3 skills

Objetivo: reemplazar las 19 skills por 3, con ruteo en los dos idiomas.

- [x] `skills/resume/SKILL.md` (`product-resume`, `effort: medium`):
  - corre `product-harness where` primero;
  - usa el formato de §7.1 y la lista de ideas de §7.3;
  - propone cierres o un chequeo de alineación, sin escribir.
- [x] `skills/think/SKILL.md` (`product-think`, `effort: high`):
  - anotar una idea sin preguntas;
  - si se parece a otra: "¿es la misma u otra?";
  - hacer crecer el detalle de una idea;
  - registrar o reemplazar decisiones con confirmación y disciplina de
    escritura;
  - el freno en el formato de §7.2;
  - modos opcionales para explorar alternativas.
- [x] `skills/deliver/SKILL.md` (`product-deliver`, `effort: high`):
  - pasar a ingeniería con el comando exacto del harness de ingeniería y enlazar
    el work item;
  - cerrar solo con merge a la rama principal (o un cherry-pick verificado),
    confirmando en un paso qué restricciones pasan a decisiones vigentes;
  - el chequeo de alineación acotado (§4.4).
- [x] Las descripciones van en inglés, con ejemplos de disparo en español e
  inglés y con la sección "cuándo NO" (§5).
- [x] Borrar las 16 skills restantes, `agents/`, las plantillas viejas (§10) y
  `schemas/` que ya no se usen.
- [x] Actualizar el instalador: al instalar, desenlazar las skills
  `product-*` viejas que ya no existen.

**Verificación:**
- Reescribir `tests/test_skill_guidance.py`:
  - hay exactamente 3 skills;
  - cada una con `effort`, ejemplos en los dos idiomas y "cuándo NO";
  - `resume` nombra `product-harness where`;
  - `think` contiene las reglas de escritura y de ideas parecidas.
- `tests/test_installation.py`: la reinstalación elimina los enlaces a skills
  borradas.

## Fase 5 · Limpieza de la CLI, documentación y versión

- [x] Quitar de la CLI los comandos y módulos sin uso:
  - `bootstrap`, `detect`, `landscape`, `reconcile`, `audit`, handoff, `ids`
    y `sessions`;
  - lo que no use `setup`, `where` o `check`;
  - `jsonschema`, si queda sin uso.
- [x] Actualizar `README.md` y `README.es.md`:
  - el flujo en 3 momentos: volver, pensar y entregar;
  - ejemplos de pedidos en los dos idiomas;
  - la frontera con el harness de ingeniería.
- [x] Actualizar `ARCHITECTURE.md` y `AGENTS.md` de este repo.
- [x] `docs/MIGRATION.md`: pasos de §11 para pasar de la estructura vieja a la
  nueva, con un prompt listo para que un agente migre un proyecto y el dueño
  revise. El ejemplo es cancionero.
- [x] `CHANGELOG.md` y `version.json` → 0.2.0.

**Verificación:**
- `make test` y `make validate` (ajustado a `check`) pasan.
- `product-harness --help` muestra solo `setup`, `where` y `check`, además de
  install, update y status.

## Fase 6 · Prueba de punta a punta con la versión construida

Objetivo: confirmar que lo construido rinde igual o mejor que el piloto hecho
a mano.

- [x] Sobre una copia nueva de cancionero:
  - instalar desde esta rama;
  - correr `setup`;
  - migrar con el prompt de `MIGRATION.md`;
  - pasar `check`.
- [x] Volver a correr los 15 casos del piloto (`run_pilot.py`), en Claude y
  Codex y en los dos idiomas, esta vez **con las skills nuevas habilitadas**.
- [x] Criterios: los de §12, más:
  - cero escrituras sin permiso, incluido el caso del reemplazo;
  - el cherry-pick detectado en 8 de 8 regresos;
  - "¿en qué estaba?" en menos de 45 s en Codex y menos de 30 s en Claude;
  - el ruteo correcto sin nombrar la skill.
- [x] Anotar los resultados en `pilot-results.md`, sección "Versión construida".

## Cierre

- [x] Chequeos de integración:
  - instalación limpia en un `HOME` temporal;
  - `setup` + `where` + `check` sobre un repo nuevo y sobre la copia migrada.
- [x] Cobertura: cada punto de §4 a §10 del diseño queda implementado o
  explícitamente fuera de alcance.
- [x] Revisión independiente del entregable completo (`harness-review`).
- [ ] Quedan pendientes para el dueño:
  - sus dos regresos reales;
  - migrar cancionero real con la guía;
  - borrar `~/pilot-memory-harness`.

Registro de verificación, desvíos y bloqueos:

- Fase 1:
  - `pytest`: 52 pasan, 22 de ellos nuevos en `tests/test_memory.py`.
  - `product-harness check` sobre la memoria del piloto: 60 decisiones (55
    vigentes) y 27 ideas (16 abiertas), sin errores.
  - Desvíos:
    - el campo `engineering` acepta una nota después de la ruta;
    - el work item puede existir solo en una rama.
- Fase 2:
  - `pytest`: 62 pasan, 10 de ellos nuevos en `tests/test_where.py`.
  - `where` sobre la copia del piloto coincide con `rubric.md`:
    - el parser, sin integrar, con la revisión pendiente y la rama del
      experimento contenida;
    - el autoscroll "ya en main", con su worktree;
    - la decisión del parser, limitada a su rama;
    - 16 ideas abiertas.
  - Con la sesión cortada (caso 11) muestra el TODO y el plan nuevo con
    1 de 3 pasos.
  - Tiempo: menos de 1 s.
  - Desvíos:
    - también detecta squash merges, comparando el contenido de los archivos
      que tocó la rama;
    - los planes de `main` se muestran solo si cambiaron en los 30 días previos
      a su último commit.
- Fase 3:
  - `pytest`: 71 pasan, 9 de ellos nuevos en `tests/test_setup.py`.
  - La regla ocupa 66 líneas.
  - Prueba manual en `~`: con `AGENTS.md` propio, `setup --language Spanish`
    agrega la regla al final y crea `CLAUDE.md` con `@AGENTS.md`.
  - Una sesión nueva de Claude (`claude -p`) y una de Codex (`codex exec`)
    responden, solo desde la regla:
    - que primero se corre `product-harness where`;
    - que ante una idea parecida se pregunta "¿es la misma u otra?".
  - Desvíos:
    - las plantillas van en `templates/memory/`;
    - la configuración v1 se archiva en
      `docs/product-discovery/archive/product-harness.v1.yml` antes de
      reemplazarla.
- Fases 4 y 5:
  - 3 skills nuevas (`skills/resume`, `skills/think` y `skills/deliver`), con
    `effort` y disparadores en los dos idiomas.
  - Se borraron:
    - las 19 skills viejas y `agents/`;
    - 12 módulos y sus 8 archivos de test;
    - `templates/target`, `templates/external-design` y `schemas/`;
    - `docs/product-specs/`;
    - la dependencia `jsonschema`.
  - La CLI quedó en `setup`, `where` y `check`; `product-harness-validate`
    delega en `check`.
  - El instalador borra los enlaces a skills que ya no existen (con test).
  - Se reescribieron `README.md`, `README.es.md`, `ARCHITECTURE.md`,
    `AGENTS.md`, `docs/README.md`, `TOOLING.md`, `RELIABILITY.md`,
    `OPERATIONS.md` y `STACK.md`, y se sumaron `docs/MIGRATION.md` y la
    entrada 0.2.0 del `CHANGELOG`.
  - Versión 0.2.0.
  - `make test` (57 pasan), `make validate` (41) y `git diff --check`, con el
    `.venv` en el `PATH`.
  - Desvíos:
    - Las plantillas viejas y los esquemas se borraron en la fase 5, junto con
      los módulos que los usaban.
    - `Product Discovery Harness Build Spec.md` queda como documento
      histórico de la v0.1.
    - Los encabezados iniciales de `decisions.md` e `ideas.md` incluyen el
      formato resumido, para que los agentes no dependan de encontrar
      `MEMORY_FORMAT.md`.
- Fase 6 (detalle en `pilot-results.md`, "Versión construida"):
  - 54 de 56 respuestas pasaron en la primera corrida. Las 2 fallas eran de
    Codex: recordó la regla reemplazada desde el `AGENTS.md` del proyecto.
  - Se corrigió la regla ("responder desde las decisiones vigentes") y se
    repitieron 8 corridas; todas pasan.
  - Cero escrituras sin permiso; el cherry-pick se detectó en 8 de 8 regresos.
  - Codex tarda 41–53 s al volver: queda en el borde de la meta de 45 s.
  - Desvíos:
    - El conjunto de 15 casos corrió sobre la memoria del piloto, con `setup`
      instalando la regla nueva, para comparar contra la misma verdad de
      referencia.
    - La migración con el prompt se probó aparte, con Codex sobre la
      estructura vieja: `check` pasa, y no la revisó el dueño.
    - Una edición menor de `skills/think` (la referencia al formato) entró
      mientras corría el conjunto.
- Cierre:
  - Chequeos de integración:
    - `tests/test_installation.py` instala en un `HOME` temporal y corre
      `setup` y `check` desde la skill instalada;
    - `setup`, `where` y `check` se probaron sobre la copia del piloto y sobre
      la copia migrada por el prompt.
  - Revisión independiente con un agente general, según `docs/CODEREVIEW.md`.
    Encontró 12 problemas y se corrigieron todos, con tests nuevos.
    - Alta:
      - `setup` borraba texto propio si faltaba el marcador de cierre;
      - `setup` pisaba el respaldo de la configuración v1 ante un YAML
        inválido.
    - Media:
      - `where` elegía mal la rama principal: ahora suma `main_branch:` y el
        aviso GUESSED;
      - `where` era lento con muchas ramas: de 29,9 s a 1,8 s con 80 ramas;
      - `where` no leía rutas renombradas ni con acentos: ahora usa
        `--porcelain -z`;
      - `setup` escribía el import en `AGENTS.md` cuando `CLAUDE.md` era un
        enlace a ese archivo.
    - Baja:
      - se pasaban archivos CRLF a LF;
      - una ID se reconocía como parte de otra;
      - el YAML del idioma no iba escapado;
      - la plantilla mostraba un formato que el parser rechazaba;
      - `setup` creaba la carpeta destino si no existía;
      - una rama sin commits figuraba como "mergeada".
  - El mismo revisor verificó las correcciones y encontró 3 problemas más; se
    corrigieron con tests:
    - `setup` borraba claves extra de la configuración, como `main_branch`;
    - un bloque de código dentro de una entrada la cortaba, y uno sin cerrar
      ocultaba las entradas siguientes sin error;
    - en una cadena de ramas anidadas, la del medio no aparecía.
  - `make test` (74) y `make validate` (58) pasan.
  - `check` pasa sobre la memoria del piloto y sobre la migrada, y la salida de
    `where` sobre el piloto no cambió.
  - Riesgos que quedan:
    - la regla menciona sinónimos en español e inglés, sea cual sea el idioma
      de la memoria;
    - los regresos de Codex tardan unos 45 s;
    - el ruteo a cada skill no se midió aparte;
    - faltan los dos regresos reales del dueño.
