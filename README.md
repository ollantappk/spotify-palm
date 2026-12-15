# Spotify Palm — prueba para After Effects en Windows

Panel acoplable con **dos botones**: activar/desactivar gestos y play/pause.
Una palma abierta sostenida alterna Spotify; pulgar arriba/abajo cambia su volumen
por pasos de 5 puntos. Incluye slider de volumen y selector de cámara dentro de AE.

**Prototipo 0.1.0 para feedback, no producto validado en producción.**
Objetivo: Windows 10 1809+/Windows 11 **x64**, After Effects **25.x–26.x (CEP 12)**,
Spotify **de escritorio**, reproduciendo en **Este equipo**, webcam y salida compartida.
No requiere Spotify API, cuenta de desarrollador ni Premium por parte de este programa.
No funciona con el reproductor web, Spotify Connect remoto ni audio en modo exclusivo.
Compatibilidad física con AE/Spotify/webcam todavía pendiente de un probador Windows.

## Descargar e instalar

1. En [Releases](https://github.com/ollantappk/spotify-palm/releases), descarga
   **SpotifyPalm-Windows-x64.zip** (no “Source code”). Extrae todo el ZIP.
2. Cierra AE. Ejecuta **Install.cmd**, lee el aviso y confirma con **Y**.
   Instala solo para tu usuario. El prototipo usa el modo de desarrollo documentado
   de Adobe para cargar un panel sin firma; afecta a todos los paneles CEP 12 sin firma.
   No desactives antivirus ni protecciones de Windows para ejecutarlo.
3. Abre AE → **Ventana → Extensiones → Spotify Palm**.
4. Abre Spotify de escritorio, elige **Este equipo** y reproduce una canción una vez.
   Esto permite que Windows publique sus sesiones. Regresa a AE.
5. En el panel, prueba **Play / pause** y el slider. Después pulsa **Activar gestos**.
   La cámara empieza apagada y se enciende solo al activarla.

No necesitas instalar Python, Node ni MediaPipe. Los modelos están incluidos.
Ver [instalación, actualización y restauración](docs/INSTALACION.md).

## Gestos

| Gesto | Acción |
|---|---|
| Palma abierta, cinco dedos extendidos | Play/pause exclusivamente de Spotify |
| Puño con pulgar extendido hacia arriba | Volumen de Spotify +5 puntos |
| Puño con pulgar extendido hacia abajo | Volumen de Spotify −5 puntos |

Muestra **una mano completa**, cerca del centro y con buena luz. Mantén el gesto
**1,2 segundos** y retira todas las manos de la imagen **0,7 segundos** antes de repetir.
Empieza con las manos fuera de cámara. Mantener el gesto no repite acciones.
El detector es geométrico: puede fallar con ángulos extremos, oclusión o luz insuficiente.
El slider es un control alternativo accesible dentro del mismo panel.

**Desactivar** libera la cámara. Cerrar el panel/AE termina su auxiliar. Ocultarlo también lo detiene cuando CEP
notifica el cambio de visibilidad; al volver pulsa Reintentar y activa de nuevo.
Si el panel deja de responder, el auxiliar termina tras perder su señal de vida
(aproximadamente 8–11 s). Una petición ya enviada a Spotify puede terminar al desactivar.
No se inicia automáticamente con Windows ni se reactiva la cámara después de un error.

## Aislamiento y privacidad

- Play/pause usa Windows GSMTC y una lista exacta de identidades Spotify; no envía
  teclas globales ni cambia foco, timeline, volumen o audio de After Effects.
- Volumen usa `ISimpleAudioVolume` de una sesión cuyo proceso es `Spotify.exe`.
  No usa volumen del dispositivo. Se vuelven a enumerar las salidas en cada cambio.
  Si hay varias sesiones activas ambiguas, se rechaza la operación.
- Este volumen es el del mezclador de Windows: puede no mover el slider interno
  de Spotify y persiste como un ajuste de aplicación. No se restaura automáticamente.
- Frames en memoria, sin grabación, sin subida de imágenes, sin telemetría y sin
  servidor HTTP. El panel y auxiliar se comunican por pipes locales privados.
- No se registra título de canción ni cuenta Spotify. Los errores aparecen en el panel.

## Estado de validación

El workflow Windows compila, prueba la inferencia con el modelo incluido y comprueba
el arranque/cierre del ejecutable. Los tests automatizados cubren lógica de gestos,
ausencia/duplicados de Spotify, aislamiento del volumen, cambio de salida, fallos de
cámara/modelo y transporte del panel. **Eso no equivale a una prueba física completa**.
Consulta [Actions](https://github.com/ollantappk/spotify-palm/actions) y el archivo
`packaged-self-test.json` de la descarga para ver el resultado del paquete.

Antes de usarlo mientras editas un trabajo importante, ejecuta la
[prueba Windows de 10 minutos](docs/PRUEBA-WINDOWS.md).
Feedback por [Issues](https://github.com/ollantappk/spotify-palm/issues) o por audio
al compañero que te compartió el enlace; la app no graba ni envía ese audio.

## Desarrollo y compilación

En Windows x64 con Python 3.11.9 y Node 22:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-build.txt
$env:PATH = "$PWD\.venv\Scripts;" + $env:PATH
./scripts/build.ps1
```

La compilación produce `release/SpotifyPalm-Windows-x64.zip` y su SHA-256.
`BUILD-DEPENDENCIES.txt` dentro del ZIP registra todas las versiones resueltas.
No es una promesa de ZIP idéntico bit a bit: timestamps y runner pueden variar.
Los tests de lógica se ejecutan también en Mac/Linux:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
node tests/test_client.js
```

Código propio MIT. Dependencias y licencias se incluyen en la descarga como
`THIRD-PARTY-LICENSES.json` y `THIRD-PARTY-NOTICES/`. [Referencias y decisiones](docs/REFERENCIAS.md).
Proyecto independiente, sin afiliación con Spotify ni Adobe.
