"""Espaciado. Relación de cada fila editable con el texto binario que usa el juego. No abre el juego."""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from fuente import Font, xs2_cell, us_two_byte

CMD = b'$xx1,4;'
FIN = b'$xx1,8;'
EXTRA = len(CMD)+len(FIN)
CAMPOS = ('id','context','original','text')
PATRONES = ('movie/en/*.txt','cf/en/*.sbl','model/map/en/*.sbl','yosikawa/*.txd',
            'font*.us','iwase/*.txt','yamamoto/batdat.us','yajima/synopsis/01.jpg')
def sha(b):
    return hashlib.sha256(b).hexdigest()

def validar(cond, mensaje='datos_distintos'):
    if not cond:
        raise ValueError(mensaje)

def cargar(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def csv_leer(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f,strict=True)
        validar(tuple(r.fieldnames or ())==CAMPOS,'esquema_csv')
        filas=list(r)
    validar(len({v['id'] for v in filas})==len(filas) and
            all(v['id'] and v['original']==v['text'] and None not in v for v in filas),'tabla_invalida')
    return filas

def programa(p):
    ed={}
    for t,n in (('menus',182),('title',34)):
        filas=csv_leer(p/'text'/(t+'.csv'))
        validar(len(filas)==n,'cantidad_de_filas')
        for v in filas:
            k=sha((t+'\0'+v['id']).encode())
            validar(k not in ed,'id_duplicado')
            ed[k]=sha(v['text'].encode())
    return ed

def recursos(p):
    f=p/'files'
    rr={}
    for x in f.rglob('*'):
        if x.is_file():
            k=x.relative_to(f).as_posix().lower()
            validar(k not in rr,'ruta_duplicada')
            rr[k]=x
    return rr

def validar_control(ctrl,patron):
    validar(all(type(ctrl.get(k)) is type(v) and ctrl[k]==v for k,v in patron.items()),
            'se_requiere_control_correcto')

def csv_bytes(s):
    # Solo secuencias inequívocas de la codificación de zmod.
    b=s.encode('ascii')
    validar(b'{' not in re.sub(rb'\{[a-fA-F0-9]{2}\}',b'',b),'escape')
    return re.sub(rb'\{([a-fA-F0-9]{2})\}',lambda m:bytes([int(m[1],16)]),b)

def indices(b,tabla):
    i=0
    while i<len(b):
        a=b[i]
        validar(32<=a and a!=127,'control')
        if a<128:
            yield tabla[a-32]
        elif i+1<len(b) and us_two_byte(a,b[i+1]):
            yield xs2_cell(a,b[i+1])
            i+=1
        else:
            yield a+128
        i+=1

def avance(g,metricas,ancho):
    if g>=384:
        return 19
    iz,de=metricas[g]
    if not iz:
        return ancho+1
    validar(0<iz<=de<=19,'metrica')
    return de-iz+3

def leer_lineas(b,tabla):
    # Solo los controles de posición y altura que no cambian la medición horizontal.
    validar(not b.startswith(b'@') and b'[' not in b and b']' not in b,'especial')
    for trozo in b.split(b'\\n'):
        # El lector del port transforma la marca al principio del segundo
        # renglón (o posteriores) en un espacio. Solo se simula en la medida.
        if trozo.startswith(b'@'):
            trozo=b' '+trozo[1:]
        limpio=re.sub(rb'\$(ay[+-]?[0-9]+|xx0,[0-9]+);',b'',trozo)
        validar(b'$' not in limpio and b'\\' not in limpio and not limpio.startswith(b'@'),'especial')
        yield list(indices(limpio,tabla))

def propuesta(b,tabla,metricas,cuenta,usados):
    validar(CMD not in b,'control_preexistente')
    try:
        lineas=list(leer_lineas(b,tabla))
        medidas=[(sum(avance(g,metricas,8) for g in l),sum(avance(g,metricas,4) for g in l)) for l in lineas]
    except ValueError:
        cuenta['especiales_sin_cambio']+=1
        return False
    for l,(a,j) in zip(lineas,medidas):
        usados.update(g for g in l if 256<=g<384 and g!=256)
        cuenta['lineas_medidas']+=1
        cuenta['ancho_maximo_port']=max(cuenta['ancho_maximo_port'],a)
        cuenta['ancho_maximo_jin']=max(cuenta['ancho_maximo_jin'],j)
        cuenta['riesgos_port']+=int(a>=510)
        cuenta['riesgos_jin']+=int(j>=510)
        cuenta['lineas_mas_cortas']+=int(j<a)
    # El encabezado usa un byte ~floor(ancho/2). A 510 o 511 se volvería NUL.
    if any(j>=510 for a,j in medidas):
        cuenta['filas_largas_sin_cambio']+=1
        return False
    return any(j<a for a,j in medidas)

def posiciones(base):
    """Mismos índices de captions_of. Los registros con solo órdenes cuentan
    aunque shows_something los excluya de la tabla que emite zmod."""
    pos=[]
    i=0
    while i<len(base):
        fin=base.find(b'\n',i)
        if fin<0:
            fin=len(base)
        limite=fin-int(fin>i and base[fin-1]==13)
        if limite>i and base[i]!=59:
            j=base.find(b'\t',i,limite)
            if j>=0:
                while j<limite and base[j]==9:
                    j+=1
                if j<limite:
                    pos.append((j,limite))
        i=fin+1
    return pos

def numero(clave,n):
    sufijo=clave.rpartition(':')[2]
    validar(sufijo.isascii() and sufijo.isdigit() and 1<=int(sufijo)<=n,'indice_de_subtitulo')
    return int(sufijo)-1

def literal(b):
    """Evita que dos bytes latinos contiguos se guarden como un signo JIS."""
    return ''.join(chr(x) if 32<=x<127 and x not in (123,125) else '{%02x}'%x for x in b)

def objetivo(base,ediciones):
    limites=posiciones(base)
    ids=sorted(numero(k,len(limites)) for k in ediciones)
    validar(len(set(ids))==len(ids),'duplicado')
    out=bytearray()
    previo=0
    for n in ids:
        i,j=limites[n]
        out+=base[previo:i]+CMD+base[i:j]+FIN
        previo=j
    return bytes(out)+base[previo:]

def preparar_tablas(p,raw,ed,ref,fuente,info):
    cuenta=Counter(dict(filas_leidas=0,filas_ajustadas=0,tablas_ajustadas=0,
                        especiales_sin_cambio=0,filas_largas_sin_cambio=0,tablas_omitidas=0))
    destino=ed/'text'/'captions'
    destino.mkdir(parents=True)
    esperados={}
    usados=set()
    recuperadas=Counter(dict(codificacion=0,marca=0,medidas=0,ajustadas=0,conservadas=0))
    info['revision_especiales']=recuperadas
    antiguas=0
    tablas={p.stem.lower():p for p in (p/'text'/'captions').glob('*.csv')}
    for ruta,archivo in raw.items():
        if not ruta.startswith('movie/en/') or not ruta.endswith('.txt'):
            continue
        base=archivo.read_bytes()
        if CMD in base or FIN in base:
            cuenta['tablas_omitidas']+=1
            continue
        nombre=archivo.stem.lower()
        if nombre not in tablas:
            cuenta['tablas_omitidas']+=1
            continue
        filas=csv_leer(tablas[nombre])
        cuenta['filas_leidas']+=len(filas)
        alteradas=[]
        limites=posiciones(base)
        for fila in filas:
            ini,fin=limites[numero(fila['id'],len(limites))]
            b=base[ini:fin]
            motivo=None
            try:
                if csv_bytes(fila['text'])!=b:
                    motivo='codificacion'
            except (ValueError,UnicodeError):
                motivo='codificacion'
            if not motivo and (b.startswith(b'@') or b'\\n@' in b):
                motivo='marca'
            if not b or b.startswith((b' ',b'\t')) or b.endswith(b'\\n') or len(b)>1000:
                cuenta['especiales_sin_cambio']+=1
                continue
            previo=cuenta['especiales_sin_cambio']
            cambiar=propuesta(b,ref['ascii'],fuente.metrics,cuenta,usados)
            if motivo:
                recuperadas[motivo]+=1
                if cuenta['especiales_sin_cambio']==previo:
                    recuperadas['medidas']+=1
                    recuperadas['ajustadas' if cambiar else 'conservadas']+=1
            if cambiar:
                texto=literal(b)
                validar(csv_bytes(texto)==b,'ida_y_vuelta')
                alteradas.append(dict(fila,text=CMD.decode()+texto+FIN.decode()))
                if not motivo:
                    antiguas+=1
        if not alteradas:
            continue
        # La zona reservada por el port mide 64 KiB. Se conserva margen para el analizador.
        validar(len(base)+EXTRA*len(alteradas)<32768,'margen_insuficiente')
        with (destino/tablas[nombre].name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=CAMPOS)
            w.writeheader()
            w.writerows(alteradas)
        cuenta['filas_ajustadas']+=len(alteradas)
        cuenta['tablas_ajustadas']+=1
        esperados[ruta]={v['id']:CMD.decode()+v['original']+FIN.decode() for v in alteradas}
    info['filas_previas_reproducidas']=antiguas
    info['filas_medidas']=cuenta['filas_leidas']-cuenta['especiales_sin_cambio']
    info['espaciado']=dict(cuenta)
    return esperados,usados

def inspeccionar(f,indices_usados):
    vacios=0
    sin_metrica=0
    for g in indices_usados:
        if f.ink_bounds(g+576) is None:
            vacios+=1
        if not f.metrics[g][0]:
            sin_metrica+=1
    return dict(examinados=len(indices_usados),sin_pixeles=vacios,sin_metrica_propia=sin_metrica)

def verificar_ajuste(base,activo,ediciones):
    validar(len(activo)==len(base)+EXTRA*len(ediciones),'longitud_inesperada')
    validar(activo.count(CMD)==activo.count(FIN)==len(ediciones) and activo.replace(CMD,b'').replace(FIN,b'')==base,'cambio_de_contenido')
    validar(objetivo(base,ediciones)==activo,'posicion_de_los_cambios')
    # El control solo puede ir después de la marca de tiempo y sus separadores.
    for linea in activo.splitlines():
        if CMD in linea:
            validar(linea.count(CMD)==linea.count(FIN)==1 and linea.rstrip(b' \t').endswith(FIN) and re.fullmatch(rb'\+?\d+(?::\d+){0,2}[ \t]+',linea.split(CMD)[0]),
                    'posicion_del_control')

def comparar_tablas(antes,despues,objetivo):
    a={x['id']:(x['context'],objetivo.get(x['id'],x['text'])) for x in csv_leer(antes)}
    b={x['id']:(x['context'],x['text']) for x in csv_leer(despues)}
    validar(a==b and objetivo.keys()<=a.keys(),'relectura_csv')

