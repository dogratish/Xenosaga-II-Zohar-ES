# Asistente opcional para Episode II

Te recomiendo probar primero la [instalación directa](../README.md#instalación-directa). Conservé el asistente para quienes todavía encuentren el error -9 al convertir las ISO traducidas.

Preparé este asistente para mi adaptación de la traducción de Jin Kisaragi, que publico con su autorización.

Incluí el código fuente para que puedas revisar y compilar la herramienta. En Windows x64, con el compilador de .NET Framework y las bibliotecas de Windows Forms instaladas, ejecutá COMPILAR.cmd desde esta carpeta. Dejá Fondo.jpg y Aplicacion.ico junto a los archivos de código. La compilación incorpora ambos recursos y genera Preparar_ISO_Episode_II.exe. El compilador clásico puede producir ejecutables con identificadores diferentes entre compilaciones.

La aplicación trabaja localmente. Lee las ISO de origen sin permiso de escritura, comprueba el SHA-256 mientras copia e introduce los ajustes de estructura únicamente en las copias temporales. Vuelve a leer cada copia completa y la compara con la salida prevista. Publica la carpeta de destino solo cuando ambas pasan la validación. En caso de cancelación o error retira sus archivos temporales. Si se interrumpe el equipo, ignorá las carpetas parciales que empiezan por .preparando-.

En Discos.cs incluí las medidas, las huellas de referencia y las instrucciones de copia. Cada bloque procede del disco de quien usa la herramienta. No incluí imágenes ni archivos extraídos del juego en estas fuentes. Las dos ISO tienen que coincidir exactamente con las de referencia. Otros parches, ediciones, carpetas o imágenes comprimidas quedan fuera de la prueba.

## Imágenes que comprobé

| Disco | SHA-256 de entrada | SHA-256 de salida |
|---|---|---|
| 1 | f4fe004ceb690f94ede9a3f95082f1d62ddd691b49062fc8bce7485216870456 | 9e78637db8645fe3389711c863607754266c314b8ceccdb2a1230af8406d4495 |
| 2 | 8036a9865d964cee569274b5022582e30c5d1e2e01f6f947aca73c3f8caa2a08 | fbb137fc6c7dda53666cdf787906bb1e009b22f5ca45337a9886bb1026e8c144 |

## Pruebas de la interfaz y la conversión

Probé la nueva interfaz en Windows con archivos de prueba. Comprobé la selección de discos, el rechazo de datos incorrectos, la cancelación y el reintento. Conservé sin cambios el código de conversión y el ZPK de la RC1.

En la revisión anterior comprobé con las ISO reales que el asistente genera las mismas copias que probé dentro del juego con la RC1. Verifiqué el reconocimiento de ambos discos, el inicio de partida, el guardado manual y automático y la carga después de reiniciar. Coincidieron las 29 muestras visuales en 4:3 y 16:9. En mis pruebas no aparecieron errores ni avisos del motor.

Probé la selección de disco con partidas preparadas. Me queda probar el cambio natural de disco, completar el recorrido y contrastar los subtítulos con las voces. Hice las pruebas de conversión con las herramientas de consola de Zohar.

SHA-256 del ejecutable distribuido en el ZIP del asistente

4e7793a5460750eadeb42b28eae0ab46f8eabede2d9cc52e7435c41642ffa26e
