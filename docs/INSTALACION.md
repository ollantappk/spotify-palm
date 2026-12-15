# Instalación y límites

Esta versión declara AE 25.x y 26.x, CEP 12, solo Windows x64. Adobe documenta
CEP 12 desde AE 25.0; una declaración de manifest no demuestra compatibilidad física
con cada versión. AE 24 y anteriores quedan fuera de esta prueba.

## Qué cambia Install.cmd

Copia la carpeta `panel` (incluido el auxiliar) a:
`%APPDATA%\Adobe\CEP\extensions\org.ollantappk.spotify-palm`.

Guarda el valor previo en `previous-debug-mode.json` y establece
`HKCU\Software\Adobe\CSXS.12\PlayerDebugMode` (String) a `1`.
Esto habilita **todos** los paneles CEP 12 sin firma de ese usuario.
Es el mecanismo de desarrollo documentado por Adobe para prototipos. El instalador
pide consentimiento antes. No requiere administrador ni cambia políticas de PowerShell.
El EXE tampoco está firmado comercialmente. Si Windows o la política del equipo lo
bloquea, no desactives protecciones: informa el bloqueo al responsable del equipo.

## Si no aparece

Cierra y abre AE. Comprueba versión 25/26 y ruta de instalación. Busca
Ventana → Extensiones (el nombre puede variar con el idioma).
Verifica que no exista una carpeta extra `panel/panel` y que el antivirus no haya
puesto el auxiliar en cuarentena. Comparte el mensaje exacto; no lo ignores.

## Actualizar

Cierra AE y espera al menos 12 segundos. Renombra la carpeta instalada a un nombre
fuera de `CEP/extensions`, conservándola como respaldo; luego ejecuta Install.cmd
con el ZIP nuevo. El instalador se niega a sobrescribir una carpeta existente.
Conserva el primer `previous-debug-mode.json` para conocer el estado previo original.

## Desinstalar/restaurar manualmente

Cierra AE y espera 12 segundos. Mueve la carpeta instalada fuera de `CEP/extensions`.
No hay servicio, tarea programada ni entrada de inicio que quitar.
Si quieres revertir el modo de desarrollo y no lo necesitan otros paneles, revisa
`previous-debug-mode.json`: si `existed` era true, restaura el valor `value` de
PlayerDebugMode en el Editor del Registro; si era false, elimina únicamente ese valor.
No elimines la clave CSXS.12 ni otros ajustes. Reinicia AE.

## Cámara o audio no disponibles

Permite la cámara para aplicaciones de escritorio en Configuración de Windows.
Cierra otra app que la esté ocupando o cambia el índice en el panel (0 suele ser
la integrada). La desconexión obliga a activar de nuevo.

Abre Spotify desktop y reproduce una vez en Este equipo. Las salidas se enumeran de
nuevo en cada cambio de volumen; una salida que desaparece puede producir un error
visible. Exclusivo/Connect/sesión inexistente no tienen fallback global.
No se puede distinguir con certeza “modo exclusivo” de “sin sesión” por mera ausencia:
el mensaje ofrece ambos motivos y la operación no modifica otros programas.
