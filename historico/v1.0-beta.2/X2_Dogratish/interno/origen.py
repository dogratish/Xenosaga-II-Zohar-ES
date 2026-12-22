"""Generación local opcional. Las imágenes de entrada se abren solo en lectura."""
import csv
import tempfile
from pathlib import Path
from ajuste import sha, literal, csv_bytes, csv_leer, CAMPOS
from lectura import autenticar,indice
from medios import pedir

def programa_local(disco,n,ref):
    """Toma exclusivamente los intervalos ya comprobados en los dos programas de PS2."""
    ruta=[disco/('SLUS_208.92' if n==1 else 'SLUS_211.33'),disco/'OV02.OVL']
    fuentes=[p.read_bytes() for p in ruta]
    valores={}
    for k,(archivo,pos,m,digest,op) in ref['mapa'].items():
        valor=fuentes[archivo][pos:pos+m]
        pedir(len(valor)==m and sha(valor)==digest,'programa_ps2')
        valores[k]=valor
    pedir(len(valores)==95,'programa_incompleto')
    return valores

def texto_pc(valor,base,op):
    if op=='title':
        pedir(len(valor)==68 and valor.count(b'\x19\0\0\0\xa1')==2,'alineacion')
        return valor.replace(b'\x19\0\0\0\xa1',b'\x19\0\xa1')
    if op=='suffix':
        pedir(len(valor)<24 and base[23:24]==b'\0','sufijo')
        return valor.ljust(24,b'\0')+base[24:]
    if op=='prefix':
        pedir(len(base)>=56 and base[55]==0,'prefijo')
        return base[:56]+valor
    pedir(op=='copy','metodo_desconocido')
    return valor

def escribir_programa(base,ed,ref,valores):
    conteos=[]
    for tabla in ('menus','title'):
        nuevas=[]
        for fila in csv_leer(base/'text'/(tabla+'.csv')):
            k=sha((tabla+'\0'+fila['id']).encode())
            if k not in ref['mapa']:
                continue
            op=ref['mapa'][k][-1]
            raw=csv_bytes(fila['text']) if op in ('prefix','suffix') else b''
            valor=literal(texto_pc(valores[k],raw,op))
            pedir(sha(valor.encode())==ref['firmas_csv'][k],'programa_adaptado')
            nuevas.append(dict(fila,text=valor))
        conteos.append(len(nuevas))
        dest=ed/'text'/(tabla+'.csv')
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=CAMPOS)
            w.writeheader()
            w.writerows(nuevas)
    pedir(conteos==[93,2],'filas_programa')

def copiar(f,offset,largo,out):
    f.seek(offset)
    with out.open('xb') as w:
        while largo:
            parte=f.read(min(largo,8<<20))
            pedir(parte and w.write(parte)==len(parte),'copia_incompleta')
            largo-=len(parte)

def reubicar(f,base,toc,tam,limite,cantidad):
    # El índice de los discos parcheados puede apuntar a bloques situados fuera del grupo.
    pedir(len(toc)>0 and len(toc)==toc[0]*2048,'indice_de_disco')
    fin=len(toc)+tam
    pedir(fin%2048==0,'tamano_grupo')
    nuevo=bytearray(toc)
    cola=bytearray()
    cuenta=0
    for _,s,m,_,_,pos in indice(toc,True):
        pedir(s>=toc[0],'sector_invalido')
        if s*2048+m<=fin:
            continue
        off=base+s*2048
        pedir(0<m<=524288 and off+m<=limite and cuenta<cantidad,'referencia_externa')
        f.seek(off)
        datos=f.read(m)
        pedir(len(datos)==m,'objeto_incompleto')
        nuevo[pos:pos+3]=((fin+len(cola))//2048).to_bytes(3,'little')
        cola+=datos+bytes((-m)%2048)
        cuenta+=1
    pedir(cuenta==cantidad and all(s*2048+m<=fin+len(cola) for _,s,m,_,_ in indice(nuevo)),
          'reubicaciones')
    return bytes(nuevo),bytes(cola)

def montar_iso(p,n,dest,ref):
    r=ref['iso'][n-1]
    autenticar(p,r)
    archivos=r['ficheros']
    with p.open('rb') as f:
        for k,(off,largo) in archivos.items():
            pedir(Path(k).name==k and '/' not in k and '\\' not in k and off>=0 and
                  off+largo<=r['bytes'],'entrada_de_disco')
            if k in ('XENOSAGA.00','XENOSAGA.%d0'%n):
                f.seek(off)
                pref=k[:-1]
                siguiente,tam=archivos[pref+'1']
                pedir(siguiente==off+largo,'piezas_no_contiguas')
                toc,cola=reubicar(f,off,f.read(largo),tam,r['bytes'],4 if k.endswith('.00') else int(n==1))
                with (dest/k).open('xb') as w:
                    w.write(toc)
                if cola:
                    with (dest/(pref+'2')).open('xb') as w:
                        w.write(cola)
            else:
                copiar(f,off,largo,dest/k)

def validar_disco(d,n,ref):
    patron=ref['discos'][n-1]
    pedir({p.name for p in d.iterdir()}==set(patron),'carpeta_preparada_distinta')
    for k,r in patron.items():
        autenticar(d/k,r)

def convertir(entrada,salida,ref,conv):
    """No se toca un perfil anterior. Se procesa un disco por vez."""
    modo,rutas=entrada
    if modo=='iso':
        pedir(len(rutas)==2,'faltan_imagenes')
        rutas=sorted(rutas,key=lambda p:p.stat().st_size)
        pedir([p.stat().st_size for p in rutas]==[v['bytes'] for v in ref['iso']],'edicion_iso')
    else:
        pedir(modo=='carpetas' and len(rutas)==2,'faltan_carpetas')
    perfil=salida/'Perfil'
    j=perfil/'data'/'x2'
    j.mkdir(parents=True)
    valores=None
    for n,p in enumerate(rutas,1):
        print('  Comprobando y convirtiendo el disco',n,flush=True)
        with tempfile.TemporaryDirectory(prefix='trabajo_',dir=salida) as t:
            d=Path(t) if modo=='iso' else p
            if modo=='iso':
                montar_iso(p,n,d,ref)
            validar_disco(d,n,ref)
            actuales=programa_local(d,n,ref)
            pedir(valores is None or valores==actuales,'programas_diferentes')
            valores=actuales
            conv('convert',d,j)
    return perfil,valores
