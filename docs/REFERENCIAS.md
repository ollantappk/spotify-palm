# Referencias y decisiones — 14 diciembre 2026

Implementación propia; no se copió código de los controladores de gestos consultados.

- [SpotifyCtrl](https://aescripts.com/spotifyctrl/): precedente de panel Spotify para AE;
  producto comercial con requisitos propios. No resuelve aquí webcam y aislamiento local.
- [FlickDJ](https://github.com/dragonblz/FlickDj): MIT; referencia de interacción por gestos.
  Su ruta API/fallback de teclas no se reutiliza.
- [Spotify-Gesture-Controller](https://github.com/vxhnu/Spotify-Gesture-Controller):
  referencia; no se incorporó código ni se presupuso licencia.
- [Windows GSMTC](https://learn.microsoft.com/en-us/uwp/api/windows.media.control.globalsystemmediatransportcontrolssession):
  identidad de origen, capacidades y resultado booleano de play/pause por sesión.
- [ISimpleAudioVolume](https://learn.microsoft.com/windows/win32/api/audioclient/nn-audioclient-isimpleaudiovolume):
  volumen de sesión, limitado a streams compartidos.
- [Endpoint volume](https://learn.microsoft.com/en-us/windows/win32/coreaudio/endpoint-volume-controls):
  diferencia con volumen global, que este proyecto no usa.
- [Pycaw](https://github.com/AndreMiras/pycaw), MIT: enumeración de sesiones Core Audio.
- [PyWinRT](https://pypi.org/project/winrt-Windows.Media.Control/3.2.1/), MIT: bindings Windows.
- [MediaPipe 0.10.21](https://pypi.org/project/mediapipe/0.10.21/), Apache-2.0:
  versión fijada con API Hands y modelos distribuidos en wheel Windows CPython 3.11.
- [Adobe CEP 12 cookbook](https://github.com/Adobe-CEP/CEP-Resources/blob/master/CEP_12.x/Documentation/CEP%2012%20HTML%20Extension%20Cookbook.md):
  panel AE, Node y mecanismo de instalación de extensiones de prueba.
- [PyInstaller](https://pyinstaller.org/en/stable/): build Windows en Windows;
  su licencia incluye excepción para distribuir aplicaciones empaquetadas.

Las bibliotecas y modelos conservan sus licencias. La descarga incluye inventario
con textos de licencia disponibles; los modelos de MediaPipe se empaquetan con su
paquete Apache-2.0. No se descargan modelos durante el uso normal.
