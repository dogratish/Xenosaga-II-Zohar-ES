"""Adaptación del lector de campos entrecomillados. Independiente del juego.
Las cotas incluyen el terminador. Cualquier discrepancia impide publicar el ZPK.
"""
from collections import Counter
from functools import lru_cache
from fuente import us_two_byte

FORMATOS={
 'iwase/questmes.txt':(36,('Subject','Locate','Client','MesIPG','MesSCD','MesFLD','UkunSCD','UkunFLD'),
                      (31,17,17,257,257,257,1025,1025)),
 'iwase/citizen.txt':(50,('Name','Sex','Age','Hobby','Profile'),(17,7,17,23,151)),
 'iwase/treasure.txt':(18,('Item','Locate','Expl'),(21,27,121))
}

def exigir(b,m):
    if not b:
        raise ValueError(m)

# Comportamiento del lector USA de Zohar 0.3.0. La aritmética es de un byte.
def conversion(a,b):
    x=(a*2)&255
    if b<159:
        return bytes(((x+(159 if x<63 else 31))&255, b+(96 if b>=127 else 97)))
    return bytes(((x+(160 if x<63 else 32))&255, (b+2)&255))

@lru_cache(maxsize=1)
def inversa():
    # El lector consume la pareja completa antes de volver a buscar un salto.
    # El fichero es binario y no se normalizan los finales de línea.
    # Se excluyen nulos, comillas y barras de escape en el segundo byte.
    inv={}
    for a in range(128,256):
        for b in range(1,256):
            if b not in (34,92):
                inv[conversion(a,b)]=bytes([a,b])
    return inv

def leer_cadena(b,p,port):
    # En PS2 con Jin se espera texto latino. El port recodifica cualquier
    # byte alto con su sucesor, incluso si ese sucesor era una comilla.
    salida=bytearray()
    while p<len(b):
        x=b[p]
        if x==34:
            return p+1,bytes(salida)
        if x==13 and b[p+1:p+2]==b'\n':
            p+=2
        elif port and x>=128:
            exigir(p+1<len(b),'par_truncado')
            salida+=conversion(x,b[p+1])
            p+=2
        elif x==92:
            exigir(p+1<len(b),'escape_truncado')
            if b[p+1]==110:
                salida.append(10)
            elif b[p+1]==34:
                salida.append(34)
            p+=2
        else:
            salida.append(x)
            p+=1
    raise ValueError('fin_de_campo')

def recorrer(b,formato,port=False):
    cantidad,tags,cotas=formato
    p=0
    for n in range(cantidad):
        for tag,cota in zip(tags,cotas):
            patron=tag.encode()+b':'
            pos=b.find(patron,p)
            exigir(pos>=0 and b[pos+len(patron):pos+len(patron)+1]!=b'%','etiqueta')
            inicio=b.find(b'"',pos+len(patron))+1
            exigir(inicio>0,'inicio_de_campo')
            p,valor=leer_cadena(b,inicio,port)
            yield inicio,p-1,valor,cota

def codificar(valor):
    """Camino mínimo por bytes ya decodificados. Preferir igual longitud.
    Usar una instrucción de fuente sin efecto solo ante un carácter aislado.
    Nunca separar una pareja de glifo del juego.
    """
    exigir(b'\x00' not in valor and b'\x07' not in valor,'reservado')
    tabla=inversa()
    n=len(valor)
    continuacion=set()
    j=0
    while j<n:
        if j+1<n and us_two_byte(valor[j],valor[j+1]):
            continuacion.add(j+1)
            j+=2
        else:
            j+=1
    # Coste lexicográfico: NOP añadidos, parejas usadas, bytes de control en la entrada.
    mejor=[None]*(n+1)
    mejor[n]=((0,0,0),b'',n)
    for i in reversed(range(n)):
        x=valor[i]
        opciones=[]
        def opcion(raw,siguiente,extra,pares):
            if raw is None or mejor[siguiente] is None:
                return
            a,b,c=mejor[siguiente][0]
            opciones.append(((a+extra,b+pares,c+sum(v<32 for v in raw)),raw,siguiente))
        if x<128:
            opcion({10:b'\\n',34:b'\\"'}.get(x,bytes([x])) if x!=92 else None,i+1,0,0)
        if i+1<n and (x>=128 or valor[i+1]>=128):
            opcion(tabla.get(valor[i:i+2]),i+2,0,1)
        if x>=128 and i not in continuacion:
            opcion(tabla.get(bytes([7,x])),i+1,1,1)
        if opciones:
            mejor[i]=min(opciones)
    exigir(mejor[0] is not None,'sin_equivalencia')
    out=bytearray()
    i=0
    while i<n:
        _,trozo,i=mejor[i]
        out+=trozo
    return bytes(out)

def comprobar_campo(original,interpretado,cota):
    exigir(len(interpretado)<cota,'capacidad_de_campo')
    exigir(interpretado.replace(b'\x07',b'')==original,'texto_distinto')
    i=0
    for j,v in enumerate(interpretado):
        if v==7:
            exigir(j+1<len(interpretado) and interpretado[j+1]>=128 and
                   not (0<i<len(original) and us_two_byte(original[i-1],original[i])),'nop_fuera_de_lugar')
        else:
            i+=1

def verificar(b,mod,formato):
    org=list(recorrer(b,formato))
    leido=list(recorrer(mod,formato,True))
    exigir(len(org)==len(leido)==formato[0]*len(formato[1]),'recuento')
    a=c=0
    for (p,q,valor,cota),(i,j,nuevo,_) in zip(org,leido):
        exigir(b[a:p]==mod[c:i],'separador')
        comprobar_campo(valor,nuevo,cota)
        a,c=q,j
    exigir(b[a:]==mod[c:],'cola')
    return len(org)

def adaptar(b,formato,cuenta):
    out=bytearray()
    ini=0
    for p,q,valor,cota in recorrer(b,formato):
        cuenta['campos']+=1
        exigir(len(valor)<cota,'longitud_original')
        exigir(b'\x07' not in valor and b'\x00' not in valor,'reservado')
        bruto=b[p:q]
        out+=b[ini:p]
        if any(v>=128 for v in valor):
            cuenta['con_bytes_altos']+=1
            try:
                fin,previo=leer_cadena(bruto+b'"',0,True)
                if previo!=valor or fin!=len(bruto)+1:
                    cuenta['lectura_distinta_sin_adaptar']+=1
            except ValueError:
                cuenta['cierre_no_reconocido_sin_adaptar']+=1
            bruto=codificar(valor)
        fin,interpretado=leer_cadena(bruto+b'"',0,True)
        exigir(fin==len(bruto)+1,'fin_anticipado')
        cuenta['mayor_exceso']=max(cuenta['mayor_exceso'],len(interpretado)+1-cota,0)
        comprobar_campo(valor,interpretado,cota)
        cuenta['formato_omitido_por_fuente']+=interpretado.count(7)
        cuenta['campos_al_limite']+=int(len(interpretado)==cota-1)
        cuenta['campos_recodificados']+=int(bruto!=b[p:q])
        out+=bruto
        ini=q
    out+=b[ini:]
    mod=bytes(out)
    cuenta['campos_comprobados']+=verificar(b,mod,formato)
    return mod
