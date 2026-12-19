# Episode II · Dictamen técnico privado

## Resultado del cierre de la beta 2

El control de 0.3.0 releyó cuatro paquetes, comprobó el ZPK y los 216 valores
del programa y comparó 46 tablas. En 1.545 filas se conservaron contenido y
marcas temporales. Hay 1.765 renglones y 1.347 filas con ajustes de espaciado.
El informe mantiene el estado «revisar» porque contó cinco transiciones en
las que el tiempo de una entrada es menor que el de la anterior. No identifica
las filas, su contenido ni el tamaño del salto.

Los 1.545 inicios visibles se encontraban dentro del número de imágenes de
sus videos. El control de la estructura ADX estéreo pasó para los 46 pares,
21 del primer disco y 25 del segundo. La fuente fue la preparación anterior.
Quedaron cuatro videos sin tabla del mismo nombre. El recuento no demuestra
que necesiten texto. Tampoco demuestra que estén vacíos o que tengan voces.

## Comparación de versiones

Se verificaron los cuatro archivos de distribución x86-64, para Linux y
Windows, usando el SHA-256 publicado en los metadatos de cada lanzamiento.
Las huellas y los informes anteriores se conservan en ESTADO.json.
El archivo x2.project.zpk coincide byte a byte en los cuatro casos. Por eso
el verificador comprueba los tres ejecutables por separado antes de indicar
qué versión se está usando.

En los árboles de código de games/x2 solo cambiaron convert/x2_model_forms.cpp
y src/main/xgl_font.c. El primero trata modelos. En el segundo se agregó una
condición para desactivar sombras y contornos si un mod lo solicita. Ni la
beta 2 ni la reconstrucción solicitan ese cambio. El lector de subtítulos,
el reproductor, el conversor principal, los formatos de texto y el lector de
campos se mantienen. Hay cambios fuera del directorio del episodio, incluidos
los de rutas para mods. Por eso también se hizo una comparación funcional.

## Pruebas realizadas en Linux

- Se ejecutaron los lectores compilados con las fuentes de cada versión sobre
  1.714 casos sintéticos y 777 fragmentos de los dos parches. Se comprobó el
  centrado de una tabla recuperada cuya huella coincide con la del disco.
  Los 34 eventos conservaron tiempos y contenido al quitar los controles
  añadidos de ancho. Las tres tablas de métricas usadas fueron artificiales.
- Se cotejaron 6.000 eventos artificiales por versión contra su lector C y
  18.000 avances por versión contra un recorrido pulso a pulso de la cola.
- Se creó un ZPK en 0.3.0 y se comprobó ese mismo archivo con las dos parejas
  oficiales de zconv y zmod de Linux. Se usaron dos discos sintéticos, las
  tablas del port y el mapeo privado ya verificado. Coincidieron en 524
  recursos, 216 valores y 592 campos y se comprobó el retorno a la base.
  Los cinco retrocesos simulados permiten probar el detector. Su distribución
  no revela nada sobre las cinco transiciones de la copia del usuario.
- Los cuatro paquetes generados en las dos conversiones de prueba resultaron
  idénticos. También se rechazó un ZPK modificado. Se probó por separado el
  lector de los 95 valores con los intervalos autenticados en los informes de
  los discos. Los 95 valores serializados de ambos coincidieron con la beta 2.
- Se probó la reconstrucción con carpetas sintéticas y los 95 valores
  verificados inyectados en el ensayo. La reubicación de imágenes se ensayó
  por separado en dos imágenes artificiales. La ejecución completa con las
  imágenes reales y los binarios de Windows requiere los archivos locales.

## Qué significa el diagnóstico temporal

El reproductor original usa el índice del fotograma, no una ordenación de
las marcas. En cada actualización toma como máximo una entrada pendiente.
En juegos sin pausa y con el video original, el primer pulso en que se alcanza
un índice se calcula redondeando hacia arriba el índice por 59,94 dividido
por la tasa de imágenes del video. Se impone luego al menos un pulso desde
la entrada previa. Si no se puede leer la tasa se calcula un intervalo entre
las tasas MPEG admitidas. No se trata de una medición de la pantalla.

Una entrada puede mostrar texto, contener solamente órdenes de formato o
limpiar el texto anterior. Si dos limpiezas se suceden fuera de orden, pueden
no cambiar nada visible. Si se retira un texto un pulso después de aparecer,
puede pasar inadvertido. El informe separa estos casos, registra la demora
posible del siguiente texto y comprueba si una marca posterior al último
fotograma impediría que avanzara la cola. Los identificadores de grupo solo
sirven para agrupar incidencias de una misma tabla, sin usar su nombre.
Los videos sin tabla se examinan por separado cuando hay datos multimedia.

Las pruebas son de estructura e interpretación. No acreditan lectura cómoda,
sincronía con las voces, idioma del audio, aspecto de los glifos, partidas,
cambio de disco ni compatibilidad con otros mods activos. Se mantienen sin
traducir los rótulos propios de PC que carecen de equivalente seguro de Jin.

## Repetir pruebas incluidas

Desde la carpeta del kit, con Python de 64 bits, se pueden ejecutar las
pruebas autocontenidas sin datos del juego ni conexión de red.

```
py -3 -I -B -S tecnico\pruebas.py
```

El CSV de clasificación usa las huellas de los identificadores y valores.
Las licencias de referencia figuran en esta carpeta. El lector parcial de
fuentes deriva del trabajo de Jessi Ray Godsibb para Episode II.

## Procedencia

- https://github.com/OpokXeno/project-zohar/releases/tag/0.3.0
- https://github.com/OpokXeno/project-zohar/releases/tag/0.3.1
- https://github.com/OpokXeno/project-zohar/compare/0.3.0...0.3.1
- https://github.com/JessiGodsibb/Xenosaga2PythonExtractor

En cada etiqueta se contrastaron games/x2/src/main/game_movie.c,
movie_player.c, xgl_font.c, los lectores de texto, base/services/fs/zpk.cpp,
base/services/video/zv_sfd.cpp y docs/guide/running.md.
