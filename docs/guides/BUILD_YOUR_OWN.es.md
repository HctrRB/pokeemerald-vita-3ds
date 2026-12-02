# Compila tu propia VPK

Type: guide · Audience: players · Status: current
Verified against: `v0.6.2` · In English: [BUILD_YOUR_OWN.md](BUILD_YOUR_OWN.md)

> **En desarrollo y en pruebas.** Por favor, reporta los errores que encuentres (ver el final de esta guía).

Este repositorio no incluye los gráficos, sonidos ni datos binarios del juego, y no se
distribuyen VPK compiladas. Tú haces tu propia VPK a partir de tu copia del juego:

1. Usa un volcado limpio de 16 MiB de **tu cartucho de Pokémon Esmeralda**. El generador
   web admite inglés (`BPEE`), español (`BPES`), francés (`BPEF`) e italiano (`BPEI`).
   Para portugués de Brasil, carga un volcado inglés `BPEE` y selecciona la traducción.
2. Después descarga los archivos del juego de la decompilación
   [pret/pokeemerald](https://github.com/pret/pokeemerald) (a través de
   [pokeemerald-multiplatform](https://github.com/gradenGnostic/pokeemerald-multiplatform), la
   versión en la que se basa este port) y comprueba cada uno con `tools/assets/manifest.txt`.
3. Compila la VPK, y tú la instalas en tu PS Vita.

No compartas la VPK ni los archivos descargados: contienen datos del juego de Nintendo.

Versión en inglés: [BUILD_YOUR_OWN.md](BUILD_YOUR_OWN.md).

## Opción 1: Builder Web Online (recomendado)

Puedes generar tu VPK directamente desde cualquier navegador moderno (PC o móvil) en
**[hctrrb.github.io/pokeemerald-vita-3ds](https://hctrrb.github.io/pokeemerald-vita-3ds/)** sin
instalar nada (no necesitas VitaSDK, vitaGL, MSYS2 ni Python):

1. Abre el [Web VPK Builder](https://hctrrb.github.io/pokeemerald-vita-3ds/) y selecciona tu volcado
   limpio de 16 MiB de Pokémon Esmeralda `.gba`. Con `BPEE`, elige inglés o portugués de Brasil.
   Los otros cartuchos compatibles seleccionan su propio idioma. Tu ROM se procesa
   100 % en local dentro de tu navegador mediante WebAssembly y nunca se sube a ningún servidor.
2. Pulsa **Build VPK**. El builder valida el paquete limpio alojado `EmeraldVita-WebPayload.zip`,
   reconstruye los datos del juego, los assets voxel 3D, los sprites de la interfaz nativa y los
   seguidores HGSS opcionales desde tu ROM, y descarga `pokeemerald.vpk`.
3. Instala `pokeemerald.vpk` en tu PS Vita siguiendo el paso 3 de abajo.

Si prefieres compilar desde el código fuente en Windows, sigue los pasos de abajo.

## Qué necesitas

- Un PC con Windows 10 u 11, conexión a internet y unos 5 GB libres.
- Tu volcado de Pokémon Esmeralda (`.gba`, 16 MB).
- Una PS Vita con HENkaku o Ensō y VitaShell.

Todo lo demás (MSYS2, VitaSDK, Python, Git) lo instala el script.

## 1. Descarga el repositorio

Clónalo con Git:

```powershell
git clone https://github.com/HctrRB/pokeemerald-vita-3ds.git C:\Emerald\pokeemerald-vita-3ds
```

o, sin Git, usa **Code > Download ZIP** en GitHub y descomprímelo.

Ponlo en una carpeta cuya ruta **no tenga espacios ni tildes**, por ejemplo
`C:\Emerald\pokeemerald-vita-3ds`. Las herramientas de compilación no los soportan (el script lo
comprueba y se para), así que `C:\Users\Tu Nombre\Downloads\...` no sirve. Evita las carpetas
que sincroniza OneDrive (a menudo *Documentos* y *Escritorio*): la compilación escribe miles de
archivos y la sincronización puede bloquearlos.

## 2. Compila

Haz doble clic en **`build_all.bat`**, en la carpeta del repositorio. Una ventana te pide tu
`.gba`, y la consola se queda abierta al final con el resultado. (Si Windows avisa de que el
archivo viene de internet, elige *Más información > Ejecutar de todas formas*.)

O, desde PowerShell en la carpeta del repositorio:

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\build_all.ps1 -Rom "C:\ruta\a\esmeralda.gba"
```

Sirve cualquier ruta de la ROM, con espacios incluidos; sin `-Rom`, la ventana te la pide.

El script:

1. instala MSYS2 en `C:\msys64` si no está, y los paquetes que necesita la compilación;
2. instala VitaSDK en MSYS2 (`/usr/local/vitasdk`) y las librerías que usa el juego (vitaGL,
   SDL2) si no están;
3. comprueba tu volcado y descarga los archivos del juego (unos 9.000);
4. genera el atlas de la interfaz, compila las herramientas, convierte los archivos del juego y
   compila la VPK.

La primera vez descarga 1–2 GB y puede tardar 20–40 minutos; las siguientes, unos minutos. El
resultado es **`EmeraldVita.vpk`** en la carpeta del repositorio. Los pasos ya hechos se
saltan, así que puedes volver a ejecutarlo después de un fallo.

**Actualizar:** `git pull` (o vuelve a descargar el ZIP encima de la misma carpeta) y ejecuta
`build_all.bat` otra vez. La ROM solo se pide la primera vez: si una versión nueva necesita
otros archivos del juego, el script los descarga solo.

Para compilar otro idioma, añade `-Locale es`, `-Locale fr`, `-Locale it` o
`-Locale pt_br` al comando de PowerShell y pasa la ROM correspondiente con `-Rom`.
El portugués de Brasil usa un volcado inglés `BPEE`.

## 3. Instala

1. Copia `EmeraldVita.vpk` a la Vita (por USB o FTP con VitaShell).
2. En VitaShell, pulsa X sobre la VPK e instálala (en los ajustes de HENkaku tiene que estar
   activado *Enable unsafe homebrew*).
3. El juego aparece como **Emerald Vita**. Las partidas y los ajustes se guardan en
   `ux0:data/POKEVITA/`.

El juego necesita el compilador de shaders de la Vita, `ur0:data/libshacccg.suprx`. Si no lo
tienes, el juego lo dice en un mensaje en inglés (`The shader compiler ur0:data/libshacccg.suprx
is missing`) y se cierra: ejecuta una vez [ShaRKBR33D](https://github.com/Rinnegatamante/ShaRKBR33D),
que extrae el archivo por ti, y vuelve a abrir el juego.

Si quieres tu propio arte en el LiveArea, ponlo en `vita/sce_sys_custom/` con los mismos nombres
que en `vita/sce_sys/` (PNG indexados de 8 bits); se usa en lugar de las imágenes neutras.

## Errores frecuentes

| Mensaje | Solución |
|---|---|
| `This folder's path has spaces or special characters` | Mueve la carpeta del repositorio a una ruta sencilla, como `C:\Emerald\pokeemerald-vita-3ds`. |
| `Permission denied` / `Device or resource busy` al compilar | Suele ser OneDrive o un antivirus bloqueando archivos: saca la carpeta de OneDrive, o vuelve a ejecutar el script. |
| `Could not download MSYS2` / `MSYS2 did not install` | Instala MSYS2 a mano desde [msys2.org](https://www.msys2.org) en `C:\msys64` y vuelve a ejecutar el script. |
| `not a Pokémon Emerald dump` | El archivo no es una ROM de Pokémon Esmeralda o está dañado. Tiene que medir 16 MB. |
| `VitaSDK did not install` / `... is still missing after vdpm install` | Casi siempre es una descarga que falló: vuelve a ejecutar el script. Si no, mira [BUILD.md](BUILD.md#requirements-windows). |
| `vitaGL.h: No such file or directory` | Tu copia del script es anterior al arreglo que instala vitaGL: actualiza el repositorio (`git pull` o un ZIP nuevo) y vuelve a ejecutar `build_all.ps1`. |
| `la ejecución de scripts está deshabilitada en este sistema` | Lánzalo exactamente como arriba (`powershell.exe -ExecutionPolicy Bypass -File ...`). |

## Compilar a mano

El script hace estos pasos; puedes hacerlos tú en la consola *MSYS2 MINGW64*, desde la carpeta
del repositorio (`cd /c/Emerald/pokeemerald-vita-3ds`):

1. Paquetes y VitaSDK, una vez (los comandos exactos y los problemas típicos están en
   [BUILD.md](BUILD.md#requirements-windows)).
2. Los archivos del juego, una vez:
   ```sh
   ./fetch_assets.sh /c/ruta/a/esmeralda.gba
   ```
3. Las herramientas y los archivos del juego convertidos:
   ```sh
   make -f make_tools.mk -j8 CC="gcc -static" CXX="g++ -static"
   make -f vita/assets.mk -j8
   ```
4. La VPK: `./build_vita.sh` → `build-vita/pokeemerald.vpk`.

## Reportar errores

Este port **está en desarrollo y en pruebas**. Si algo falla, abre un *issue* en GitHub con la
plantilla *Bug report* e incluye:

- qué estabas haciendo y qué pasó (una foto de la pantalla ayuda);
- los archivos `perf_summary.txt`, `perf_frames.csv` y cualquier `*.log` de `ux0:data/POKEVITA/`;
- si se cerró el juego, el archivo `.psp2dmp` de `ux0:data/` (ver [DEBUGGING.md](DEBUGGING.md));
- el commit que compilaste (`git log -1 --oneline`);
- si falló la compilación, las últimas líneas que mostró el script.
