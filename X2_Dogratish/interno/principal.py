"""Adaptación privada de Episode II. Solo invoca zconv y zmod de las distribuciones verificadas."""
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
import campos, guia, lectura, origen, tiempos
from medios import pedir, Incidencia

ID='dogratish-x2-jin-undub'
MOD=ID+'.zpk'
SUF='.exe' if sys.platform=='win32' else ''
MANIFIESTO='''id = "dogratish-x2-jin-undub"
name = "Episode II ES | Jin + Undub 1.1"
version = "0.3.1-beta.2"
game = "x2"
author = "Jin Kisaragi / Dogratish"
description = "Traducción de Jin Kisaragi. Undub 1.1 de Fei. Adaptación de Dogratish con asistencia de IA. Para Zohar 0.3.0 y 0.3.1. Uso privado."
'''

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

def usar_beta(b,p,ref):
    r=a.cargar(b/'beta2.json')
    pedir(r.get('estado')=='correcto' and r.get('version')=='0.3.0-beta.2' and
          r.get('sha256_mod')==ref['beta'],'informe_beta')
    pedir((b/MOD).is_file() and lectura.huella(b/MOD)==ref['beta'],'mod_distinto')
    a.validar_control(a.cargar(p/'control.json'),ref['control'])
    return b/MOD

def fuente_video(ref,perfil,entrada,opcional):
    if lectura.zstd is not None:
        try:
            grupos=[lectura.desde_zpk(perfil/'data'/'x2'/('disc%d.zpk'%n),n) for n in (1,2)]
            return 'conversion',grupos
        except (Incidencia,OSError,ValueError,RuntimeError,EOFError,OverflowError):
            pass
    if entrada is None:
        ruta=opcional()
        if not ruta:
            return 'omitida',None
        entrada=('preparacion',[Path(ruta)/('Disco_'+str(n)) for n in (1,2)])
    modo,paths=entrada
    grupos=[]
    if modo=='iso':
        for p,r in zip(sorted(paths,key=lambda p:p.stat().st_size),ref['iso']):
            with p.open('rb') as f:
                f.seek(r['base'])
                toc=f.read(r['toc'])
            grupos.append(lectura.desde_toc(toc,p,r['base']+r['toc'],r['cuerpo']))
    else:
        for n,d in enumerate(paths,1):
            t,m=[d/('XENOSAGA.%d%d'%(n,i)) for i in (0,1)]
            if modo=='preparacion':
                for p in (t,m):
                    lectura.autenticar(p,ref['discos'][n-1][p.name])
            grupos.append(lectura.desde_toc(t.read_bytes(),m,0,m.stat().st_size))
    return modo,grupos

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
        print('Generando una copia privada desde los dos discos',flush=True)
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
    pedir(valores is not None or inicial==ref['beta'],'cambio_de_mod')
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

def ejecutar(z,salida,ref,beta=None,perfil=None,entrada=None,opcional=lambda:None):
    res=dict(version='integracion.1',estado='incompleto',juego_iniciado=False,instalado=False,
             multimedia_reproducida=False,paquetes=0,modo='verificar' if entrada is None else 'reconstruir')
    try:
        res['paso']='herramientas'
        res['port']=detectar(z,ref)
        print('Versión comprobada',res['port'],flush=True)
        res['paso']='entrada'
        valores=None
        if entrada is None:
            mod=usar_beta(beta,perfil,ref)
            res['beta2_original']=True
        else:
            def convertir(op,*args):
                herramienta(z,'zconv',op,*args)
            perfil,valores=origen.convertir(entrada,salida,ref,convertir)
        with tempfile.TemporaryDirectory(prefix='privado_',dir=salida) as raiz:
            tmp=Path(raiz)
            if entrada is not None:
                mod=tmp/MOD
            tablas=procesar(z,perfil,tmp,mod,ref,res,valores)
            res['paso']='cronologia'
            print('Estudiando la cola de subtítulos sin reproducir nada',flush=True)
            tiempos.informe(tablas,res)
            try:
                modo,fuentes=fuente_video(ref,perfil,entrada,opcional)
                res['fuente_multimedia']=modo
                if fuentes is not None:
                    print('Comprobando las pistas y los videos adicionales',flush=True)
                completo=tiempos.informe(tablas,res,fuentes)
                if fuentes is not None and res['multimedia']['extras']!=4:
                    res['avisos_medios']['numero_de_videos_adicionales']=1
                    completo=False
            except (OSError,Incidencia,ValueError,IndexError) as e:
                res['multimedia_pendiente']=e.args[0] if isinstance(e,Incidencia) else type(e).__name__
                completo=False
            res['paso']='salida'
            if entrada is not None:
                destino=salida/MOD
                pedir(not destino.exists(),'destino_ocupado')
                mod.rename(destino)
                mod=destino
                res['mod_generado']=True
            pedir(lectura.huella(mod)==res['sha256_mod'],'mod_cambio_al_final')
        if SUF:
            try:
                guia.instrucciones(salida,z,perfil,mod)
            except (OSError,ValueError):
                res['guia_local']=False
        res.update(estado='correcto' if completo else 'revisar',paso='fin')
        res['alcance']='con_medios' if res['orden']['con_medicion_de_medios'] else 'sin_relectura_de_medios'
    except (Exception,KeyboardInterrupt) as e:
        msg=str(e)
        res['motivo']=msg if type(e) in (Incidencia,ValueError) and re.fullmatch(r'[a-z0-9_]{2,64}',msg) else type(e).__name__
    with (salida/'compatibilidad.json').open('x',encoding='utf-8') as f:
        json.dump(res,f,indent=2)
    print('Resultado',res['estado'],'|',salida.name,'/ compatibilidad.json')
    if 'compatibilidad_mod' in res and res['estado']!='incompleto':
        print('Mod verificado con',res['port'],'en aislamiento. Reversión correcta.')
        if 'orden' in res:
            print('Retrocesos ya presentes en los datos de origen',res['orden']['retrocesos_heredados'])
            print('Con texto adyacente',res['orden']['retrocesos_con_texto'])
            print('Con posible texto visible un solo pulso',res['orden']['previos_visibles_de_un_pulso'])
            if not res['orden']['con_medicion_de_medios']:
                print('Se usó la simulación de tiempos sin nueva lectura de videos.')
        if res['estado']=='revisar':
            print('Conservá tu mod. Para revisar el resultado basta con compatibilidad.json.')
    if 'motivo' in res:
        print('Motivo',res['motivo'])
    print('El juego no se abrió. No se instaló ningún mod.')
    return res

def main():
    import tkinter as tk
    from tkinter.filedialog import askdirectory,askopenfilename,askopenfilenames
    from tkinter.messagebox import askyesnocancel
    root=tk.Tk()
    root.withdraw()
    def informe(nombre,pregunta):
        f=askopenfilename(title=pregunta,filetypes=[('Informe',nombre)])
        if not f or Path(f).name.lower()!=nombre:
            return None
        return Path(f).resolve().parent
    def adicionales():
        print('Opcional. Elegí resultado.json junto a Disco_1 y Disco_2 o pulsá Cancelar para omitir los videos.',flush=True)
        return informe('resultado.json','Opcional. resultado.json junto a Disco_1 y Disco_2. Cancelar omite videos')
    try:
        opts={}
        if sys.argv[1:] == ['comprobar']:
            beta=informe('beta2.json','1. beta2.json original, junto al mod de la beta 2')
            if not beta:
                return 1
            perfil=informe('control.json','2. control.json en Prueba_... junto a data')
            if not perfil:
                return 1
            opts=dict(beta=beta,perfil=perfil,opcional=adicionales)
        elif sys.argv[1:] == ['reconstruir']:
            resp=askyesnocancel('Solo para preparar otra copia',
                'Se creará un perfil nuevo sin abrir el juego. Necesitás espacio libre para los datos.\n\n'
                'Sí = usar las carpetas Disco_1 y Disco_2.\nNo = usar las dos ISO de Jin para Undub 1.1.\n'
                'Cancelar = salir sin cambios.',default='cancel')
            if resp is None:
                return 1
            if resp:
                raiz=informe('resultado.json','Elegí resultado.json junto a Disco_1 y Disco_2')
                if not raiz:
                    return 1
                opts=dict(entrada=('carpetas',[raiz/'Disco_1',raiz/'Disco_2']))
            else:
                par=askopenfilenames(title='Seleccioná las dos ISO parcheadas con Ctrl',filetypes=[('Imágenes','*.iso')])
                if len(par)==1:
                    f=askopenfilename(title='Elegí la otra ISO de la misma edición',filetypes=[('Imágenes','*.iso')])
                    if not f:
                        return 1
                    par=(*par,f)
                if len(par)!=2:
                    print('Se necesitan dos imágenes.')
                    return 1
                opts=dict(entrada=('iso',[Path(p).resolve() for p in par]))
        else:
            return 1
        carpeta=askdirectory(title='Carpeta de Zohar 0.3.1 o 0.3.0 con zmod.exe y zconv.exe')
        if not carpeta:
            return 1
        z=Path(carpeta).resolve()
        if 'entrada' in opts:
            gib=shutil.disk_usage(BASE.parent).free/(1<<30)
            print('Espacio libre',int(gib),'GiB')
            if gib<15:
                print('Hay poco espacio disponible. La conversión podría quedar incompleta.')
        out=Path(tempfile.mkdtemp(prefix='Revision_' if 'beta' in opts else 'Nueva_',dir=BASE.parent))
        r=ejecutar(z,out,a.cargar(BASE/'ref.json'),**opts)
        return int(r['estado']!='correcto')
    finally:
        root.destroy()

if __name__=='__main__':
    try:
        sys.exit(main())
    except (Exception,KeyboardInterrupt):
        print('No se pudo completar la operación. Revisá espacio, permisos de escritura y Python.')
        sys.exit(1)
