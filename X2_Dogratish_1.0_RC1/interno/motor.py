import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import ajuste as a
import campos, lectura, origen, tiempos
from medios import pedir, Incidencia

ID='dogratish-x2-jin-undub'
MOD=ID+'.zpk'
SUF='.exe' if sys.platform=='win32' else ''
MANIFIESTO='id = "dogratish-x2-jin-undub"\nname = "Episode II ES | Jin + Undub 1.1 | 1.0 RC1"\nversion = "1.0.0-rc.1"\ngame = "x2"\nauthor = "Dogratish"\ndescription = "Traducción de Jin Kisaragi. Undub 1.1 de Fei. Adaptación de Dogratish con asistencia de IA. Project Zohar 0.3.1."\n'

def detectar(z,ref):
    def leer(k):
        p=z/(k+SUF)
        pedir(p.is_file(),'faltan_herramientas')
        return lectura.huella(p)
    par={k:leer(k) for k in ('zmod','zconv')}
    versiones=[v for v,h in ref['herramientas'].items() if all(h[k]==val for k,val in par.items())]
    pedir(len(versiones)==1,'version_o_mezcla_de_herramientas')
    version=versiones[0]
    pedir(lectura.huella(z/'x2.project.zpk')==ref['proyecto'],'proyecto_distinto')
    pedir(leer('zohar')==ref['herramientas'][version]['zohar'],'lanzador_de_otra_version')
    return version

def herramienta(z,exe,op,*args):
    ok={'zconv':('convert','verify'),'zmod':('check','pack','extract')}
    pedir(op in ok.get(exe,()),'operacion_invalida')
    cmd=[z/(exe+SUF),op,*args]
    r=subprocess.run(list(map(str,cmd)),cwd=z,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE
         if op=='check' else subprocess.DEVNULL,stderr=subprocess.STDOUT,timeout=5400,
         creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    pedir(r.returncode==0,exe+'_'+op)
    if op=='check':
        pedir(re.search(rb'(?m)^0 errors, 0 conflicts\b',r.stdout),'conflicto_aislado')

def procesar(z,perfil,tmp,mod,ref,res,valores):
    j=perfil/'data'/'x2'
    (tmp/'mods').mkdir()
    def zm(accion,*args):
        herramienta(z,'zmod',accion,'--game','x2','--data-dir',tmp/'aislado','--mods-folder',
                    tmp/'mods','--pack',j/'main.zpk','--project-pack',z/'x2.project.zpk',*args)
    def abrir(dir,*opts):
        zm('extract','--raw',*opts,dir,'text/**',*a.PATRONES)
        return a.programa(dir),a.recursos(dir)
    for k in ('main','render','disc1','disc2'):
        herramienta(z,'zconv','verify',j/(k+'.zpk'))
        res['paquetes']+=1
        print('  Paquetes verificados',res['paquetes'],'de 4',flush=True)
    res['paso']='base'
    print('Comprobando los archivos originales de la conversión',flush=True)
    base,ed,activo,final=[tmp/k for k in ('base','ed','activo','final')]
    programa,brutos=abrir(base)
    pedir(programa==ref['base'],'programa_base')
    obj={k:v for k,v in brutos.items() if a.sha(k.encode()) in ref['objetos']}
    pedir(len(obj)==len(ref['objetos'])==524 and all(lectura.huella(v)==ref['objetos'][a.sha(k.encode())]
          for k,v in obj.items()),'edicion_de_origen')
    fuentes=[a.Font.from_bytes(obj['font%d.us'%x].read_bytes()) for x in (0,1)]
    informe={}
    cambios,glifos=a.preparar_tablas(base,obj,ed,ref,fuentes[0],informe)
    ancho=informe['espaciado']
    pedir(ancho['filas_ajustadas']==1347 and ancho['filas_leidas']==1545 and ancho['lineas_medidas']==1765
          and not ancho['riesgos_jin'] and not ancho['tablas_omitidas'] and not ancho['especiales_sin_cambio']
          and not ancho['filas_largas_sin_cambio'],'espaciado_distinto')
    res['ancho_maximo']=ancho['ancho_maximo_jin']
    especiales=set()
    esperados={}
    cuenta=Counter()
    for k,formato in campos.FORMATOS.items():
        raw=obj[k].read_bytes()
        val=campos.adaptar(raw,formato,cuenta)
        pedir(len(val)<0x30000,'limite_de_archivo')
        esperados[k]=val
        for _,_,v,_ in campos.recorrer(raw,formato):
            especiales.update(g for g in a.indices(bytes(x for x in v if x>=32 and x!=127),ref['ascii']) if 256<g<384)
    pedir(cuenta['campos']==cuenta['campos_comprobados']==592,'campos')
    for f in fuentes:
        c=a.inspeccionar(f,especiales|set(ref.get('celdas',[])))
        pedir(not c['sin_pixeles'] and not c['sin_metrica_propia'],'fuente')
    c=a.inspeccionar(fuentes[0],glifos)
    pedir(not c['sin_pixeles'] and not c['sin_metrica_propia'],'fuente_captions')
    if valores is not None:
        res['paso']='reconstruccion'
        print('Generando Episode II 1.0 RC1 desde los dos discos',flush=True)
        origen.escribir_programa(base,ed,ref,valores)
        for k,b in esperados.items():
            dst=ed/'files'/obj[k].parent.name/obj[k].name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(b)
        (ed/'mod.toml').write_text(MANIFIESTO,encoding='utf-8')
        zm('check',ed)
        zm('pack',ed,mod)
    res['paso']='relectura'
    print('Releyendo el mod en aislamiento y contrastando cada tabla',flush=True)
    inicial=lectura.huella(mod)
    pedir(valores is not None or inicial==ref['rc1'],'cambio_de_mod')
    zm('check',mod)
    res['errores_aislados']=res['conflictos_aislados']=0
    nuevo,datos=abrir(activo,'--with-mods','--mod',mod)
    pedir(nuevo==ref['activo'] and sum(nuevo[k]!=v for k,v in programa.items())==95,'tabla_del_programa')
    res.update(programa=len(nuevo),cambios_programa=95,campos_releidos=0,
               recodificados=cuenta['campos_recodificados'],subtitulos=tiempos.contadores())
    tablas={}
    for k,v in obj.items():
        origen_raw=v.read_bytes()
        b=datos[k].read_bytes()
        if k in esperados:
            pedir(esperados[k]==b,'recodificacion_distinta')
            res['campos_releidos']+=campos.verificar(origen_raw,b,campos.FORMATOS[k])
        elif k in cambios:
            a.verificar_ajuste(origen_raw,b,cambios[k])
            ruta='text/captions/'+v.stem+'.csv'
            a.comparar_tablas(base/ruta,activo/ruta,cambios[k])
        else:
            pedir(b==origen_raw,'recurso_no_previsto')
        if k.startswith('movie/en/') and k.endswith('.txt'):
            n,huella=ref['tablas'][a.sha(k.encode())]
            pedir(a.sha(origen_raw)==huella,'otro_disco')
            tablas[n,k[9:-4]]=tiempos.comparar(origen_raw,b,res['subtitulos'])
    c=res['subtitulos']
    pedir(len(tablas)==c['tablas']==46 and c['filas']==1545 and c['lineas']==1765 and
          c['con_ajuste']==1347 and res['campos_releidos']==592,'recuento')
    res.update(recursos=len(obj),recursos_sin_cambio=len(obj)-len(esperados)-len(cambios),
               contenido_y_tiempos_intactos=True)
    res['paso']='reversion'
    sin_mod,al_final=abrir(final)
    pedir(sin_mod==programa and all(v.read_bytes()==al_final[k].read_bytes() for k,v in obj.items()),'reversion')
    pedir(lectura.huella(mod)==inicial,'cambio_de_mod')
    res.update(reversion=True,compatibilidad_mod='verificada_en_aislamiento',sha256_mod=inicial)
    return tablas

