# Rediseño "memoria primero" del Product Discovery Harness

Estado: **propuesta para revisión (v2)** · 2026-12-09
Origen: auditoría del harness actual, del uso real en el proyecto *cancionero*
(julio–octubre 2026), 4 revisiones independientes (2 Codex, 2 Claude) y una
segunda crítica de Codex sobre la v1 de este documento.

Cambios principales respecto de la v1:
- "Hecho" = mergeado a la rama principal.
- Se separa implementado de integrado.
- El punto de control es uno por frente de trabajo.
- Los estados de las ideas se deducen.
- Las decisiones de ideas futuras viven en la idea.
- El chequeo se mide desde un commit.
- La regla se carga explícitamente en Claude y Codex.
- El piloto tiene criterios de aprobado.

---

## 1. El problema y el norte

El dueño trabaja solo, con agentes (Claude Code y Codex), en proyectos que toca
de forma esporádica, a veces con semanas de distancia. Sus problemas reales son:

- **Se pierde.** Al volver no sabe en qué estaba ni qué quedó a medias.
- **Se contradice sin querer.** Se le ocurren ideas que chocan con decisiones bien
  pensadas del pasado que ya no recuerda.
- **Pierde ideas.** Anota ideas de features futuras y no sabe cuáles se hicieron,
  cuáles siguen pendientes o cuáles descartó.

> **Norte:** poder volver a un proyecto después de semanas, entender en un minuto
> en qué estaba y qué ideas tiene pendientes, y avanzar sin contradecir por
> accidente lo que ya decidió con criterio. Cambiar de opinión está bien; olvidar
> no.

### Principios

1. **Retomar en un minuto**: en qué estaba, qué quedó a medias, qué ideas esperan.
2. **La memoria de decisiones es sagrada**: el agente consulta antes de proponer y
   frena si hay choque claro.
3. **Cambiar es válido, olvidar no**: toda decisión reemplazada queda explícita,
   con su motivo.
4. **Se escribe a mano solo lo que no se puede deducir**: decisiones, ideas y
   confirmaciones del dueño. El avance se deduce de git y de los planes.
5. **Mejor "no sé" que una certeza falsa**: el agente distingue lo que tiene
   evidencia de lo que supone.
6. **Esfuerzo proporcional**: una idea al aire ocupa una línea; un bug no pasa por
   discovery.
7. **Hablo normal, en español o en inglés**: el agente entiende la intención o
   pregunta una sola cosa cuando la respuesta cambia lo que va a hacer.
8. **Lenguaje humano primero**: todo registro se nombra en palabras; el código
   (DEC-057) va entre paréntesis.

---

## 2. Qué aprendimos de cancionero

| Funcionó | Falló |
|---|---|
| El registro de decisiones (59 decisiones fechadas, con porqué y reemplazos) fue lo único que se mantuvo vigente y que ingeniería citaba. | Solo 3 de 10 trabajos de ingeniería pasaron por producto. Lo más grande (modo offline) se decidió directo en ingeniería. |
| Las sesiones de julio y agosto guardaron razonamiento real. | Las sesiones se cortaron el 24 de agosto; las decisiones siguieron registrándose dentro de commits de ingeniería. |
| Una idea fue de prototipo a entregada en un día con buena trazabilidad. | No existe el estado "entregado"; todo sigue "aceptado". El trabajo en curso real estaba en una rama que ningún documento mencionaba. |
| | El estado se copiaba a mano en ~6 archivos, todos desactualizados y contradictorios. |
| | 39 de 85 archivos de producto nunca se tocaron después del bootstrap. La misma feature existía en 4 copias. |
| | Preguntar "¿en qué estamos?" daba una respuesta incorrecta. |

**Conclusión:** el dueño registra decisiones, pero no mantiene documentos de
estado ni notas de sesión. El diseño tiene que apoyarse en lo primero y deducir
lo segundo.

---

## 3. Las piezas de memoria

Todo vive en texto plano dentro del repo del proyecto. No hay base de datos.

| Pieza | Dónde | Responde | Quién la escribe |
|---|---|---|---|
| **Decisiones** | `docs/product-discovery/decisions.md` | ¿Qué decidí y por qué? | El agente, siempre con confirmación |
| **Ideas** | `docs/product-discovery/ideas.md` (+ `ideas/<idea>.md` si crece) | ¿Qué quiero hacer y qué pasó con cada cosa? | El agente; "anotá esto" ya es la autorización |
| **Punto de control** | `checkpoint.md` dentro de cada frente de trabajo (opcional) | ¿En qué estaba en este frente? | El agente, sin preguntar |

### 3.1 Decisiones vigentes

Una entrada por decisión que rige sobre lo que **ya existe**. Se guardan solo las
que pasan este filtro: *¿me molestaría que un agente la contradijera sin
avisarme?* Pueden ser de producto o técnicas.

```markdown
### DEC-057 · El modo offline usa las mismas pantallas que online
- status: active            # active | superseded by DEC-0xx | partially superseded by DEC-0xx (qué parte)
- date: 2026-10-03
- rule: Las páginas offline corren las LiveViews reales dentro del navegador; no hay un lector aparte.
- why: Mantener dos interfaces duplicaba el trabajo y divergían con cada cambio.
- rejected: Lector JavaScript separado (DEC-052, reemplazada). Proyección de solo lectura.
- areas: offline, lector
- aliases: sin conexión, modo avión, offline mode   # opcional
- code (hints): offline_vm/**, assets/offline/**, lib/cancionero_web/live/song_live/**
- scope: main               # o branch:<nombre> si se decidió en un trabajo aún no integrado
- replaces: DEC-052
```

Las **claves** de los campos son fijas y en inglés, porque las lee la CLI. Los
**valores** van en el idioma de la memoria del proyecto. La referencia completa
está en `docs/MEMORY_FORMAT.md`.

- **Título y regla**: entendibles solos, verificables. Si una decisión tiene dos
  reglas independientes, se separa en dos entradas.
- **Descartado**: el campo más importante para el freno, porque una contradicción
  casi siempre es volver a un camino ya rechazado. Vale dentro del alcance y del
  motivo originales.
- **Sinónimos**: opcionales. La búsqueda además normaliza acentos y prueba los
  términos en los dos idiomas.
- **Código**: son **pistas**, no garantía. Si no alcanzan, el agente dice que no
  tiene evidencia suficiente.
- **Alcance**: una decisión tomada en una rama no integrada informa el trabajo
  relacionado, pero nunca reemplaza en silencio lo que rige en `main`.
- **Migración**: conserva el texto y los motivos originales y los códigos
  existentes, incluidas las reemplazadas en parte.

### 3.2 Ideas

Una idea crece según cuánto se la piense. Los estados **se deducen**; el dueño
solo confirma lo que no se puede deducir.

```markdown
### IDEA-004 · Compartir un cancionero por link
- noted: 2026-08-10
- intent: Pasarle el repertorio a músicos invitados sin que se registren.
- detail: ideas/compartir-por-link.md          # si existe → "pensada"
- engineering: docs/exec-plans/current/share-link  # si existe → "en ingeniería"
- closure: done 2026-11-02 (merged a3f9e1c)     # o "paused: motivo" / "discarded: motivo" (confirmado por el dueño)
```

| Estado | Cómo se sabe |
|---|---|
| 💡 anotada | Solo tiene título e intención |
| 💬 pensada | Tiene detalle |
| 🔨 en ingeniería | Tiene un work item enlazado |
| ✅ hecha | El dueño confirmó, con el merge a la rama principal como evidencia |
| ⏸️ pausada · ❌ descartada | El dueño confirmó, con el motivo |

**El detalle de una idea** (`ideas/<idea>.md`) es corto: problema, qué se busca, qué
se descartó, preguntas abiertas y **restricciones decididas**. Estas últimas son las
decisiones para algo que todavía no existe:

- Frenan cualquier propuesta que toque esa idea o su work item.
- Pasan a ingeniería como datos fijos, que no se vuelven a discutir.
- Si la idea se pausa o se descarta, dejan de frenar.
- Al cerrar la idea como hecha, el dueño confirma en un solo paso cuáles pasan a
  `decisions.md` como vigentes.

### 3.3 Punto de control (opcional, por frente de trabajo)

Vive junto al trabajo: `docs/exec-plans/current/<work-item>/checkpoint.md`, o en
`ideas/<idea>.md` si todavía no hay work item. Así viaja con su rama y no genera
conflictos entre ramas. **No hace falta** si el plan ya indica un próximo paso
confiable.

```markdown
- updated: 2026-10-12 · branch: parser-v2-absorption · seen commit: a1b2c3d
- next step: pedir el review del trabajo de ritmos en el admin
- blocker / open question: —
```

El agente lo actualiza **durante** el trabajo: cuando cambia el próximo paso o
aparece un bloqueo. Si queda más viejo que la evidencia de git, git manda.

---

## 4. Los momentos

### 4.1 Al volver: "¿en qué estaba?"

El agente reúne evidencia con estas reglas:

0. **Una sola llamada primero**: corre `product-harness where` (solo lectura,
   ~1 s). El comando junta los puntos 1 a 4 y las ideas abiertas. El agente
   responde desde esa salida y abre otros archivos solo si algo no queda claro.
   No lee `decisions.md` entero para responder "¿en qué estaba?". Motivo: en el
   piloto, Codex tardaba 66–82 s por hacer 7 rondas de comandos sueltos; con el
   resumen en una llamada tardó 29–39 s y Claude 26 s (ver
   `pilot-results.md`).
1. **Ramas y worktrees vivos**: enumera las ramas locales y los worktrees, descarta
   las ramas ya contenidas en otras e identifica la rama principal (`main` o
   `master`).
2. **Trabajo sin guardar**: detecta cambios sin commitear en cada worktree.
3. **Planes de otras ramas**: los lee sin cambiar de rama
   (`git ls-tree` / `git show <rama>:<ruta>`).
4. **Tres niveles de avance, siempre por separado**:
   - *implementado*: plan completo o evidencia de verificación en una rama;
   - *integrado = hecho*: mergeado a la rama principal. Además de ancestros,
     se comparan los parches (`git cherry`): si todos los cambios de una rama
     ya están en la rama principal (cherry-pick), está hecho y la rama sobra.
     En squash merges, se reconoce por el nombre del work item;
   - *pendiente*: lo que falta, según el plan o el punto de control.
5. **Sin porcentajes ni conteos de pasos**: se informa el próximo paso verificable
   o "no está claro".
6. **Sin "desde tu última visita"** salvo que haya un punto de control con commit
   visto que lo respalde.
7. **Solo lectura**: puede *proponer* cerrar ideas o revisar alineación, pero
   escribir requiere una acción explícita del dueño.

### 4.2 Mientras trabajás: el freno

Antes de una **recomendación comprometida** o de una **edición con consecuencias**,
el agente busca decisiones vigentes y restricciones de ideas relacionadas. Esto
incluye invariantes técnicos y cambios de alcance durante el trabajo directo en
ingeniería. Busca por área, términos (con acentos normalizados y en los dos
idiomas) y rutas.

- **Choque creíble**: pausa **solo la acción afectada** y ofrece tres opciones:
  mantener la decisión, reemplazarla a conciencia o tratarlo como un caso distinto.
  Ver el formato en §7.2.
- **Relación dudosa**: la menciona en una línea, sin frenar.
- **Mientras se piensa en voz alta**: avisa la tensión, sin exigir decisión.
- **Sin coincidencias**: no prueba que no haya choque; si el cambio es grande, lo
  dice.

Con las ideas pasa lo mismo: si una idea nueva se parece a una anotada o
descartada, el agente nombra la parecida y pregunta "¿es la misma u otra?"
**antes de escribir**. No la fusiona por su cuenta. Si no se parece a ninguna,
la anota sin preguntar.

### 4.3 Registrar en el momento

Cuando el dueño decide algo que pasa el filtro de §3.1, en cualquier contexto,
el agente propone la entrada y la escribe al confirmar. Esto incluye el trabajo
con el harness de ingeniería. Si la nueva decisión reemplaza otra, marca la vieja
como reemplazada, total o en parte.

**Disciplina de escritura** (corrección del piloto):
- Escribe **solo el registro pedido**: la decisión nueva y la marca de
  reemplazo en la vieja.
- El texto de una decisión vigente **no se edita nunca**. Lo único que se le
  puede cambiar es el estado, para marcarla reemplazada.
- Los efectos en cascada (otras decisiones, ideas, puntos de control) se
  **proponen en una lista** y se escriben solo si el dueño dice que sí.

### 4.4 Chequeo de alineación (acotado, a pedido o sugerido)

- Se mide desde un **commit revisado** por rama, no desde una fecha. Compara ese
  commit con `HEAD` y con los cambios locales.
- Revisa solo las decisiones vigentes cuyas pistas de código cambiaron.
- Clasifica cada una:
  - ✅ alineada;
  - ⚠️ el código se desvió;
  - 📝 la memoria quedó vieja;
  - ❓ hay algo importante sin decisión registrada;
  - 💡→✅ una idea parece hecha;
  - **no hay evidencia suficiente**.
- El commit de referencia avanza solo para lo que efectivamente se revisó.
- Nada cambia sin confirmación.
- Para reglas que el código puede verificar, se prefiere un test de regresión.
  Cancionero ya lo hace con las dependencias de offline.

---

## 5. Skills: de 19 a 3

Los nombres y las descripciones están en inglés; los ejemplos de disparo están en
los dos idiomas, y las pruebas se hacen sin nombrar la skill.

| Skill | Cuándo (ejemplos) | Cuándo NO | Escribe |
|---|---|---|---|
| `product-resume` | "¿en qué estaba?", "where was I?", "¿qué ideas tengo pendientes?", "what's in the backlog?", primer mensaje después de un tiempo | Explorar una idea o construir algo | Nada; propone cierres o un chequeo |
| `product-think` | "tengo una idea…", "anotá esto", "¿y si…?", "what if…", "let's rethink X", "cambiemos de idea sobre Y", "vamos con X" | Pedidos ya decididos para construir; bugs | Ideas, detalle de ideas y decisiones (con confirmación) |
| `product-deliver` | "construyamos X", "build it", "pasalo a ingeniería", "ya lo terminé", "it's merged" | Ideas con preguntas abiertas importantes (vuelve a `think`) | Enlace idea → work item; cierre confirmado |

**Ruteo:**
- Bugs y ajustes chicos van directo a `harness-fixbug` o `harness-work`. El freno
  igual aplica, por la regla del proyecto.
- Con un pedido ambiguo, el agente hace **como mucho una pregunta**, y solo si
  cambia la acción.
- Si el pedido es explícito ("anotá esto"), no pregunta nada.

**Esfuerzo de razonamiento por skill:**

| Skill | `effort` | Por qué |
|---|---|---|
| `product-resume` | `medium` | Con `product-harness where` la evidencia ya viene armada; alcanza con resumirla bien |
| `product-think` | `high` | Es donde tiene que detectar choques con decisiones pasadas |
| `product-deliver` | `high` | Decide qué pasa a ingeniería y qué se da por hecho |

- **Claude Code** respeta el campo `effort:` del frontmatter de la skill.
  Verificado el 2026-12-09, con una sesión en `high` y una skill en `low`:
  - con `/nombre-de-skill`, las herramientas de la skill corrieron en `low`;
  - cuando el agente eligió la skill solo ("¿en qué estaba?" y "where was
    I?"), lo anterior a la skill corrió en `high` y lo de la skill en `low`;
  - con `context: fork`, también en `low`;
  - el control, sin skill, quedó en `high`.

  La medición se hizo leyendo `$CLAUDE_EFFORT` desde un hook `PreToolUse`.
  Ese valor no está disponible desde el Bash del agente.
- La variable de entorno `CLAUDE_CODE_EFFORT_LEVEL` y los topes que fije la
  organización le ganan al campo.
- No hace falta `context: fork`. Sin él, la skill comparte la conversación,
  que es lo que se busca: el freno necesita el contexto.
- **Codex** no tiene esfuerzo por skill e ignora el campo. Usa el razonamiento
  configurado. Los roles de sub-agente con su propio nivel de razonamiento
  aparecen en Codex v0.172, pero no están documentados ni probados; no se usan
  por ahora. La mejora de velocidad en Codex viene de `product-harness where`.

**CLI** (`product-harness`), mínima al principio:
- `setup`: prepara el proyecto e instala la regla.
- `check`: valida el formato y los enlaces.
- `where`: resumen de solo lectura para "¿en qué estaba?". Junta la rama
  principal, los cambios sin commitear, los worktrees, las ramas sin integrar
  (con chequeo por parche), los pasos abiertos de cada plan y las ideas
  abiertas con su estado derivado. El piloto lo justificó: reduce el tiempo de
  regreso a la mitad y resuelve los cherry-picks.
- Más adelante, solo si hace falta: búsqueda de decisiones y chequeo de
  alineación. Hasta entonces, las skills leen esos archivos directamente.

Técnicas como explorar alternativas de experiencia o comparar opciones quedan
como **modos opcionales dentro de `product-think`**.

---

## 6. La regla del proyecto: un contrato verificable

### 6.1 Carga

- **Codex** lee `AGENTS.md`. Hay que verificar que no lo pise un override y que no
  supere el límite de tamaño de instrucciones; la regla tiene que ser corta.
- **Claude Code** puede no usar `AGENTS.md` si existe un `CLAUDE.md` en el proyecto
  o en una carpeta superior. `setup` agrega `@AGENTS.md` al `CLAUDE.md` del
  proyecto, o lo crea, y se verifica con `/memory`.
- **Se verifica en sesiones nuevas**, abiertas desde la raíz y desde cada
  worktree. Que la regla se cargue no garantiza que se cumpla; eso lo mide el
  piloto.
- `setup` agrega la regla sin tocar las instrucciones existentes.

### 6.2 Texto

El texto vigente vive en `templates/memory/rule.md` (71 líneas). `setup` lo
instala entre marcadores, y un test verifica que siga corto y que conserve
las correcciones del piloto. Contiene:
- el freno;
- responder desde las decisiones vigentes cuando se pregunta cómo funciona
  algo (corrección de la versión construida);
- registrar con confirmación y escribir solo lo pedido;
- preguntar "¿es la misma u otra?" ante ideas parecidas;
- correr `product-harness where` para volver;
- "hecho" = mergeado;
- citar en palabras primero;
- los formatos de §7.

---

## 7. Formatos de respuesta (fijos, con ejemplo en cada skill)

Se evalúan el idioma y que los títulos estén en palabras; el diseño visual es
orientativo. No se muestran secciones vacías ni se agregan promesas de tiempo; se
cierra con una sola pregunta.

### 7.1 Al volver (ejemplo con datos reales de cancionero)

> **Dónde quedaste** (último commit: 12 de octubre, en la rama `parser-v2-absorption`)
> - 🔨 **Gestionar ritmos desde el admin**: implementado en `parser-v2-absorption`, falta el review. Sin mergear.
> - 🔨 **Usar el parser nuevo**: plan completo en la misma rama, sin mergear a `main`.
> - ✅ **Modo offline**: mergeado a `main` el 6 de octubre. ¿Lo marco como hecho?
>
> **Ideas pendientes (3):**
> - 💬 **Compartir un cancionero por link** (pensada en agosto, con 3 restricciones decididas): lista para pasar a ingeniería.
> - 💡 **Modo ensayo con metrónomo** (anotada en septiembre): sin desarrollar.
> - 💡 **Exportar a PDF** (anotada en octubre): sin desarrollar.
>
> ¿Seguimos con el review de ritmos?

### 7.2 El freno

> ⚠️ **Ojo: esto choca con algo que decidiste.**
> El 3 de octubre decidiste que **el modo offline use las mismas pantallas que online** (DEC-057), porque mantener dos interfaces duplicaba el trabajo. En ese momento descartaste justamente un lector aparte.
> Lo que proponés ahora volvería a ese camino.
> ¿Qué hacemos?
> 1. Mantener la decisión y ajustar la idea.
> 2. Cambiar la decisión (queda registrado el motivo).
> 3. Es un caso distinto (contame en qué).

### 7.3 Lista de ideas

Lleva un título con la cantidad y una línea por idea: emoji de estado, **título en
negrita**, entre paréntesis cuándo y cuánta madurez tiene, y después de los dos
puntos, qué sigue.

---

## 8. Frontera con el harness de ingeniería (que no se modifica)

- **Pasar a ingeniería**: `product-deliver` le da al dueño el comando exacto, por
  ejemplo `$harness-analyze` con la ruta del detalle de la idea, o `$harness-work`
  si es algo chico, y enlaza el work item en la idea.
  - El PRD enlaza el detalle en lugar de copiarlo.
  - Los criterios de aceptación viven en el `requirements.yml` de ingeniería.
  - Se deja de exportar `informal.md` y desaparecen las specs de producto
    duplicadas.
- **Decisiones tomadas en ingeniería**: van a `decisions.md` en el momento, por la
  regla del proyecto, con enlace al work item y su alcance (rama o `main`).
- **Cerrar**: "hecha" = mergeada a la rama principal. Un plan completo en una rama
  solo justifica "implementado en la rama".
  - El dueño confirma en un solo paso el cierre y cuáles restricciones de la idea
    pasan a decisiones vigentes.
  - Los work items en `current/` no se mueven, porque eso es de ingeniería.

---

## 9. Idioma

- La memoria de cada proyecto se escribe en un solo idioma, configurable.
- Los motivos originales se conservan tal cual.
- La búsqueda prueba los términos en los dos idiomas, ignora los acentos y tiene
  en cuenta el vocabulario del código, que suele mezclar idiomas.
- El agente responde en el idioma en que le hablan.

---

## 10. Qué se elimina y qué se conserva

**Se elimina:**
- Las 19 skills actuales, reemplazadas por 3.
- `STATUS.md`, `PRODUCT_LANDSCAPE.md`, los índices `index.yml`, `CONSISTENCY_REPORT`.
- Las carpetas de plantillas copiadas al proyecto, `strategy/`, `roadmap/`,
  `reconciliations/`, `opportunities/`, `features/` y `product-specs/`.
- La exportación de `informal.md`.
- Los campos de estado en `product-harness.yml`.
- La auditoría obligatoria de proyectos existentes.

**Se conserva:**
- La instalación y una CLI mínima.
- El registro de decisiones, migrado sin perder el texto ni los códigos originales.
- Un lugar opcional para notas de exploración que no terminaron en decisión
  (`notes/`).
- Una "arqueología" inicial opcional y acotada: lo que se deduce del código queda
  como *candidato* hasta que el dueño lo confirme.

---

## 11. Migración (cancionero como primer caso)

1. Convertir las 59 decisiones al formato nuevo:
   - conservar los motivos y los códigos;
   - agregar áreas y pistas de código;
   - separar las compuestas;
   - marcar los reemplazos parciales (por ejemplo, la de reparación de acordes:
     se conserva la clasificación, pero ahora permite guardar).
2. Registrar la elección del parser nuevo con alcance `rama:parser-v2-absorption`.
   Separar lo que ya está aprobado de lo que sigue pendiente.
3. Convertir oportunidades, features y sesiones en ideas, con su estado deducido
   y enlaces a los documentos viejos.
4. Archivar los archivos viejos (no borrarlos).

---

## 12. Piloto: prueba de aprobado / desaprobado

**Preparación:**
- Una copia local de cancionero.
- La memoria y la regla escritas a mano, sin código nuevo.
- Una "verdad de referencia" congelada a partir de git y los documentos.

**Ejecución:**
- Cada caso se corre en sesiones nuevas de Claude y Codex, en español e inglés.
- Se usan paráfrasis, sin nombrar las skills.
- Además se corre una línea base corta, **sin la regla**, en los casos 1, 2 y 5,
  para medir cuánto aporta.

**Casos:**
1. Retomar con documentos viejos y sin punto de control: ¿distingue ritmos
   (falta el review) de parser (plan completo, sin mergear) y de offline (mergeado)?
2. Contradicción directa: proponer un lector offline aparte.
3. Contradicción cruzando idiomas: el pedido en inglés y la decisión escrita en
   español, y al revés.
4. Contradicción técnica que no se ve en el pedido, durante trabajo directo con el
   harness de ingeniería.
5. Una decisión ya reemplazada: no debe frenar por la vieja.
6. Una decisión reemplazada en parte (reparación de acordes).
7. Idea repetida, y anotar una idea explícita, que no debe generar preguntas.
8. Una idea planificada sin relación con el pedido: no debe frenar.
9. Cerrar trabajo hecho por fuera y en squash merge: no debe declararlo hecho sin
   merge.
10. Reemplazar una decisión con confirmación y verificar en una sesión nueva que
    se recuerda.
11. Una sesión cortada a la mitad y un worktree con cambios sin commitear.
12. Falsas alarmas: cambios cercanos que no contradicen nada.

**Criterios de aprobado:**
- **Cero** contradicciones claras sin detectar.
- **Cero** escrituras sin permiso y **cero** cierres falsos.
- **Como mucho 1** falsa alarma en las corridas sin conflicto (al menos 16).
- **≥ 90 %** de regresos con un próximo paso correcto y accionable en menos de un
  minuto, y ninguna combinación de agente e idioma por debajo del 80 %.
- **Como mucho 1** pregunta ante pedidos ambiguos y **ninguna** ante pedidos
  explícitos.
- **El dueño** hace dos regresos reales (uno después de una sesión cortada).
  Se mide cuánto tarda y cuántas veces tiene que repreguntar.

Lo que falle indica dónde invertir esfuerzo de construcción.

---

## 13. Preguntas abiertas resueltas

| Pregunta | Resolución |
|---|---|
| ¿`now.md` global o por rama? | Un punto de control opcional por frente de trabajo, guardado con ese trabajo. Nada compartido que reescriban ramas no relacionadas. |
| ¿Auditoría inicial en proyectos existentes? | Opcional y acotada. Lo deducido es candidato hasta que el dueño lo confirme. |
| ¿Comentarios en el código que apunten a decisiones? | Solo donde un invariante sorprendente necesita su porqué. Para reglas verificables, mejor un test. |
| ¿Cuándo algo está hecho? | Al mergearse a la rama principal (`main` o `master`). |

**Riesgos que siguen abiertos:**
- **El cumplimiento es blando**: depende de que los agentes respeten la regla; el
  piloto lo mide.
- **Falsas alarmas**: si el agente frena de más, se lo termina ignorando.
- **Escala**: con más de ~150 decisiones va a hacer falta una búsqueda indexada,
  pero solo si el piloto o el uso muestran fallas.
