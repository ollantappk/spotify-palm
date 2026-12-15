Primera versión de prueba de **Spotify Palm**, panel dentro de After Effects para Windows x64.

Descarga **SpotifyPalm-Windows-x64.zip**, extrae todo y sigue `README.md`. Incluye auxiliar, modelos, instalador y guía de prueba; no necesita instalar Python ni Node.

- Dos botones: activar/desactivar cámara y play/pause. Slider de volumen y selección de cámara dentro de AE.
- Palma sostenida: play/pause; pulgar arriba/abajo: volumen Spotify ±5 puntos. Una acción por gesto hasta retirar la mano.
- Control por sesión de Spotify: sin teclas multimedia globales ni cambios al volumen maestro/AE.
- Procesamiento local, sin grabación, telemetría ni envío de imágenes.

**Requisitos:** Windows 10 1809+/11 x64, AE 25.x–26.x (CEP 12), Spotify de escritorio reproduciendo en Este equipo y audio compartido. No es para Spotify web, Connect remoto, Mac o Windows ARM.

**Instalación de prueba:** panel y ejecutable sin firma comercial. `Install.cmd` explica y solicita habilitar el modo de desarrollo CEP 12 del usuario; este ajuste permite también otros paneles CEP 12 sin firma. Se conserva el valor previo. No desactives protecciones del equipo para instalar.

**Validación:** compilación y tests en GitHub Actions Windows; 32 tests de lógica, escenarios de transporte/panel, inferencia offline con modelo empaquetado, arranque/cierre del EXE y protección contra doble instancia. El ZIP contiene `packaged-self-test.json` con los resultados exactos de las llamadas Windows. **No probado físicamente con AE + webcam + Spotify**; esta descarga es para esa prueba con el compañero, no una garantía de ausencia de bugs.

Para feedback usa `docs/PRUEBA-WINDOWS.md`: incluye pasos cortos y qué contar por audio o en Issues. No se publicó ningún mensaje en Reddit.
