# Pixel art y estilo PS1 para Mago Infinito

Flujo: **generar con LoRA → quitar fondo → pixelar → retocar en Pixelorama**.

## 1. Generar en Matrix Studio (GPU)

Motor **Automatic1111 / Forge** (servidor Vulkan, ver `docs/LINUX_LOCAL.md`),
checkpoint **GhostMix**, 512 × 512, 25 pasos, CFG 7, `dpm++2m` + `karras`.
En **Ajustes avanzados → LoRAs del lote**:

| Estilo | LoRA (`Data/Models/Lora`) | Fuerza | Empezar el prompt con |
|---|---|---|---|
| Pixel art | `PixelArtRedmond15V-PixelArt-PIXARFK` | 1.0 | `pixel art, PixArFK, game sprite, solo,` |
| PS1 | `RW_PS1v1` | 0.9 | `ps1 style, low poly 3d game, solo, single character,` |

Personajes y criaturas: terminar con `simple flat gray background`.
Efectos: terminar con `pure black background` (necesario para `--luma`).
Negativo útil: `multiple characters, two characters, crowd, scenery, landscape, text, watermark`.
Para criaturas, describir el animal (`wild boar animal on four legs, quadruped`)
o los modelos lo convierten en un guerrero con armadura.

Origen y verificación (SHA256) de los LoRAs:
- PixelArt.Redmond 1.5 — Hugging Face `artificialguybr/pixelartredmond-1-5v-pixel-art-loras-for-sd-1-5`,
  `b770d01002510180cd03b5f8c8199fdb41d924c51d4980fc86298d0e4cdf7953`.
- PS1 graphics RW — Civitai modelo 55613, versión 60019,
  `3675b910f1c9472e662a4d055167c2c639f323064567734bab4144387cbb8e8c`.
  Licencia de Civitai: uso comercial permitido solo para las imágenes generadas.

Con el servidor Vulkan, Matrix Studio envía los LoRAs en el campo `lora` de la
API (stable-diffusion.cpp ignora las etiquetas `<lora:…>` del prompt).

## 2. Quitar el fondo

Entorno aislado en `Data/Engines/rembg/venv`; modelos en `Data/Models/BackgroundRemoval`.

```bash
R=Data/Engines/rembg/venv/bin/python
$R scripts/remove_bg.py imagenes/*.png -o sprites --trim 8          # personajes (isnet-anime)
$R scripts/remove_bg.py efectos/*.png -o sprites --luma             # efectos sobre fondo negro
```

`--luma` no usa IA: la transparencia sale del brillo, como los efectos del juego
dibujados con suma de luz. Con IA, los efectos mágicos se borran como si fueran fondo.

## 3. Pixelar

```bash
P=Data/Engines/ComfyUI/venv/bin/python
$P scripts/pixelize.py sprites/*_nobg.png -o final --mode pixel --size 96 --colors 24 --scale 1
$P scripts/pixelize.py sprites/*_nobg.png -o final --mode ps1   --size 160 --colors 0  --scale 1
```

- `pixel`: rejilla de `--size` px, paleta de `--colors` colores, `--dither` opcional.
- `ps1`: tramado 4×4 de PlayStation y color de 15 bits.
- La transparencia pasa a 1 bit para que los bordes sean nítidos.
- `--scale 4` genera una vista previa ampliada sin suavizado.

## 4. Retocar y animar en Pixelorama

Instalado en `~/.local/opt/Pixelorama` (v1.2.4, MIT), en el menú de aplicaciones.
Abrir el PNG de `final/`, corregir píxeles sueltos, igualar la paleta entre
fotogramas y exportar como **sprite sheet** para montar el atlas del juego.

## Ejemplos

- `mago-infinito/pixel/comparativa_pixel_ps1.png`: pixelado de las 9 imágenes de prueba.
- `mago-infinito/pixel/comparativa_loras.png`: LoRAs pixel y PS1 con GhostMix.
- `mago-infinito/pixel/sprites_en_mapa.png`: sprites sin fondo sobre `mapa1`.
