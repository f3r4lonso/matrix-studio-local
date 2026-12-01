# Guía de Matrix Studio: arte en serie con generación por lotes

## Objetivo

Crear una colección de imágenes con una dirección artística coherente mediante este flujo:

**Definir una colección → probar 3 imágenes → ajustar → lanzar el lote completo → seleccionar los mejores resultados.**

## 1. Define una dirección artística común

Antes de generar, decide qué debe compartir toda la serie:

- **Tema:** por ejemplo, ciudades botánicas futuristas.
- **Técnica:** ilustración editorial, acuarela, óleo o render 3D.
- **Paleta:** tres o cuatro colores dominantes.
- **Composición:** panorámicas, retratos o sujetos centrados.
- **Formato:** mismas dimensiones para toda la colección.

Mantén el bloque de estilo en todos los prompts y cambia únicamente el sujeto o la escena.

La descripción de la ficha sirve para organizar la colección. Las instrucciones visuales deben estar dentro del **prompt**.

## 2. Configura «Lotes JSON»

Abre Matrix Studio en <http://localhost:7880> y entra en **Lotes JSON**.

1. Selecciona un motor conectado, como **ComfyUI** o **Automatic1111 / Forge**.
2. Pulsa **Actualizar componentes**.
3. Elige un checkpoint instalado adecuado al estilo.
4. Mantén el mismo modelo, VAE y LoRAs durante la colección.

Para un **SDXL convencional**, utiliza estos valores como punto de partida:

| Ajuste | Valor inicial |
|---|---|
| Resolución | 1024 × 1024 |
| Pasos | 25 |
| CFG | 6 |
| VAE | Del modelo / automático |
| Semilla base | 42000 |
| LoRAs | Ninguna inicialmente |

Los modelos acelerados, como Lightning o Turbo, necesitan sus propios ajustes.

Una semilla base de `42000` produce semillas consecutivas: `42000`, `42001`, `42002`… No fija una única semilla para todas las imágenes ni garantiza identidad de personajes.

## 3. Prepara un JSON de prueba

Guarda este contenido como `ciudades_botanicas_prueba.json`:

```json
{
  "name": "Ciudades botánicas — prueba",
  "prompts": [
    {
      "name": "01 — Biblioteca",
      "prompt": "Editorial illustration of a futuristic botanical city library, giant trees growing through open terraces, tiny people reading. Wide architectural view, hand-painted gouache texture, restrained emerald green, warm ivory and copper palette, soft morning light, elegant geometric shapes, coherent art direction, no lettering."
    },
    {
      "name": "02 — Estación",
      "prompt": "Editorial illustration of a futuristic botanical city train station, hanging gardens above elevated platforms, tiny people waiting. Wide architectural view, hand-painted gouache texture, restrained emerald green, warm ivory and copper palette, soft morning light, elegant geometric shapes, coherent art direction, no lettering."
    },
    {
      "name": "03 — Mercado",
      "prompt": "Editorial illustration of a futuristic botanical city market, plant-covered stalls around a central greenhouse, tiny people shopping. Wide architectural view, hand-painted gouache texture, restrained emerald green, warm ivory and copper palette, soft morning light, elegant geometric shapes, coherent art direction, no lettering."
    }
  ]
}
```

Importa el archivo en **Lotes JSON**. Como no incluye `settings`, utilizará los ajustes del panel.

Para empezar, deja desactivado **Priorizar settings del JSON**, de modo que controles la configuración desde la interfaz.

## 4. Evalúa la prueba antes de ampliar

Comprueba:

- ¿Las tres imágenes parecen de la misma colección?
- ¿La paleta y la técnica se mantienen?
- ¿Cada escena se distingue claramente?
- ¿Hay errores recurrentes de composición o detalle?

Cambia **una variable por vez**: primero el prompt, después los ajustes o una LoRA compatible si hace falta.

### Usar un boceto común

Puedes usar **Imagen inicial · imagen a imagen** si quieres partir de una referencia:

1. Sube la imagen inicial.
2. Ajusta la transformación (`denoise`).
3. Genera unas pocas pruebas antes de ampliar.

La misma referencia se aplica a todas las entradas del lote. Un `denoise` bajo conserva más de ella. La imagen se ajusta mediante recorte central a las dimensiones elegidas.

Este flujo está disponible con ComfyUI y Automatic1111 / Forge; no está expuesto en el adaptador Qwen actual.

## 5. Lanza la serie completa

Cuando estés satisfecho, prepara **20–30 entradas por lote**, con nombres ordenados y el mismo bloque de estilo.

Para obtener varias propuestas de una escena, repite su prompt con nombres diferentes:

- `01 — Biblioteca — A`
- `01 — Biblioteca — B`
- `01 — Biblioteca — C`

Cada entrada genera un trabajo con su correspondiente semilla.

Una estrategia práctica consiste en generar **tres propuestas por obra** y seleccionar después una, en lugar de dar por buena automáticamente la primera.

## 6. Controla la cola

| Acción | Resultado |
|---|---|
| **Pausar cola** | Deja terminar el trabajo activo y pausa los siguientes. |
| **Detener actual** | Interrumpe el trabajo propio y pausa la cola. |
| **Editar ajustes pendientes** | Permite corregir la configuración de los trabajos que aún no han terminado. |

Para modificar los pendientes:

1. Pausa la cola.
2. Deja terminar o detén el trabajo activo.
3. Pulsa **Editar ajustes pendientes**.
4. Modifica las opciones necesarias.
5. Pulsa **Aplicar a pendientes**.
6. Pulsa **Retomar pendientes** cuando quieras continuar.

Las imágenes terminadas conservan sus parámetros y archivos. Al aplicar ajustes se mantienen las semillas y los negativos existentes de cada entrada. Aplicar los cambios no reanuda automáticamente la cola.

## 7. Revisa y selecciona los resultados

Abre **Mi galería → Álbumes JSON** o pulsa **Ver álbum de figuritas** desde el lote.

La descripción completa de cada resultado permite consultar:

- Prompt y negativo.
- Motor y modelo.
- Resolución, pasos, CFG y semilla.
- Parámetros guardados.

Desde las acciones disponibles puedes descargar o reutilizar los resultados.

Selecciona las imágenes atendiendo tanto a su calidad individual como a su coherencia con el resto de la colección.

## Primera sesión recomendada

1. Genera las tres imágenes del ejemplo.
2. Mide cuánto tarda cada una.
3. Revisa estilo, composición y errores.
4. Ajusta una variable por vez y repite una prueba pequeña.
5. Amplía a una colección de 20 imágenes cuando el resultado sea satisfactorio.

El lanzador Linux actual configura ComfyUI en CPU por defecto. Comprueba el motor activo antes de encargar una serie grande: el tiempo de generación puede variar considerablemente según el hardware y el modelo.

## Referencias del proyecto

- [Ajustes propios para lotes de imágenes](BATCH_IMAGE_CONTROLS.md)
- [Galería y álbumes](GALLERY_ALBUMS.md)
- [Controles de la cola](QUEUE_CONTROLS.md)
