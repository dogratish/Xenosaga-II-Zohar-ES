# Xenosaga Episode II en español para Project Zohar

**Versión 1.0 RC1** · Windows x64 · Project Zohar

[Descargar el mod listo para importar](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/Xenosaga_II_Zohar_ES_v1.0-RC1_Mod.zip) · [Descargar el integrador](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/X2_Dogratish_1.0_RC1.zip) · [Notas de la versión](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/tag/v1.0-rc1)

Adapté la traducción de Jin Kisaragi para jugar Xenosaga Episode II en español con la Undub 1.1 de Fei. Integré los textos de interfaz que Project Zohar gestiona por separado y ajusté el espaciado de los subtítulos. Conservé la redacción y los tiempos originales.

## ¿Qué archivo descargo?

Necesitás [Project Zohar para Windows x64](https://github.com/OpokXeno/project-zohar/releases) y los dos discos de la edición estadounidense con la traducción española v1.0 de Jin Kisaragi para la Undub 1.1 de Fei ya aplicada.

| Si ya tenés… | Descarga |
|---|---|
| Ambos discos traducidos y convertidos en un perfil compatible | [Mod listo para importar](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/Xenosaga_II_Zohar_ES_v1.0-RC1_Mod.zip). Incluí el ZPK y un LEEME. |
| Las dos ISO traducidas, todavía sin convertir | [Integrador](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/X2_Dogratish_1.0_RC1.zip). Prepara el perfil y deja la RC1 activada. |

## Instalar el mod en un perfil compatible

1. Extraé `Xenosaga_II_Zohar_ES_v1.0-RC1_Mod.zip`. Para importar el ZPK no necesitás Python.
2. Cerrá el juego. Si ya usabas una beta, guardá una copia del perfil y de tus partidas.
3. Abrí el gestor con el perfil de los discos traducidos. Elegí **Mods → Episode II → Add a mod → Add mod pack (.zpk)**.
4. Seleccioná `X2_Dogratish_1.0_RC1.zpk` de la carpeta que extrajiste. Si el gestor ofrece actualizar mi beta, reemplazá solo esa adaptación.
5. Dejá habilitada una sola versión de mi mod, la **1.0 RC1**. Iniciá el juego desde el mismo perfil.

Para desactivar mi adaptación, cerrá el juego y deshabilitala desde **Mods**. En el [LEEME del mod](LEEME.txt) explico cómo volver al perfil anterior.

## Preparar los discos con el integrador

Para usar el integrador necesitás Python 3.11 o posterior de 64 bits con Tcl/Tk y 20 GiB libres. El integrador solo acepta las herramientas oficiales de Zohar que pude verificar. Probé el asistente con Python 3.13. Extraé `X2_Dogratish_1.0_RC1.zip` en una carpeta nueva y cerrá Zohar.

Ejecutá `INTEGRAR.cmd`, elegí la carpeta de Zohar, las dos ISO y una carpeta de destino independiente. Cuando aparezca **CORRECTO**, la RC1 ya estará activa en el perfil nuevo. Usá `ABRIR_GESTOR.cmd` y seleccioná `Perfil/data/x2/main.zpk` de ese perfil. Solo necesitás instalar el mod una vez.

Si preferís generar el mod a partir de una conversión compatible, incluí `CREAR_MOD.cmd` en el integrador. En la [guía del integrador](X2_Dogratish_1.0_RC1/INSTALACION.txt) explico los requisitos y cómo resolver los problemas de instalación.

## Cómo comprobar que funciona

En el ZIP del integrador incluí `COMPROBAR.cmd`. Con el gestor cerrado, ejecutalo y elegí el archivo `Perfil/data/x2/main.zpk` del perfil preparado. El mensaje **CORRECTO** confirma que el verificador encontró los cuatro paquetes y la RC1 activa.

También preparé una [lista de pruebas sin spoilers](X2_Dogratish_1.0_RC1/PRUEBAS.txt) para cuando juegues. Podés verificar cualquiera de las dos descargas con las [huellas SHA-256](SHA256SUMS.txt).

## Estado del proyecto

Comprobé los 1.545 subtítulos de las 46 tablas y conservé sus textos y tiempos. En la RC1 probé el guardado manual desde el menú de Zohar y el autoguardado. Cerré el juego y recuperé las dos partidas en ejecuciones nuevas. También comparé 29 muestras en 4:3 y 16:9 con las de la beta.2. Todas coincidieron.

Todavía me queda revisar cinco marcas de tiempo heredadas durante una partida normal, comprobar el guardado en un punto natural, contrastar las voces con los subtítulos y completar el cambio de disco.

[Qué probé y qué queda pendiente](X2_Dogratish_1.0_RC1/COBERTURA.md) · [Informe técnico](X2_Dogratish_1.0_RC1/TECNICO.md) · [Historial de cambios](CHANGELOG.md)

## Créditos

Quiero agradecerle a **Jin Kisaragi** por su traducción original al español y a **Fei** por la Undub 1.1. También agradezco al equipo de [Project Zohar](https://github.com/OpokXeno/project-zohar) por su trabajo en la versión de PC.

Soy **Dogratish**. Hice la adaptación a Project Zohar con asistencia de inteligencia artificial para las tareas técnicas y de programación. En [Créditos](X2_Dogratish_1.0_RC1/CREDITOS.txt) detallo las herramientas que usé y sus licencias.

Mantengo esta adaptación como un proyecto independiente de Project Zohar.
