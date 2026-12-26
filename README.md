# Xenosaga Episode II en español para Project Zohar

**Paquete 1.0 RC1.2** · Windows x64 · Mod 1.0 RC1

[Descargar el asistente con el mod](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1.2/Xenosaga_II_Zohar_ES_v1.0-RC1.2_Asistente.zip) · [Todas las descargas](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/tag/v1.0-rc1.2) · [Guía en texto](LEEME.txt)

Adapté la traducción de Jin Kisaragi para jugar Xenosaga Episode II en español con la Undub 1.1 de Fei. Integré los textos de interfaz que Project Zohar gestiona por separado y ajusté el espaciado de los subtítulos. Conservé la redacción y los tiempos originales.

Personalicé el asistente de Episode II con un fondo y un ícono propios. Los integré en el ejecutable y organicé los controles para que las rutas y el progreso se lean con claridad. **Si ya jugás con la RC1, podés conservar tu instalación.**

## ¿Qué archivo descargo?

Necesitás [Project Zohar para Windows x64](https://github.com/OpokXeno/project-zohar/releases) y los dos discos de la edición estadounidense con la traducción española v1.0 de Jin Kisaragi para la Undub 1.1 de Fei ya aplicada.

| Tu situación | Descarga |
|---|---|
| Tengo las dos ISO de Jin o aparece el error -9 | [Asistente y mod en un ZIP](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1.2/Xenosaga_II_Zohar_ES_v1.0-RC1.2_Asistente.zip) |
| Ya convertí los dos discos traducidos en un perfil compatible | [Solo el mod con su LEEME](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1.2/Xenosaga_II_Zohar_ES_v1.0-RC1.2_Mod.zip) |
| Prefiero el método anterior con Python | [Integrador de la RC1](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1.2/X2_Dogratish_1.0_RC1.zip) |

## Preparar las dos ISO e instalar el mod

1. Extraé el [ZIP del asistente](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/download/v1.0-rc1.2/Xenosaga_II_Zohar_ES_v1.0-RC1.2_Asistente.zip) completo y ejecutá Preparar_ISO_Episode_II.exe.
2. Elegí las dos ISO de Jin en cualquier orden. Seleccioná una carpeta de destino y pulsá **Preparar copias**.
3. Cuando aparezca **Copias verificadas**, pulsá **Abrir carpeta**.
4. Abrí Episode II en Project Zohar. En un perfil nuevo, seleccioná **Disco 1 - Zohar.iso** y **Disco 2 - Zohar.iso** de la carpeta **Episode II - ISO para Zohar**. Esperá a que termine la conversión.
5. En **Mods → Episode II → Add a mod → Add mod pack (.zpk)**, importá **X2_Dogratish_1.0_RC1.zpk** del ZIP que extrajiste en el primer paso. Dejá activa solo mi adaptación 1.0 RC1. Si usabas una beta, dejala desactivada.

El asistente funciona localmente en Windows x64 con .NET Framework 4.5 o posterior. Reservá **9 GiB** para las copias, además del espacio que necesite Zohar. Para este método podés prescindir de Python, xdelta y el integrador.

## Si ya tenés un perfil compatible

Si venís de una beta, guardá una copia del perfil y las partidas. Extraé el ZIP del mod, cerrá el juego y seguí el paso 5 desde el gestor de ese perfil. Para volver atrás, cerrá el juego y desactivá la adaptación desde **Mods**.

## Si aparece el error -9

Volvé a elegir los discos desde la carpeta que creó el asistente. Si no reconoce los archivos, comprobá que tengas la edición indicada y la traducción aplicada en ambos discos. El asistente lee las ISO de origen, crea copias independientes y comprueba sus huellas SHA-256. Si el destino ya existe, elegí otra carpeta. Conservá los originales.

## Método alternativo con el integrador

Para usar el integrador necesitás Python 3.11 o posterior de 64 bits con Tcl/Tk y 20 GiB libres. El integrador solo acepta las herramientas oficiales de Zohar que pude verificar. Probé el integrador con Python 3.13. Extraé `X2_Dogratish_1.0_RC1.zip` en una carpeta nueva y cerrá Zohar.

Ejecutá `INTEGRAR.cmd`, elegí la carpeta de Zohar, las dos ISO y una carpeta de destino independiente. Cuando aparezca **CORRECTO**, la RC1 ya estará activa en el perfil nuevo. Usá `ABRIR_GESTOR.cmd` y seleccioná `Perfil/data/x2/main.zpk` de ese perfil. Solo necesitás instalar el mod una vez.

Si preferís generar el mod a partir de una conversión compatible, incluí `CREAR_MOD.cmd` en el integrador. En la [guía del integrador](X2_Dogratish_1.0_RC1/INSTALACION.txt) explico los requisitos y cómo resolver los problemas de instalación.

## Qué comprobé

Probé la nueva interfaz en Windows con archivos de prueba. Comprobé la selección de discos, el rechazo de datos incorrectos, la cancelación y el reintento. Conservé sin cambios el código de conversión y el ZPK de la RC1.

En la revisión anterior comprobé con las ISO reales que el asistente genera las mismas copias que probé dentro del juego con la RC1. Verifiqué el reconocimiento de ambos discos, el inicio de partida, el guardado manual y automático y la carga después de reiniciar. Coincidieron las 29 muestras visuales en 4:3 y 16:9. En mis pruebas no aparecieron errores ni avisos del motor.

La selección de disco se ensayó con partidas preparadas. Me queda probar el cambio natural de disco, completar el recorrido y contrastar los subtítulos con las voces. Hice las pruebas de conversión con las herramientas de consola de Zohar.

[Pruebas y límites del asistente](asistente/README.md) · [Cobertura de la RC1](X2_Dogratish_1.0_RC1/COBERTURA.md) · [Historial](CHANGELOG.md) · [Huellas SHA-256](SHA256SUMS.txt)

## Créditos

Quiero agradecerle a **Jin Kisaragi** por su traducción original al español y a **Fei** por la Undub 1.1. También agradezco al equipo de [Project Zohar](https://github.com/OpokXeno/project-zohar) por su trabajo en la versión de PC.

Soy **Dogratish**. Hice la adaptación a Project Zohar con asistencia de inteligencia artificial para las tareas técnicas y de programación. En [Créditos](X2_Dogratish_1.0_RC1/CREDITOS.txt) detallo las herramientas que usé y sus licencias.

Mantengo esta adaptación como un proyecto independiente de Project Zohar.
