# Product Discovery Harness

[Read in English](README.md)

Memoria de producto para proyectos en los que trabajás de vez en cuando, con
agentes de código (Claude Code, Codex).

Sirve para:
- volver a un proyecto después de semanas;
- entender en un minuto en qué estabas y qué ideas quedaron pendientes;
- seguir avanzando sin contradecir por accidente lo que ya decidiste con
  criterio.

Cambiar de opinión está bien; olvidar no.

Todo es texto plano en tu repositorio, sin base de datos ni servicios. Funciona
en español y en inglés.

## Cómo funciona

```mermaid
flowchart LR
    back["Volvés<br/>“¿en qué estaba?”"] --> resume["product-resume<br/>lee git + memoria"]
    idea["Tenés una idea<br/>o decidís algo"] --> think["product-think<br/>la anota, cuida las decisiones"]
    build["Querés construirla<br/>o ya se mergeó"] --> deliver["product-deliver<br/>pasa a ingeniería, cierra con merge"]
    think --> memory[("docs/product-discovery/<br/>decisions.md · ideas.md")]
    deliver --> memory
    memory --> resume
    deliver --> eng["Harness de ingeniería<br/>$harness-analyze / $harness-work"]
```

Le hablás al agente como siempre. Tres skills toman el momento correcto:

| Decís | Skill | Qué pasa |
|---|---|---|
| "¿En qué estaba?" · "¿Qué ideas tengo pendientes?" | `$product-resume` | Te resume, sin escribir nada: <ul><li>qué está mergeado;</li><li>qué está implementado en una rama;</li><li>qué quedó a medias;</li><li>tus ideas abiertas.</li></ul> |
| "Anotá esta idea" · "¿Y si…?" · "Decidí que…" · "Cambiemos la decisión de…" | `$product-think` | Anota ideas: solo pregunta si una se parece a otra que ya tenés. También las desarrolla y registra decisiones cuando las confirmás. |
| "Construyamos esto" · "Pasalo a ingeniería" · "Ya se mergeó, marcalo como hecho" · "¿El código respeta lo que decidimos?" | `$product-deliver` | Te da el comando exacto para ingeniería. Cierra ideas solo cuando el trabajo está mergeado. Si se lo pedís, revisa que el código siga las decisiones. |

Una regla instalada en el `AGENTS.md` de tu proyecto hace que cualquier sesión
del agente, incluido el trabajo de ingeniería, **te frene si un pedido choca
con una decisión anterior**:

> ⚠️ **Ojo: esto choca con algo que decidiste.**
> El 3 de octubre decidiste que **el modo sin conexión usa las mismas pantallas
> que online** (DEC-057), porque dos interfaces terminaban divergiendo. En ese
> momento descartaste un lector JavaScript aparte.
> Lo que proponés volvería a ese lector.
> ¿Qué hacemos?
> 1. Mantener la decisión y ajustar la idea.
> 2. Cambiar la decisión (queda registrado el motivo).
> 3. Es otro caso (contame cómo).

Y "¿en qué estaba?" se ve así:

> **Dónde quedaste** (último commit: 12 de octubre, rama `parser-v2-absorption`)
> - 🔨 **Inicio del admin y gestión de ritmos**: implementado en `parser-v2-absorption`; falta la revisión antes del PR. No está mergeado.
> - ✅ **Arreglo del autoscroll**: ya está en `main` (4 de octubre). La rama se puede borrar.
>
> **Ideas pendientes (16):**
> - 💬 **Compartir un cancionero por link** (pensada en septiembre, 2 restricciones decididas): quedan preguntas sobre el vencimiento y el acceso sin conexión.
> - 💡 **Modo ensayo con metrónomo** (anotada en noviembre): sin desarrollar.
>
> ¿Retomamos por la revisión del admin?

## Qué queda en tu repositorio

| Archivo | Qué guarda |
|---|---|
| `docs/product-discovery/decisions.md` | Las decisiones que no querés que se deshagan sin aviso: regla, motivo y alternativas descartadas |
| `docs/product-discovery/ideas.md` | Cada idea y qué pasó con ella: 💡 anotada · 💬 pensada · 🔨 en ingeniería · ✅ hecha · ⏸️ pausada · ❌ descartada |
| `docs/product-discovery/ideas/<idea>.md` | Detalle opcional: problema, objetivo, preguntas abiertas y restricciones decididas |
| `AGENTS.md` (un bloque marcado) y `CLAUDE.md` (`@AGENTS.md`) | La regla que hace que los agentes usen la memoria |
| `product-harness.yml` | El idioma de la memoria |

El formato está en [docs/MEMORY_FORMAT.md](docs/MEMORY_FORMAT.md). Los
nombres de los campos son fijos y en inglés; el contenido va en tu idioma.

Los estados nunca se escriben a mano. El de cada idea se deduce de sus campos,
y "hecho" significa mergeado a tu rama principal.

## Instalar una vez

```bash
curl -fsSL https://raw.githubusercontent.com/nicocirio/product-discovery-harness/main/install.sh | bash
```

Qué instala:
- el canal `stable` (la última versión etiquetada), en
  `~/.local/share/product-discovery-harness`;
- enlaces a las tres skills (`product-resume`, `product-think` y
  `product-deliver`) directamente en `~/.agents/skills` y/o `~/.claude/skills`,
  para que los agentes las encuentren desde cualquier repositorio; los archivos
  propios del instalador quedan en una carpeta `product-discovery-harness` ahí;
- enlaces a `product-harness` y sus comandos de mantenimiento, en
  `~/.local/bin`, que tiene que estar en tu `PATH`.

Si querés la rama principal en lugar de la última versión, usá
`… | bash -s -- latest`. Desde una copia local del repo:
`./bin/product-harness-install latest`.

```bash
product-harness-update   # trae el canal elegido y repara enlaces (quita skills de versiones viejas)
product-harness-status   # copia instalada, canal, versión y enlaces rotos
```

Requisitos: Git, Bash y Python 3.10 o superior.

## Preparar cada proyecto

```bash
cd tu-proyecto
product-harness setup --language Spanish   # o English
```

`setup` hace tres cosas:
- crea `decisions.md` e `ideas.md`;
- agrega la regla a `AGENTS.md`, entre `<!-- product-memory:start -->` y
  `<!-- product-memory:end -->`;
- la importa desde `CLAUDE.md`.

Nunca toca nada fuera de sus marcadores, y correrlo de nuevo no cambia nada.
`--dry-run` muestra qué haría.

Si el proyecto usa la estructura anterior (con `STATUS.md`, oportunidades y
features), `setup` se detiene y te manda a [docs/MIGRATION.md](docs/MIGRATION.md).

## Comandos

| Comando | Qué hace |
|---|---|
| `product-harness setup [dir]` | Instala la memoria y la regla. Se puede correr varias veces. |
| `product-harness where [dir]` | Resumen de "¿en qué estaba?", de solo lectura y en una llamada. Ver la lista debajo. |
| `product-harness check [dir]` | Valida decisiones e ideas: campos obligatorios, IDs, enlaces de reemplazo, rutas y cierres. |

`where` junta:
- el trabajo sin commitear;
- los worktrees;
- las ramas sin mergear, con los pasos abiertos de sus planes;
- las ramas cuyos cambios ya están en main (un cherry-pick o un squash merge
  cuentan como hecho);
- las ideas abiertas.

Con `--json`, la salida es para otras herramientas.

Los agentes corren estos comandos solos; casi nunca los vas a necesitar.

## Con el harness de ingeniería

El [Engineering Harness de Simon Initiative](https://github.com/Simon-Initiative/harness)
se ocupa de **cómo** se construye: PRD, requerimientos, planes y revisiones.
Este harness se ocupa de **qué** querés y **por qué**. Se encuentran en dos
puntos:

- **El pase a ingeniería.** `$product-deliver` te da el comando exacto, por
  ejemplo:
  `$harness-analyze share-link from docs/product-discovery/ideas/share-link.md`.
  Después enlaza el work item en la idea. Los documentos de ingeniería enlazan
  la idea en lugar de copiarla.
- **El freno.** La regla de `AGENTS.md` también aplica mientras trabajás con
  `$harness-work`, `$harness-fixbug` y las demás.
  - Un cambio técnico que rompe una decisión registrada se frena igual.
  - Las decisiones que tomás durante ingeniería se registran en el momento, y
    aplican solo a su rama hasta que se mergea.

## Esfuerzo de razonamiento

En Claude Code:
- `product-resume` corre con esfuerzo `medium`, porque la evidencia ya viene
  armada por `product-harness where`;
- `product-think` y `product-deliver` corren con esfuerzo `high`.

Codex ignora este campo y usa el esfuerzo que tenga configurado.

## Desarrollo de este repositorio

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
make test
make validate
```

Las versiones se publican a mano, desde un `main` limpio y revisado:
1. correr los chequeos;
2. actualizar `version.json`, `pyproject.toml` y `CHANGELOG.md`;
3. commitear `Release vX.Y.Z`;
4. etiquetar `vX.Y.Z`;
5. pushear con `--follow-tags`.

`stable` instala la última etiqueta.

Para desinstalar, borrá solo los espacios marcados con
`.product-harness-install-root` y, si querés, la copia instalada.
