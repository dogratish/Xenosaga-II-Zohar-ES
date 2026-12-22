"""Preparación de los dos discos. El destino tiene que ser un perfil nuevo."""
from pathlib import Path
import hashlib,shutil,subprocess,tempfile
import origen
from medios import pedir
from volcado import preparar
from motor import detectar,herramienta
PACKS=('main','render','disc1','disc2')
def convertir(z,rutas,perfil,ref):
    pedir(detectar(z,ref)=='0.3.1 Windows','motor')
    pedir(not perfil.exists(),'perfil_ocupado')
    pedir(shutil.disk_usage(perfil.parent).free>=20*1024**3,'espacio')
    archivos=sorted(rutas,key=lambda p:p.stat().st_size)
    pedir(len(archivos)==2 and [p.stat().st_size for p in archivos]==[r['bytes'] for r in ref['iso']],'discos')
    perfil.mkdir()
    j=perfil/'data/x2'
    j.mkdir(parents=True)
    valores=None
    for n,p in enumerate(archivos,1):
        print('Comprobando los datos del disco',n,'de 2',flush=True)
        with tempfile.TemporaryDirectory(prefix='disco_',dir=perfil.parent) as temp:
            d=Path(temp)
            preparar(p,n,d,ref)
            copia=origen.programa_local(d,n,ref)
            pedir(valores is None or valores==copia,'edicion')
            valores=copia
            print('Convirtiendo el disco',n,'de 2',flush=True)
            herramienta(z,'zconv','convert',d,j)
            pedir((j/f'disc{n}.zpk').is_file(),'conversion')
    pedir({p.name for p in j.iterdir()}=={k+'.zpk' for k in PACKS},'datos')
    return valores
