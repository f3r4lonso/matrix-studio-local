# Instalación local de este equipo (Linux)

## Abrir

Desde la raíz del proyecto:

```bash
./scripts/start-local.sh
```

Abre http://127.0.0.1:7880 y pulsa **Motores → Iniciar ComfyUI**.
Mantén la terminal abierta mientras generas.
También está disponible **Matrix Studio Local** en el menú de aplicaciones.

Selecciona **ComfyUI** y **epiCRealism-naturalSinVAE.safetensors**.
Para empezar: 512 × 512, 20 pasos, CFG 7 y una imagen por lote.
El modelo incluye VAE y su descarga se comprueba con tamaño y SHA256.

## Entorno

- Python 3.12 aislado en `Data/Engines/ComfyUI/venv`.
- ComfyUI y extensiones en los commits de `infrastructure.json`.
- PyTorch CPU, dependencias de ComfyUI y de Studio.
- Inventario exacto de paquetes en `Data/requirements-linux-installed.txt`.
- Modelos en `Data/Models`, datos personales en `Runtime`.
- El lanzador configura cuatro hilos CPU y escucha solo en localhost.

El equipo tiene dos AMD Navi 10 con aproximadamente 6 GB de VRAM cada
una, Intel i7-7700 y 16 GB de RAM. Esta instalación utiliza **CPU**:
las ruedas CUDA del instalador Windows no sirven para estas GPU.
Las memorias de ambas tarjetas no se suman automáticamente.
La generación será considerablemente más lenta que en una GPU compatible.

ComfyUI no tiene aceleración AMD: ROCm no soporta oficialmente Navi 10
(`gfx1010`). Para usar la GPU, ver **GPU AMD con Vulkan** más abajo.
Vídeo Wan y TRELLIS no se han habilitado ni descargado en esta instalación.

Para un futuro entorno GPU validado, el lanzador admite
`MATRIX_STUDIO_COMFY_CPU=0`. Cambiar esta variable por sí solo no instala
ni activa el soporte GPU.

## GPU AMD con Vulkan (recomendado)

ComfyUI sigue en CPU, pero las imágenes SD/SDXL pueden generarse en una
RX 5600 XT mediante `stable-diffusion.cpp` con Vulkan (driver RADV de Mesa).
Su `sd-server` ofrece la API de Automatic1111, así que Studio lo usa como
motor **Automatic1111 / Forge** en `http://127.0.0.1:7860`, sin cambios de código.

```bash
./scripts/start-sdcpp-vulkan.sh            # primera RX 5600 XT (vulkan0)
SDCPP_BACKEND=vulkan1 ./scripts/start-sdcpp-vulkan.sh   # la otra tarjeta
```

Después: **Motores → Actualizar conexión** y elegir **Automatic1111 / Forge**.
Medido con epiCRealism, 512 × 512, 20 pasos: unos 2,2 pasos/s, unos 14 s por
imagen, frente a unos 120 s en CPU. El registro queda en `Runtime/sdcpp-server.log`
si se lanza con `nohup … > Runtime/sdcpp-server.log 2>&1 &`.

Los binarios oficiales Linux + Vulkan requieren glibc 2.43 (Ubuntu 26.04) y no
arrancan en Ubuntu 25.10, así que se compila localmente:

```bash
sudo apt install build-essential cmake ninja-build git libvulkan-dev glslc spirv-headers vulkan-tools
git clone --depth 1 --recursive --shallow-submodules \
  https://github.com/leejet/stable-diffusion.cpp Data/Engines/StableDiffusionCpp/src
cd Data/Engines/StableDiffusionCpp/src
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DSD_VULKAN=ON
cmake --build build -j8
```

Versión compilada: commit `f93d45b`. Una imagen usa una sola tarjeta.

## Diagnóstico

```bash
Data/Engines/ComfyUI/venv/bin/python -m unittest discover -s MatrixStudio/tests -q
```

El registro del motor iniciado desde Studio está en `Runtime/comfyui.log`.
Las imágenes generadas se guardan en `Runtime/outputs`.

En esta instalación pasan 50 de 51 pruebas. La prueba
`test_pokemon_list_preserves_metadata_negative_and_file_order` falla con
`KeyError: 'numero'` en la importación de metadatos de lotes JSON.
La comprobación de dependencias (`uv pip check`) pasa.

Generación real comprobada desde la API de Studio: epiCRealism, 512 × 512,
20 pasos, CFG 7, semilla 42. Terminó correctamente en unos 120 segundos
por CPU y quedó guardada en la galería.
