"""Instalación y control de Episode II 1.0 RC1. Solo se instala sobre un perfil nuevo."""
from pathlib import Path
import sys,os,shutil,json,tempfile,re,subprocess,tomllib
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from conversion import convertir,PACKS
from motor import detectar,procesar,ID,MOD,herramienta,tiempos,origen
from medios import pedir,Incidencia
from lectura import huella,autenticar,desde_toc
NOMBRE='X2_Dogratish_1.0_RC1.zpk'
VER='1.0.0-rc.1'
def referencia():
    return json.loads((BASE/'ref.json').read_text(encoding='utf8'))
def entrega():
    root=BASE.parent
    lineas=(root/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    vistos=set()
    for ln in lineas:
        f,k=ln.split('  ',1)
        p=root/k
        pedir(p.resolve().is_relative_to(root) and k not in vistos and huella(p)==f,'entrega')
        vistos.add(k)
    pedir({'interno/instalar.py','interno/ref.json','INTEGRAR.cmd','CREAR_MOD.cmd','LEEME.txt'}<=vistos,'entrega')
def configuracion(perfil):
    cfg=perfil/'config/settings.toml'
    pedir(cfg.is_file(),'perfil')
    s=tomllib.loads(cfg.read_text(encoding='utf-8-sig'))
    f=s.get('files',{})
    pedir(f.get('mods',{}).get('x2','').strip()==ID,'activacion')
    ruta=f.get('data',{}).get('x2','')
    pedir(not ruta or Path(ruta).resolve()==(perfil/'data/x2').resolve(),'datos')
def validar_mod(perfil,ref):
    configuracion(perfil)
    mods=[p for p in (perfil/'mods/x2').glob('*.zpk') if p.is_file()]
    pedir(sum(huella(p) in (ref['rc1'],'b84d0468045b3d248d41f759019a59903505e053476dfd3154105ee20d009097') for p in mods)==1,'mod')
def verificar(perfil,ref,completo=True):
    validar_mod(perfil,ref)
    for i,k in enumerate(PACKS,1):
        p=perfil/'data/x2'/(k+'.zpk')
        pedir(p.is_file() and p.stat().st_size==ref['paquetes'][k]['bytes'],'paquetes')
        if completo:
            autenticar(p,ref['paquetes'][k])
            print('Paquete',i,'de 4 comprobado.',flush=True)
    if completo:print('CORRECTO. Episode II 1.0 RC1 activa. Cuatro paquetes verificados. El juego sigue cerrado.',flush=True)
def valores_iso(archivos,ref,raiz):
    rutas=sorted(archivos,key=lambda p:p.stat().st_size)
    pedir(len(rutas)==2,'discos')
    previo=None
    for n,p in enumerate(rutas,1):
        print('Comprobando el disco',n,'de 2',flush=True)
        r=ref['iso'][n-1]
        autenticar(p,r)
        with tempfile.TemporaryDirectory(dir=raiz) as tmp:
            with p.open('rb') as f:
                for k,(off,tam) in r['ficheros'].items():
                    if k.startswith('SLUS_') or k=='OV02.OVL':
                        pedir(k==Path(k).name and 0<tam<64*1024**2,'discos')
                        origen.copiar(f,off,tam,Path(tmp)/k)
            v=origen.programa_local(Path(tmp),n,ref)
            pedir(previo is None or v==previo,'edicion')
            previo=v
    return previo
def medir(tablas,archivos,res,ref):
    grupos=[]
    for p,r in zip(sorted(archivos,key=lambda p:p.stat().st_size),ref['iso']):
        with p.open('rb') as f:
            f.seek(r['base'])
            toc=f.read(r['toc'])
        grupos.append(desde_toc(toc,p,r['base']+r['toc'],r['cuerpo']))
    tiempos.informe(tablas,res,grupos)
    m=res['multimedia'];o=res['orden']
    pedir(m['videos_con_tabla']==46 and m['extras']==4 and not res['avisos_medios'] and
          not m['fuera_de_video'] and not m['texto_bloqueado_por_marca_anterior'] and
          not m['texto_despues_del_ultimo_cuadro'] and o['retrocesos_heredados']==5 and
          not o['retrocesos_introducidos'] and not o['con_demora_en_texto_posterior'],'tiempos')
    res['pendiente']='Revisión de cinco marcas heredadas. Se conservan los tiempos de los discos.'
def construir(z,perfil,raiz,archivos,valores,ref):
    pedir(detectar(z,ref)=='0.3.1 Windows','motor')
    res=dict(version=VER,paquetes=0)
    with tempfile.TemporaryDirectory(prefix='control_',dir=raiz) as tmp:
        tmp=Path(tmp)
        mod=tmp/MOD
        tablas=procesar(z,perfil,tmp,mod,ref,res,valores)
        pedir(huella(mod)==ref['rc1']==res['sha256_mod'],'mod')
        print('Comprobando tiempos y pistas sin reproducir medios.',flush=True)
        medir(tablas,archivos,res,ref)
        p=raiz/NOMBRE
        with p.open('xb') as f:f.write(mod.read_bytes())
        pedir(huella(p)==ref['rc1'],'mod')
    return res
def activar(perfil,raiz,ref):
    mod=raiz/NOMBRE
    pedir(huella(mod)==ref['rc1'],'mod')
    pedir(not (perfil/'config').exists() and not (perfil/'mods').exists(),'perfil_ocupado')
    (perfil/'config').mkdir()
    (perfil/'mods/x2').mkdir(parents=True)
    with (perfil/'mods/x2'/MOD).open('xb') as f:f.write(mod.read_bytes())
    with (perfil/'config/settings.toml').open('x',encoding='utf8') as f:
        f.write('[files.mods]\nx2 = "'+ID+'"\n')
    verificar(perfil,ref,False)
def informe(raiz,res):
    with (raiz/'resultado.json').open('x',encoding='utf8') as f:
        json.dump(res,f,indent=2,ensure_ascii=False)
    print('RC1 generada y comprobada. Se mantienen cinco marcas de tiempo de origen.')
    print('Resultado en',raiz.name,flush=True)
def iniciar(z,perfil,ref):
    pedir(detectar(z,ref)=='0.3.1 Windows','motor')
    verificar(perfil,ref,False)
    return subprocess.call([z/'zohar.exe','--data-dir',perfil,'--no-update-check'],cwd=perfil,
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def interfaz(accion):
    from tkinter import Tk, filedialog, messagebox
    w=Tk();w.withdraw()
    def ruta(valor):
        if not valor:raise KeyboardInterrupt
        return Path(valor).resolve()
    def carpeta(titulo):return ruta(filedialog.askdirectory(title=titulo,mustexist=True,parent=w))
    def elegir_perfil():
        p=ruta(filedialog.askopenfilename(title='Elegí main.zpk en Perfil / data / x2',filetypes=[('Datos principales','main.zpk')],parent=w))
        pedir(p.name=='main.zpk' and p.parent.name=='x2' and p.parent.parent.name=='data','perfil')
        return p.parents[2]
    ref=referencia()
    try:
        if accion=='comprobar':
            verificar(elegir_perfil(),ref)
            return 0
        z=carpeta('Carpeta completa de Project Zohar para Windows x64')
        pedir(detectar(z,ref)=='0.3.1 Windows','motor')
        if accion=='abrir':
            perfil=elegir_perfil()
            if not messagebox.askyesno('Episode II · 1.0 RC1','El gestor se abrirá en pantalla y puede emitir sonido. ¿Continuar?',parent=w,default='no'):return 0
            return iniciar(z,perfil,ref)
        archivos=[ruta(p) for p in filedialog.askopenfilenames(title='Elegí las dos ISO traducidas con Ctrl',filetypes=[('Discos ISO','*.iso')],parent=w)]
        if not archivos:raise KeyboardInterrupt
        if len(archivos)==1:archivos.append(ruta(filedialog.askopenfilename(title='Elegí la segunda ISO',filetypes=[('Discos ISO','*.iso')],parent=w)))
        pedir(len(archivos)==2 and len(set(archivos))==2,'discos')
        perfil=elegir_perfil() if accion=='crear' else None
        destino=carpeta('Elegí dónde crear la carpeta nueva de RC1. Usá una ruta corta')
        pedir(not destino.is_relative_to(z) and not destino.is_relative_to(BASE.parent) and
              (perfil is None or not destino.is_relative_to(perfil)),'destino')
    finally:w.destroy()
    raiz=Path(tempfile.mkdtemp(prefix='X2_RC1_',dir=destino))
    print('Carpeta nueva',raiz.name,flush=True)
    if accion=='integrar':
        perfil=raiz/'Perfil'
        valores=convertir(z,archivos,perfil,ref)
    else:valores=valores_iso(archivos,ref,raiz)
    res=construir(z,perfil,raiz,archivos,valores,ref)
    if accion=='integrar':
        activar(perfil,raiz,ref)
        verificar(perfil,ref)
        print('Podés iniciar el gestor desde ABRIR_GESTOR.cmd cuando quieras jugar.')
    else:print('El mod quedó en la carpeta nueva. No se instaló sobre el perfil seleccionado.')
    informe(raiz,res)
    return 0
def protegido(f):
    try:
        entrega()
        return f() or 0
    except KeyboardInterrupt:
        print('Operación cancelada. Conservá las carpetas anteriores.')
        return 2
    except Exception as e:
        clave=str(e) if isinstance(e,(Incidencia,ValueError)) and re.fullmatch('[a-z0-9_]{2,62}',str(e)) else 'archivos'
        print('REVISAR. Código de control',clave)
        print('Consultá INSTALACION.txt. Conservá tus discos, perfiles y partidas.')
        return 1
if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('integrar','crear','comprobar','abrir'):sys.exit(2)
    sys.exit(protegido(lambda:interfaz(sys.argv[1])))
