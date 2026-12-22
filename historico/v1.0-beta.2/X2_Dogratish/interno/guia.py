def instrucciones(salida,z,perfil,mod):
    # Solo se escribe una ayuda local, sin abrir el lanzador.
    def literal(p):
        s=str(p)
        if any(c in s for c in "\n\r\x00\u2018\u2019\u201a\u201b\u201c\u201d"):
            raise ValueError()
        return "'"+s.replace("'","''")+"'"
    cmd="& "+literal(z/'zohar.exe')+" --data-dir "+literal(perfil)+" --mod "+literal(mod)
    with (salida/'PARA_MAS_ADELANTE.txt').open('x',encoding='utf-8-sig') as h:
        h.write("USO PRIVADO. Contiene rutas de tu equipo. No compartas este TXT.\n\n"
          "Cuando quieras jugar, copiá la última línea completa en PowerShell.\n"
          "Abre el lanzador con el perfil de la prueba y añade el mod a esa sesión.\n"
          "Elegí solo Episode II. Dejá desactivadas las demás versiones y evitá\n"
          "añadirlo dos veces. El juego empieza al tocar Play.\n"
          "Conservá las carpetas del perfil y del mod en sus rutas actuales.\n"
          "Para volver a la base, cerrá el lanzador y repetí el comando sin el tramo\n"
          "que empieza por --mod. El perfil conserva sus partidas y sus ajustes.\n\n"+cmd+"\n")

