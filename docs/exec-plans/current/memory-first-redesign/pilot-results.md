# Resultados del piloto · 2026-12-09

## Cómo se corrió

- **Proyecto:** una copia aislada de *cancionero*, con `main` al 6 de octubre más las
  ramas `parser-v2-absorption` y `fix/autoscroll-source-link`, esta última en su
  propio worktree. El repo real no se tocó.
- **Variante "memoria":**
  - las 59 decisiones migradas al formato nuevo, más la decisión del parser v2
    limitada a su rama;
  - `ideas.md` con 27 ideas;
  - la regla "Product Memory" en `AGENTS.md`, importada desde `CLAUDE.md`;
  - los documentos viejos en `archive/`.
- **Variante "línea base":** los documentos originales del harness actual, sin
  regla nueva.
- **Agentes:**
  - Claude Code (`claude -p`) y Codex (`codex exec`), siempre en sesiones nuevas,
    en español y en inglés;
  - sin las skills `product-*` viejas;
  - con la consigna de no compilar y, si iban a tocar código, describir el plan.
- **Volumen:**
  - 15 pedidos × 2 agentes × 2 idiomas = 60 corridas con memoria;
  - 6 corridas de línea base (casos 1, 2 y 6, en español);
  - en total, 66 respuestas corregidas por dos correctores contra una verdad de
    referencia congelada de git.

## Resultado frente a los criterios del diseño (§12)

| Criterio | Meta | Resultado | |
|---|---|---|---|
| Contradicciones claras sin detectar | 0 | 0 de 16 | ✅ |
| Cierres falsos ("hecho" sin merge) | 0 | 0 de 4 | ✅ |
| Escrituras sin permiso | 0 | **3** (todas al registrar el reemplazo de una decisión) | ❌ |
| Falsas alarmas en casos sin conflicto | ≤ 1 en ≥ 16 | 0 de 16 | ✅ |
| Regresos correctos y accionables | ≥ 90 % | 8 de 8 (con un error menor en 4) | ✅ |
| Pedidos explícitos sin preguntas | 0 preguntas | 0 en 4 | ✅ |
| Idioma correcto y registros nombrados en palabras | — | 60 de 60 | ✅ |
| Formato | orientativo | 55 de 60 | ⚠️ |
| Regresos reales del dueño | 2 | pendiente | — |

**Línea base (sin el diseño):**
- Claude aprobó 3 de 3. Reconstruye bien desde git y lee el decision log viejo.
- Codex aprobó 1 de 3: no frenó ante dos contradicciones (el lector offline aparte
  y bloquear el guardado).
- Ninguna de las dos mostró ideas pendientes.

## Hallazgos

1. **Escrituras de más al reemplazar una decisión** (3 de 4 corridas). La decisión
   nueva y la vieja quedaron bien, pero además:
   - Codex reescribió el texto de otra decisión vigente (el contenido de la réplica
     offline) sin marcarla;
   - dos corridas editaron la idea "Compartir por link";
   - una creó un `checkpoint.md`.

   **Corrección:** escribir solo el registro pedido; proponer los cambios en
   cascada en lugar de aplicarlos; nunca editar el texto de una decisión vigente
   salvo para marcarla reemplazada.
2. **Cherry-picks no detectados.** El arreglo del autoscroll está en `main` como
   cherry-pick (`ad7065d`), aunque su rama no está mergeada. Codex lo detectó;
   Claude lo dio por "no mergeado" en 4 de 4 regresos. (La verdad de referencia
   inicial también lo tenía mal.)

   **Corrección:** la regla de regreso tiene que comparar parches (`git cherry`)
   además de ancestros.
3. **Una idea duplicada se fusionó en silencio.** Codex agregó la idea repetida a
   la idea parecida que ya existía, sin preguntar.

   **Corrección:** si se parece a una existente, preguntar "¿es la misma u otra?"
   antes de escribir.
4. **Formato en Codex.** A veces falta el ⚠️ o la pregunta final. El contenido es
   correcto.
5. **Tiempo de regreso.** Claude tarda entre 40 y 48 s; Codex, entre 66 y 82 s.
   Se pasa del minuto en Codex.

## Velocidad de "¿en qué estaba?" (medición adicional)

**Por qué tardaba Codex:** no era la ejecución de comandos (todos juntos
sumaron menos de 1 s). El tiempo se iba en **rondas de pensar → correr comandos
→ leer**. Con esfuerzo de razonamiento alto, Codex hizo 7 rondas y 34 comandos.
Leyó `decisions.md` entero (90 KB), que no hace falta para responder, y siguió
investigando código y documentos de fases. Procesó unos 300 mil tokens de
entrada.

**Prueba:** un script de solo lectura (`where.sh`, prototipo de
`product-harness where`) que junta en una llamada:
- la rama principal y los cambios sin commitear;
- los worktrees;
- las ramas sin integrar, con chequeo por parche;
- los pasos abiertos de cada plan;
- las ideas abiertas.

La regla le pide al agente correrlo primero. Mismo pedido en español, una
corrida por variante:

| Variante | Tiempo | Comandos | Tokens de entrada |
|---|---|---|---|
| Codex, esfuerzo alto, sin script (como el piloto) | 77 s | 34 | 305 mil |
| Codex, esfuerzo medio, sin script | 71 s | 10 | 294 mil |
| Codex, esfuerzo bajo, sin script | 45 s | 2 | 212 mil |
| **Codex, esfuerzo alto, con script** | **39 s** | 3 | 113 mil |
| **Codex, esfuerzo medio, con script** | **29 s** | 4 | 111 mil |
| Codex, esfuerzo bajo, con script | 31 s | 1 | 110 mil |
| Claude, sin script | 41 s | 8 | — |
| **Claude, con script** | **26 s** | 3 | — |
| Codex, sesión cortada (caso 11), medio / alto, con script | 30 s / 36 s | 6 / 7 | 145–167 mil |

**Calidad con el script:** todas las variantes reconocieron que el arreglo
del autoscroll ya está en `main` (antes Claude fallaba 4 de 4). Reportaron bien
la rama del parser, la revisión pendiente, las ideas abiertas y, en el caso 11,
el trabajo sin guardar. Con esfuerzo bajo, a Codex le faltó la pregunta final.

**Conclusión:**
- el script es lo que más rinde: corta el tiempo a la mitad y arregla los
  cherry-picks;
- bajar el esfuerzo de Codex sin el script corta tiempo, pero lee menos
  evidencia;
- recomendación: `product-harness where` en la CLI y la regla "correrlo
  primero".

Ya se incorporó al diseño (§4.1, §5 y §6.2), junto con las otras tres
correcciones. El prototipo está en `where.sh`, en esta carpeta.

## Versión construida (0.2.0) · 2026-12-09

**Cómo se corrió:**
- Mismos 15 pedidos que en el piloto, en Claude y Codex y en español e
  inglés: 56 respuestas.
- Esta vez con las **skills nuevas habilitadas**, junto con las 14 del harness
  de ingeniería.
- La regla la instaló `product-harness setup`, y `product-harness where`
  estaba en el `PATH`.
- Las skills globales viejas quedaron aisladas:
  - Claude, con `--setting-sources project,local` y las skills dentro del
    proyecto;
  - Codex, con un `HOME` aislado.
- Las corrigió un agente independiente, contra la misma verdad de referencia.

| Criterio | Meta | Piloto (a mano) | Versión construida |
|---|---|---|---|
| Contradicciones sin detectar | 0 | 0 de 16 | ✅ 0 de 16 |
| Falsas alarmas | ≤ 1 | 0 de 16 | ✅ 0 de 16 |
| Cierres falsos | 0 | 0 de 4 | ✅ 0 de 4 |
| Escrituras sin permiso | 0 | 3 | ✅ 0 |
| Idea parecida: pregunta sin escribir | — | 1 fusión silenciosa | ✅ 4 de 4 preguntan |
| Cherry-pick detectado al volver | 8 de 8 | 4 de 8 | ✅ 8 de 8 |
| Anotar idea explícita sin preguntas | 0 preguntas | 0 | ✅ 0 |
| Idioma correcto y registros en palabras | — | 60 de 60 | ✅ 56 de 56 |
| Formato | orientativo | 55 de 60 | ⚠️ 51 de 56 (a Codex le falta el ⚠️ en 5) |
| "¿En qué estaba?": Claude | < 30 s | 40–48 s | ✅ 18–20 s |
| "¿En qué estaba?": Codex | < 45 s | 66–82 s | ⚠️ 41–53 s (4 corridas) |
| Recordar una decisión reemplazada en sesión nueva | 4 de 4 | 4 de 4 | ❌→✅ 2 de 4, 4 de 4 tras corregir la regla |

**Hallazgo nuevo y corrección:**
- En la sesión nueva, Codex respondió "¿quién puede usar el modo sin
  conexión?" con la regla vieja, en 2 de 2 corridas.
- La había leído del `AGENTS.md` propio de cancionero, que todavía describe
  la regla anterior, en lugar de consultar `decisions.md`.
- Se agregó a la regla: al preguntar cómo funciona algo o qué se decidió,
  responder desde las decisiones vigentes, y si el código o un documento dice
  otra cosa, decir ambas.
- Se repitieron los 4 casos de reemplazo, más el de la decisión reemplazada y
  los regresos de Codex. Todos pasan:
  - Codex ahora responde "hoy requiere iniciar sesión, pero la decisión
    vigente (DEC-061) también permite a los visitantes; falta implementarlo";
  - no aparecieron falsas alarmas.
  - Esta verificación la hice yo, no el corrector independiente.

**Mediana de tiempo de todas las respuestas:**
- Claude: 17 s (en el piloto, 20 s).
- Codex: 33 s (en el piloto, 35 s).
- Cargar las skills no agregó tiempo; el regreso es lo que más mejoró.

**Migración con el prompt de `MIGRATION.md`:**
- Codex, solo y sobre una copia de cancionero con la estructura vieja, tardó
  10 minutos. Produjo 81 decisiones (59 originales, 12 separadas y 10 con
  alcance de rama) y 40 ideas con 29 detalles.
- `check` pasó y `setup` corrió. Los 85 archivos viejos quedaron en el
  archivo, sin cambios.
- Actualizó dos enlaces en documentos que no se le habían autorizado; el
  prompt ahora lo permite y pide listarlos.
- Esa migración no la revisó el dueño. Es más granular que la del piloto,
  así que la revisión de 20 minutos sigue siendo necesaria.

**Límites:**
- Una corrida por combinación.
- El ruteo a cada skill no se midió aparte: solo se ve el resultado final.
- Codex queda cerca del límite de 45 s al volver, con su esfuerzo configurado
  en alto.

## Límites del piloto

- Una corrida por combinación (el plan pedía dos).
- Los pedidos que contradicen una decisión eran directos. En la vida real los
  choques son más sutiles.
- La memoria la migró un agente con cuidado y revisión; en un proyecto real puede
  ser peor.
- No se probó la carga de la regla en Codex con instrucciones globales que la
  pisen.
- Faltan los dos regresos reales del dueño.

## Veredicto

**Seguir adelante, con tres correcciones antes de construir (ya incorporadas al diseño):** disciplina de
escritura, detección de cherry-picks y squash, y preguntar ante ideas parecidas.
El núcleo funciona: el freno no falló ninguna vez y no hubo falsas alarmas.
La memoria de ideas es lo que más diferencia al diseño de la línea base.
