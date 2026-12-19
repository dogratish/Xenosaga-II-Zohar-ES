"""Lectura por bloques. Los identificadores internos no se usan como rutas en el equipo."""
import hashlib,struct
from medios import pedir,Incidencia
try:
    from compression import zstd
except ImportError:
    zstd=None

def descomprimir(datos):
    try:
        z=zstd.ZstdDecompressor()
        tope=8<<20
        buf=z.decompress(datos,max_length=tope)
        pedir(len(buf)<tope and z.eof and not z.unused_data,'indice_zpk')
        return buf
    except Exception:
        raise Incidencia('indice_zpk') from None

def huella(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4<<20),b''):
            h.update(b)
    return h.hexdigest()

def autenticar(p,r):
    pedir(p.is_file() and p.stat().st_size==r['bytes'] and huella(p)==r['sha256'],'origen_distinto')

def porciones(p,offset,tam):
    def abrir():
        with p.open('rb') as f:
            f.seek(offset)
            quedan=tam
            while quedan:
                datos=f.read(min(quedan,1<<20))
                pedir(datos,'lectura_truncada')
                quedan-=len(datos)
                yield datos
    return abrir

def sumar(tabla,nombre,archivo,offset,tam):
    clave=nombre[6:-4]
    pedir(clave not in tabla,'video_duplicado')
    tabla[clave]=porciones(archivo,offset,tam)

def desde_zpk(archivo,n,decodificar=descomprimir):
    tam=archivo.stat().st_size
    with archivo.open('rb') as f:
        cab=f.read(64)
        pedir(len(cab)==64,'cabecera_zpk')
        magic,ver,kind,_,pos,largo,total=struct.unpack_from('<4sIIIQQQ',cab)
        pedir((magic,ver,kind)==(b'ZPK1',1,1) and 0<total<10000 and
              64<=pos and pos+largo==tam and 0<largo<8<<20,'cabecera_zpk')
        f.seek(pos)
        blob=decodificar(f.read(largo))
    pedir(64*total<=len(blob),'directorio_zpk')
    tabla={}
    for i in range(total):
        clave,m,l,idx,cant,disco,flags=struct.unpack_from('<IIQQIII',blob,64*i+8)
        pedir(64*total<=clave and 0<m<=1024 and clave+m<=len(blob),'entrada_zpk')
        nombre=blob[clave:clave+m].decode('ascii','replace').lower().replace('\\','/')
        if not nombre.startswith('movie/') or not nombre.endswith('.sfd'):
            continue
        pedir(disco==n and flags&1 and 0<l<=tam and cant==(l+262143)//262144
              and idx+12*cant<=len(blob),'tabla_de_bloques')
        inicio=None
        for j in range(cant):
            off,t=struct.unpack_from('<QI',blob,idx+12*j)
            if inicio is None:
                inicio=off
            size=min(l-j*262144,262144)
            pedir(t==(size|0x80000000) and off==inicio+j*262144 and
                  64<=off and off+size<=pos,'bloques_de_video')
        sumar(tabla,nombre,archivo,inicio,l)
    pedir(tabla,'sin_indice_de_videos')
    return tabla

def nombre(viejo,registro):
    pedir(len(registro)>0,"registro_vacio")
    c=registro[0]
    if not c:
        pedir(0 in registro[1:],"nombre_sin_terminador")
        return registro[1:].split(b'\0',1)[0]
    a=len(viejo)-(c>>4)-1
    n=c&15
    pedir(a>=0 and n+1<=len(registro),"cambio_de_nombre_fuera_de_rango")
    return (viejo[:a]+registro[1:n+1]+viejo[a+n:]).split(b'\0',1)[0]

def indice(b,con_posicion=False):
    pos=1
    dirs=[]
    anterior=b''
    while pos<len(b) and b[pos]:
        f=b[pos]
        fin=pos+(f&63)
        pedir(pos<fin<=len(b),"longitud_toc_"+str(pos))
        if f&128:
            pedir(fin>=pos+3,"directorio_truncado")
            up=b[pos+1]
            pedir(up<=len(dirs),"profundidad_toc")
            if up:
                anterior=dirs[-up]
                del dirs[-up:]
            dirs.append(nombre(anterior,b[pos+2:fin]))
            pedir(len(dirs)<=64,"jerarquia_excesiva")
            anterior=b''
            pos=fin
        else:
            empaquetado=bool(f&64)
            end=fin+(10 if empaquetado else 7)
            pedir(end<=len(b),"cola_truncada")
            anterior=nombre(anterior,b[pos+1:fin])
            ruta=b'/'.join(dirs+[anterior])
            pedir(len(ruta)<256,"nombre_largo")
            sector=int.from_bytes(b[fin:fin+3],"little")
            size=int.from_bytes(b[fin+3:fin+7],"little")
            usize=int.from_bytes(b[fin+7:end],"little") if empaquetado else size
            item=(ruta.decode('ascii','replace').replace('\\','/').lower(),sector,size,usize,empaquetado)
            yield item+(fin,) if con_posicion else item
            pos=end

def desde_toc(toc,archivo,base,tam):
    pedir(toc and len(toc)==toc[0]*2048,'longitud_indice')
    tabla={}
    for clave,sector,size,_,_ in indice(toc):
        if clave.startswith('movie/') and clave.endswith('.sfd'):
            off=sector*2048-len(toc)
            pedir(0<=off and size>0 and off+size<=tam,'limite_de_archivo')
            sumar(tabla,clave,archivo,base+off,size)
    pedir(tabla,'sin_indice_de_videos')
    return tabla

