# Episode II · Informe técnico de 1.0 RC1

## Entorno de referencia

Windows x64, Project Zohar y Python 3.13 de 64 bits. El asistente requiere Python 3.11 o posterior con Tcl/Tk y usa la biblioteca estándar. Verifica las huellas de zconv, zmod, zohar y del paquete de proyecto. Las versiones anteriores del integrador se conservan como antecedentes.

## Preparación

Las dos ISO USA de referencia contienen la versión 1.0 de la traducción de Jin Kisaragi para Undub 1.1 de Fei. El integrador identifica el orden por tamaño, calcula SHA-256 durante la lectura y valida las porciones antes de llamar al conversor. Las referencias externas de los índices se resuelven en el espacio de trabajo temporal de cada disco. Cada perfil se crea en una carpeta nueva.

El generador obtiene por separado los 95 valores de interfaz de los dos discos. Compara cada intervalo con su huella y comprueba que coincida entre ambos. Conserva los fragmentos de control propios de PC donde hace falta. Las dos fuentes se revisan para comprobar que existan los signos y sus medidas. Se validan 592 campos, incluidos los 325 que necesitan recodificación.

## Subtítulos

Se calculan los avances de los signos con la fuente del juego. Los ajustes de ancho tienen apertura y cierre. Se coteja el contenido de cada entrada al quitar esos controles y se comprueban las marcas de tiempo originales, el orden y los saltos de línea. La medida máxima prevista de las líneas adaptadas es de 428 píxeles en la escala original.

Se revisan la asociación entre tablas y videos, los límites de los archivos y la secuencia de tiempos sin reproducir los medios. Cinco marcas heredadas retroceden en cuatro tablas. El modelo de lectura no encontró texto posterior demorado por ellas. La sincronización percibida con las voces requiere revisión en contexto.

## Empaquetado y validación

El identificador es dogratish-x2-jin-undub y la versión de manifiesto es 1.0.0-rc.1. El nombre visible incluye 1.0 RC1. Se conserva el identificador anterior para que el gestor reconozca la adaptación. La beta y la RC1 se usan en perfiles distintos.

El proceso contrasta cuatro paquetes de datos, 524 recursos seleccionados y 216 valores del programa. Comprueba las fuentes y el mod empaquetado con zmod en aislamiento, repite la extracción con la adaptación y verifica el retorno a la base sin ella. El resultado contiene cifras, sin transcripciones ni capturas. Las huellas que figuran en interno/ref.json identifican los datos validados.

La opción INTEGRAR prepara un perfil propio. CREAR_MOD lee un perfil previo y escribe únicamente en una carpeta de salida nueva. COMPROBAR valida los datos convertidos, la huella del mod y su selección en la configuración. ABRIR_GESTOR es el único acceso del paquete que inicia el gestor tras confirmación.

## Límites

La lista de comprobaciones de PRUEBAS.txt permite contrastar los resultados con una partida normal. COBERTURA.md detalla las muestras reales, las pruebas heredadas de beta.2 y las áreas pendientes. Los programas y licencias se entregan con el generador. Los datos construidos con los discos se conservan localmente.

Actualicé la descripción que muestra el gestor. La huella del ZPK cambió, pero comprobé que los archivos extraídos coinciden con los de la primera RC1. El verificador reconoce las dos presentaciones. Si ya tenés la RC1 instalada, podés seguir usándola.
