"""Inspección de tiempos, paquetes MPEG y cabeceras ADX. Nunca reproduce contenido."""
import re
import struct
from fractions import Fraction

class Incidencia(Exception):
    """Los motivos solo pueden ser identificadores técnicos constantes."""

def pedir(test,motivo):
    if not test:
        raise Incidencia(motivo)

PREFIJO=b'\0\0\1'
IMAGEN=PREFIJO+b'\0'
SERIE=PREFIJO+b'\xb3'
TASAS=[None,Fraction(24000,1001),24,25,Fraction(30000,1001),30,50,Fraction(60000,1001),60]

def indice_pes(b,i,fin):
    while i<fin and b[i]==255:
        i+=1
    if i>=fin:
        return fin
    if b[i]&192==128:
        pedir(i+3<=fin,'cabecera_pes')
        i+=3+b[i+2]
    else:
        if b[i]&192==64:
            i+=2
        if i<fin:
            i+={2:5,3:10}.get(b[i]>>4,int(b[i]==15))
    pedir(i<=fin,'cabecera_pes')
    return i

def paquetes(bloques):
    # Mantener un posible inicio de paquete partido entre dos lecturas.
    resto=b''
    base=0
    for bloque in bloques:
        b=resto+bloque
        p=0
        while p<len(b):
            j=b.find(PREFIJO,p)
            if j<0:
                p=max(p,len(b)-2)
                break
            p=j
            if p+4>len(b):
                break
            tipo=b[p+3]
            if tipo==0xb9:
                return
            if tipo<0xba:
                p+=3
                continue
            if tipo==0xba:
                if p+14>len(b):
                    break
                fin=p+(14+(b[p+13]&7) if b[p+4]&192==64 else 12)
            else:
                if p+6>len(b):
                    break
                fin=p+6+int.from_bytes(b[p+4:p+6],'big')
            if fin>len(b):
                break
            if tipo in (0xe0,0xc0):
                ini=indice_pes(b,p+6,fin)
                if ini<fin:
                    yield tipo,base+p,b[ini:fin]
            p=fin
        resto=b[p:]
        pedir(len(resto)<65542,'paquete_pendiente')
        base+=p
    pedir(not (resto.startswith(PREFIJO) and len(resto)>3),'paquete_incompleto')

def adx(cab,total):
    pedir(len(cab)>=20 and cab[:2]==b'\x80\x00','firma_adx')
    ini=int.from_bytes(cab[2:4],'big')+4
    pedir(20<=ini<=len(cab) and cab[ini-6:ini]==b'(c)CRI','cabecera_adx')
    pedir(cab[4:8]==bytes([3,18,4,2]) and cab[19] not in (8,9),'formato_adx')
    tasa,muestras=struct.unpack_from('>II',cab,8)
    pedir(tasa and muestras,'muestras_adx')
    pedir(total>=ini+((muestras+31)//32)*36,'audio_corto')
    return Fraction(muestras,tasa)

def inspeccionar(bloques):
    cab=bytearray()
    total=cuadros=0
    previo=datos=b''
    tasa=primer_audio=None
    for t,pos,p in paquetes(bloques):
        if t==0xc0:
            if primer_audio is None:
                primer_audio=pos
            total+=len(p)
            if len(cab)<65540:
                cab.extend(p[:65540-len(cab)])
        else:
            if tasa is None:
                datos+=p
                i=datos.find(SERIE)
                if 0<=i<=len(datos)-8:
                    a=int.from_bytes(datos[i+4:i+8],'big')
                    k=a&15
                    pedir((a>>20) and ((a>>8)&4095) and 1<=k<=8,'serie_mpeg')
                    tasa=TASAS[k]
                    datos=b''
                else:
                    datos=datos[-7:]
            tramo=previo+p
            cuadros+=tramo.count(IMAGEN)
            previo=tramo[-3:]
    pedir(cuadros and tasa,'video_no_medido')
    pedir(primer_audio is not None,'sin_adx')
    pedir(primer_audio<(4<<20),'audio_tardio')
    sonido=adx(cab,total)
    video=Fraction(cuadros,1)/tasa
    return cuadros,sonido>video+Fraction(240000,59940),tasa

INICIO=b'$xx1,4;'
FIN=b'$xx1,8;'
TIEMPO=re.compile(rb'(\+?)(\d{1,6}(?::\d{1,6}){0,2})(?:[ \t]+(.*))?')
ORDEN=re.compile(rb'\$[^;\r\n]*;')

def eventos(bruto):
    primero=True
    reloj=0
    for linea in re.split(rb'\r\n?|\n',bruto.rstrip(b'\0')):
        if not linea or linea.startswith(b';'):
            continue
        if linea.strip().lower()==b'end':
            return
        m=TIEMPO.fullmatch(linea)
        pedir(m is not None,'formato_tiempo')
        numeros=[int(z) for z in m[2].split(b':')]
        marca=numeros[0]
        for factor,v in zip((60,30),numeros[1:]):
            marca=marca*factor+v
        reloj=marca+(reloj if m[1] else 0)
        pedir(0<=reloj<65535,'tiempo_fuera_de_16_bits')
        txt=m[3] or b''
        pedir(b'\x00' not in txt,'corte_de_texto')
        yield reloj,txt,primero and reloj==0
        primero=False
    raise Incidencia('fin_de_tabla_no_reconocido')

def cronologia(antes,despues,conteo):
    a,b=list(eventos(antes)),list(eventos(despues))
    pedir(a and len(a)==len(b),'cantidad_eventos')
    visibles=[]
    anterior=-1
    for (t,x,cab),(u,y,cab2) in zip(a,b):
        pedir((t,cab)==(u,cab2),'tiempos_modificados')
        cambio=x!=y
        pedir(not cambio or y==INICIO+x+FIN,'contenido_modificado')
        pedir(x.startswith(b'@')==y.startswith(b'@'),'visibilidad_modificada')
        visible=bool(ORDEN.sub(b'',x).strip())
        if visible:
            conteo['filas']+=1
            conteo['con_ajuste']+=int(cambio)
            conteo['lineas']+=x.count(b'\\n')+1
        pedir(visible or not cambio,'control_modificado')
        if cab:
            conteo['cabeceras_visibles']+=int(visible)
            continue
        if t<anterior:
            conteo['tiempos_descendentes']+=1
        if t==anterior:
            conteo['tiempos_repetidos']+=1
        anterior=t
        if visible:
            visibles.append(t)
    pedir(visibles,'sin_filas_temporizadas')
    conteo['tablas']+=1
    return visibles

