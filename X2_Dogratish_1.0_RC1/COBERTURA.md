# Episode II · Qué se comprobó en 1.0 RC1

La candidata mantiene los cambios de la beta.2 y conserva la traducción de Jin. Se probaron los dos discos USA ya traducidos para la Undub 1.1 con Project Zohar 0.3.1 en Windows x64.

## Datos y texto

| Área | Resultado |
|---|---|
| Comparación directa con la beta.2 | Coincidieron los 976 archivos seleccionados, incluidos 452 CSV. |
| Interfaz | Se comprobaron 216 valores. La adaptación incorpora 95 procedentes de los discos. |
| Campos | Se revisaron 592 y se recodificaron 325 para la lectura en PC. |
| Subtítulos | 46 tablas, 1.545 entradas y 1.765 renglones. En 1.347 entradas se ajustó el espaciado. El texto y los tiempos originales se mantuvieron. |
| Medios | Las 46 tablas tienen video asociado. Los inicios visibles están dentro de la duración. Hay cuatro videos adicionales sin tabla del mismo nombre. |
| Cronología | Cinco marcas heredadas retroceden en cuatro tablas. No se introdujeron retrocesos. El modelo de reproducción no detectó retrasos en el texto posterior por ese motivo. |

## Prueba directa de la RC1

Se realizaron seis ejecuciones independientes, con 8.997 cuadros de lógica en total. El motor informó cero errores y cero avisos. Se escribió y recuperó un autoguardado y se hizo lo mismo con un guardado manual en una ranura libre. Para abrir el menú de guardado se usó la opción de Zohar de guardar desde cualquier lugar. Cada carga se hizo desde un proceso nuevo y recuperó el destino esperado. Los archivos de prueba conservaron su contenido después de la carga.

Se compararon 18 muestras en 4:3 y 11 en 16:9 con las mismas muestras de beta.2. Coincidieron las 29 imágenes por su huella digital. Los dos casos elegidos incluyen la línea de mayor ancho previsto.

## Mediciones y compatibilidad de la beta.2

Las pruebas previas comprenden 41 ejecuciones en laboratorio, incluidas las de calibración. Se hicieron cuatro escrituras, ocho cargas y dos controles sin partida, con pruebas cruzadas entre la adaptación y la base. Se procesaron 482 mediciones en los dos formatos, incluidas repeticiones y fondos de control.

| Caso en la resolución original | Margen horizontal mínimo en 4:3 | Margen horizontal mínimo en 16:9 | Margen inferior mínimo |
|---|---:|---:|---:|
| Subtítulo de hasta 417 px | 47 px | 132 px | 54 px |
| Subtítulo de hasta 428 px | 41 px | 126 px | 56 px |
| Cambios estables de la interfaz de carga | 58 px | 143 px | 93 px |

Los subtítulos se midieron contra un fondo de control sin texto, con un umbral de 48 niveles de diferencia por canal. La interfaz se midió por diferencias repetibles con y sin la adaptación en seis instantes de cada formato. Los cambios quedaron al menos a 77 píxeles del borde superior. No se detectaron cortes en las muestras. Las cifras corresponden a imágenes de 512 × 448 y 682 × 448 antes del escalado final de la pantalla.

## Pendientes de una partida normal

Queda recorrer el juego completo y probar el cambio de disco al llegar, guardar desde un punto natural, revisar las demás pantallas y contrastar la sincronización con las voces. Los ensayos se hicieron sin salida de audio. Las cuatro pistas adicionales no permiten deducir por sí solas si requieren subtítulos. Las pruebas cubren la configuración indicada. No se ha certificado otra versión del motor ni el uso simultáneo con otros mods.
