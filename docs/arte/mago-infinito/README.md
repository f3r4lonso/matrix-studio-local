# Mago Infinito — lotes de arte

Lotes importables en **Matrix Studio → Lotes JSON**, según
[`GUIA_ARTE_EN_SERIE.md`](../../GUIA_ARTE_EN_SERIE.md).
Basados en el código de `f3r4lonso/mago-infinito`, no en el inventario antiguo del README.

## Archivos

| Carpeta | Contenido |
|---|---|
| `00_prueba_estilo.json` | Tres pruebas: mago, jabalí colosal y efecto de hielo |
| `heroes/` | Un JSON por cada uno de los 16 héroes |
| `bosses/` | Un JSON por cada uno de los 15 jefes |
| `criaturas/enemigos/` | Un JSON por cada uno de los 42 tipos enemigos, incluidos constructos de asedio |
| `criaturas/invocaciones/` | 35 lotes de aliados, invocaciones, accesorios y formas transformadas |
| `skills/<héroe>/` | Un JSON por habilidad: 12 por héroe |
| `skills/tower/` | 22 habilidades y poderes de torre |
| `skills/dragon/` | 10 efectos de habilidades del dragón |
| `skills/boss_shared/` | 16 efectos compartidos por los jefes |
| `manifest.catalog.json` | Inventario y especificaciones de montaje; **no importar como lote** |

Cada lote utiliza únicamente `name` y `prompts`, con `name` y `prompt`
por imagen. No impone un checkpoint ni ajustes de un motor concreto.
Los identificadores de héroes y habilidades conservan los del código.
Los nombres de archivo de enemigos están normalizados sin tildes.
Los identificadores de invocaciones son de producción: deben mapearse a los
sprites del juego al integrar.

## Primera generación

1. Importar **solo `00_prueba_estilo.json`**.
2. Elegir el mismo checkpoint, VAE y LoRAs para toda la colección.
3. Para SDXL convencional: 1024 × 1024, 25 pasos, CFG 6 y semilla base 42000.
   Adaptar esos valores si se usa un modelo acelerado.
4. Mantener desactivado **Priorizar settings del JSON**.
5. Validar estilo y legibilidad; después importar el personaje que se vaya a trabajar.

El catálogo completo representa miles de imágenes; está dividido para trabajar
por personaje y habilidad. El número exacto de trabajos está en el manifiesto.

## Dirección artística

Fantasía cartoon 2D coherente con el mago y el bosque existentes: contorno oscuro,
proporciones compactas, sombreado de tres tonos y detalle legible en móvil.
Violeta, turquesa y oro son acentos comunes; cada personaje y elemento conserva
sus colores propios. Los prompts incluyen el estilo completo en cada entrada.

Los diseños detallados son propuestas de producción, no reproducciones exactas
de todos los sprites antiguos. Las invocaciones se basan en el atlas existente,
más esqueletos, cíclope, espíritu de fuego y formas transformadas del juego.

## Personajes y animaciones

Cada personaje tiene **26 fotogramas propuestos**:

| Estado | Fotogramas | FPS propuestos | Bucle |
|---|---:|---:|---|
| Reposo | 4 | 8 | Sí |
| Movimiento | 6 | 12 | Sí |
| Ataque | 6 | 12 | No |
| Lanzamiento | 4 | 12 | No |
| Daño | 2 | 12 | No |
| Muerte | 4 | 12 | No |

Nombres: `mage__walk__01`, `mage__walk__02`, etc.
Vista tres cuartos hacia la derecha, cámara fija y apoyo en `(0.5, 0.85)`.
Para criaturas voladoras se propone vuelo; para objetos fijos, vibración o
movimiento del mecanismo. Las secuencias son una propuesta de arte: no replican
automáticamente las longitudes y FPS del código actual.

Las habilidades tienen una secuencia individual de anticipación, ejecución y
disipación; los indicadores pasivos son más breves. Los VFX usan anclaje central
`(0.5, 0.5)`. Las descripciones conservan la mecánica del juego para diferenciar
los efectos. El catálogo incluye VFX de pasivas como propuesta visual, aunque
algunas actualmente sean solo modificadores de estadísticas.

## De imágenes generadas a sprites utilizables

Estos JSON generan **imágenes individuales**, no animaciones listas ni atlas.
La semilla consecutiva no garantiza identidad entre fotogramas.

1. Aprobar primero el diseño del personaje en reposo.
2. Usarlo como imagen inicial al generar su lote si el motor lo permite.
   Matrix Studio aplica la misma referencia a todo el lote; no encadena frames.
3. Seleccionar y corregir anatomía, equipo, escala y continuidad entre poses.
4. Eliminar el fondo gris uniforme y exportar PNG RGBA. Pedir un fondo uniforme
   no produce por sí mismo transparencia real.
5. Conservar un lienzo y pivote constantes; no recentrar cada recorte por separado.
6. Previsualizar cada secuencia, ajustar tiempos y corregir saltos.
7. Empaquetar en atlas y actualizar las coordenadas `SPR.addPack`, los metadatos
   `SPR.addMeta` y, para jefes, las listas `FB[id].A`.

Los proyectiles, áreas, indicadores y poses del lanzador pueden necesitar
capas separadas durante la integración. Los efectos persistentes necesitarán
un bucle revisado: la secuencia incluida es de activación a disipación.

## Regenerar el catálogo

Desde la raíz de Matrix Studio:

```bash
python3 scripts/create-mago-art-batches.py /ruta/a/mago-infinito/index.html
```

El generador guarda una huella SHA-256 del HTML fuente en el manifiesto.
Sobrescribe sus archivos generados; usar `--output /otra/carpeta` si ya se
personalizaron prompts. El extractor es específico del formato actual del
juego: revisar el inventario si cambia su estructura.
