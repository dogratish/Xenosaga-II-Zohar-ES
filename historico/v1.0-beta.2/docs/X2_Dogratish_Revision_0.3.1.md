# Xenosaga Episode II · Revisión de la beta 2

Project Zohar 0.3.1 para Windows · 19 de diciembre de 2026 · Uso privado

**Se mantiene la beta 2.** El mod pasó la comprobación de compatibilidad en aislamiento. El informe terminó con el estado «revisar» por cinco marcas de tiempo heredadas. Para decidir el paso a RC1 queda por confirmar si esos cinco subtítulos coinciden con las voces.

## Qué se comprobó

| Comprobación | Resultado |
| --- | --- |
| Identidad del mod | La huella informada coincide con la de la beta 2 original. |
| Carga en aislamiento | 4 paquetes comprobados, 0 errores y 0 conflictos. |
| Lectura y reversión | 524 recursos, 216 valores de programa y 592 campos revisados. Se verificó el retorno a la base. |
| Subtítulos | 46 tablas y 1.545 filas. Se conservaron los textos, el orden y los tiempos originales. |
| Límites de los videos | Ningún texto bloqueado ni previsto fuera del video. |
| Cambios de tiempo introducidos por la adaptación | Ninguno. Los cinco casos ya estaban en la fuente. |

## Por qué quedan cinco avisos

En los cinco casos, la marca de inicio de un subtítulo es anterior a la orden que borra el texto previo. El lector procesa ambas entradas en el orden del archivo. En la simulación, el nuevo texto entra en la actualización inmediatamente posterior al borrado. Ninguno de los cinco casos retrasa el texto siguiente.

| Caso | Tabla anónima | Retroceso en fotogramas | Tiempo estimado hasta la siguiente entrada |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 4 | 2,15 s |
| 2 | 2 | 5 | 2,15 s |
| 3 | 3 | 4.350 | 3,02 s |
| 4 | 4 | 345 | 4,59 s |
| 5 | 4 | 1.360 | 2,82 s |

El retroceso mide la diferencia entre dos marcas escritas en el archivo. **No indica cuánto se adelanta o atrasa la voz.** La última columna mide el intervalo simulado desde que el lector activa el texto hasta que procesa otra entrada. La duración en pantalla y la sincronía real siguen sin medirse.

Los recuentos y la huella coinciden con el cierre anterior en 0.3.0. Pasaron las 27 pruebas del kit. Para revisar los cinco patrones se hicieron 30 comparaciones con datos ficticios y dos controles, usando la lógica de lectura y avance de Zohar 0.3.1. Los resultados fueron iguales con y sin el ajuste de espaciado. No se abrió el juego ni se reprodujo contenido.

## Para jugar cuando quieras

Conservá el mod y el perfil en sus carpetas actuales. La comprobación no instaló nada. El archivo local `PARA_MAS_ADELANTE.txt`, junto al informe de compatibilidad, tiene el comando de PowerShell para abrir el lanzador con ese perfil y el mod. Evitá activar una segunda copia. No hace falta reconvertir los discos ni repetir la comprobación.

## Identificación de la copia revisada

- SHA-256 del ZPK según el informe de Windows — `12ccb6d61a492b1c02bf43ccdfcd09e4cdeb6871eaeb099d3ef134d92a142659`
- SHA-256 del informe de compatibilidad — `b35362edeba8c85c386a0a5980639119cd343fd676d9a8aabddd1bd0664802fd`

Traducción española de Jin Kisaragi (Jin) · Undub 1.1 de Fei · Adaptación de Dogratish con asistencia de IA
