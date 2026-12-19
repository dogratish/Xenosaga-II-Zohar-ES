# Xenosaga Episode II en español para Project Zohar

**Beta 2 · Uso privado · Windows x64**

Adaptación de Dogratish con asistencia de IA a partir de la traducción española de Jin Kisaragi (Jin) para la Undub 1.1 de Fei. Proyecto independiente.

## Instalación

1. Prepará en Project Zohar 0.3.1 los dos discos USA con la traducción de Jin v1.0 para la Undub 1.1 de Fei. Si ya tenés ese perfil convertido, conservá el perfil.
2. En [Releases](https://github.com/dogratish/Xenosaga-II-Zohar-ES/releases/tag/v1.0-beta.2), descargá el archivo **dogratish-x2-jin-undub.zpk**. Los ZIP automáticos de código fuente solo contienen las herramientas y la documentación.
3. Importá el ZPK en el gestor de mods y activá una sola copia para Episode II. Si usás el comando del perfil de prueba con `--mod`, omití la importación.
4. Para volver a la base, desactivá el mod o quitá el argumento `--mod` y su ruta. Conservá el perfil para mantener tus partidas.

## Estado

El mismo ZPK pasó la comprobación en aislamiento en 0.3.0 y 0.3.1. La etiqueta del repositorio identifica esta entrega y el manifiesto original del mod conserva su versión 0.3.0-beta.2. Quedan por verificar la presentación en partida y la sincronía de cinco entradas heredadas. La [revisión de Windows](docs/X2_Dogratish_Revision_0.3.1.md) actualiza el estado histórico que figura en el kit.

## Herramientas

El [kit de integración](X2_Dogratish/LEEME.txt) sirve para comprobar o reconstruir la adaptación en Windows con Python 3.10 o posterior de 64 bits. La reconstrucción genera un manifiesto distinto. Para reproducir las pruebas sin los discos, ejecutá desde la raíz del repositorio

```powershell
py -3 -I -B -S X2_Dogratish/tecnico/pruebas.py
```

## Créditos y alcance

- Traducción española de Jin Kisaragi y Undub 1.1 de Fei.
- Adaptación de Dogratish con asistencia de IA.
- [Project Zohar](https://github.com/OpokXeno/project-zohar) y [lector de Jessi Ray Godsibb](https://github.com/JessiGodsibb/Xenosaga2PythonExtractor). Se conservan los avisos de [Zohar](X2_Dogratish/tecnico/Licencia_Zohar.txt) y del [lector](X2_Dogratish/tecnico/Licencia_lector.txt).

El repositorio y la entrega son privados. No se incluyen discos. La autorización de publicación para Episode II sigue pendiente.
