# Xenosaga Episode II en español para Project Zohar

**Versión 1.0 RC1** · Windows x64 · Project Zohar 0.3.1

[Descargar el ZIP para PC](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/X2_Dogratish_1.0_RC1.zip) · [Notas de la versión](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/tag/v1.0-rc1) · [Guía de instalación](X2_Dogratish_1.0_RC1/INSTALACION.txt)

Preparé esta adaptación para poder jugar Xenosaga Episode II en español en PC con las voces en japonés. Partí de la traducción de Jin Kisaragi para la Undub 1.1 de Fei. Mi trabajo consistió en integrar los textos que Project Zohar gestiona por separado y ajustar el espacio entre las letras de los subtítulos sin cambiar lo que escribió Jin.

En el ZIP incluí las herramientas para generar el mod en tu equipo a partir de tus propios discos. Las ISO originales quedan intactas.

## Requisitos

- Los dos discos de la edición estadounidense en formato ISO, con la traducción española v1.0 de Jin Kisaragi para la Undub 1.1 de Fei ya aplicada.
- [Project Zohar 0.3.1 para Windows x64](https://github.com/OpokXeno/project-zohar/releases/tag/0.3.1), con la distribución completa en una carpeta independiente.
- Python 3.11 o posterior de 64 bits con Tcl/Tk. Hice las pruebas con Python 3.13.
- 20 GiB libres para la preparación inicial.

## Instalación

1. Extraé el [ZIP de la RC1](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1/X2_Dogratish_1.0_RC1.zip) en una carpeta nueva y cerrá Zohar.
2. Ejecutá `INTEGRAR.cmd`. Elegí la carpeta de Zohar 0.3.1, las dos ISO y una carpeta de destino vacía fuera del motor y del kit.
3. Esperá el mensaje **CORRECTO**. En la carpeta nueva `X2_RC1_…` vas a encontrar el perfil con la adaptación habilitada.
4. Para jugar, abrí `ABRIR_GESTOR.cmd`. Elegí Zohar y el archivo `Perfil/data/x2/main.zpk` de ese perfil. Confirmá que en Mods de Episode II figure una sola versión 1.0 RC1.

Si ya tenés una conversión compatible y querés generar únicamente el mod, usá `CREAR_MOD.cmd`. En la [guía de instalación](X2_Dogratish_1.0_RC1/INSTALACION.txt) explico cómo importar el archivo y cómo volver a tu perfil anterior.

## Cómo comprobar que funciona

Con el gestor cerrado, ejecutá `COMPROBAR.cmd` y elegí el mismo archivo `main.zpk`. Si aparece **CORRECTO**, el verificador encontró los cuatro paquetes y la RC1 activa. También preparé una [lista de pruebas sin spoilers](X2_Dogratish_1.0_RC1/PRUEBAS.txt) para que puedas comprobarla mientras jugás.

Podés verificar la descarga con el [SHA-256 del ZIP](SHA256SUMS.txt).

## Estado del proyecto

Comprobé los 1.545 subtítulos de las 46 tablas y conservé sus textos y tiempos. En la RC1 probé el guardado manual desde el menú de Zohar y el autoguardado. Cerré el juego y recuperé las dos partidas en ejecuciones nuevas. También comparé 29 muestras en 4:3 y 16:9 con las de la beta.2. Todas coincidieron.

Todavía me queda revisar cinco marcas de tiempo heredadas durante una partida normal, comprobar el guardado en un punto natural, contrastar las voces con los subtítulos y completar el cambio de disco.

[Qué probé y qué queda pendiente](X2_Dogratish_1.0_RC1/COBERTURA.md) · [Informe técnico](X2_Dogratish_1.0_RC1/TECNICO.md) · [Historial de cambios](CHANGELOG.md)

## Créditos

Quiero agradecerle a **Jin Kisaragi** por su traducción original al español y a **Fei** por la Undub 1.1. También agradezco al equipo de [Project Zohar](https://github.com/OpokXeno/project-zohar) por su trabajo en la versión de PC.

Soy **Dogratish**. Hice la adaptación a Project Zohar con asistencia de inteligencia artificial para las tareas técnicas y de programación. En [Créditos](X2_Dogratish_1.0_RC1/CREDITOS.txt) detallo las herramientas que usé y sus licencias.

Este es un proyecto independiente de Project Zohar. Tengo pendiente la autorización de Jin para compartir esta adaptación.
