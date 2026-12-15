# Prueba Windows y feedback (10–15 minutos)

Usa un proyecto de prueba de AE. Anota versión Windows, AE, Spotify (Store o descarga),
webcam, salida de audio y si Spotify usa Este equipo. No compartas claves ni tokens.

1. Instala y abre el panel. Deben verse dos botones, slider y estado de cámara apagada.
2. Reproduce Spotify y una previsualización con audio en AE. Desde el panel pulsa
   play/pause: solo Spotify debe cambiar. Comprueba que AE conserva foco y audio.
3. Ajusta el slider Spotify: comprueba el mezclador Windows. AE y el volumen general
   deben quedar iguales. El slider interno de Spotify puede no cambiar.
4. Activa cámara. Retira manos 0,7 s. Mantén palma 1,2 s: una sola acción. Mantén
   5 segundos más: ninguna repetición. Retira mano y repite para reanudar.
5. Pulgar arriba/abajo, mismo tiempo y rearme: pasos de 5 puntos, nunca fuera de 0–100.
   Prueba brevemente dos manos, puño y movimientos normales: no deben accionar.
6. Desactiva: se apaga el indicador de uso de cámara de Windows. Cierra/reabre panel:
   debe comenzar apagado. Cierra AE: no debe seguir usando cámara.
7. Cierra Spotify; prueba controles. Debe aparecer error, sin afectar AE. Reabre
   Spotify, reproduce una vez, vuelve a activar. No debe necesitar reiniciar AE.
8. Prueba cámara denegada/ocupada/desconectada. Debe informar error y detener gestos.
   No confundir cámara apagada en el texto con indicador físico: comprueba ambos.
9. Cambia altavoces/auriculares y repite volumen. Si no hay sesión compatible, debe
   informar error sin tocar volumen general. Spotify Connect remoto queda excluido.
10. Opcional: termina SpotifyPalmHelper desde Administrador de tareas. El panel debe
    mostrar Reintentar; al reintentar la cámara permanece apagada hasta activarla.

## Qué contarnos por audio o Issue

- “Probé versión 0.1.0 en Windows…, AE…, Spotify… y cámara…”.
- “Instaló / no instaló; el mensaje exacto fue…”.
- “Palma: acertó N de 10; falsos positivos: N; pulgar arriba/abajo…”.
- “El audio de AE quedó igual / pasó…”.
- “Al cerrar panel/AE, la cámara quedó…”.
- “CPU aproximada con y sin el panel, y si noté lentitud mientras editaba…”.

Pruebas automatizadas no reemplazan estos pasos. No se promete ausencia de bugs.
No grabes tu proyecto ni tu webcam para reportar si no quieres; basta el mensaje y pasos.
