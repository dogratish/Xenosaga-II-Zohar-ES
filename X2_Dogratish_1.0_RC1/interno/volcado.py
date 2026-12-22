import hashlib
from pathlib import Path
from medios import pedir as check
def preparar(p,n,d,ref):
    # Lectura secuencial. Se comprueban la ISO completa y cada porción en la misma pasada.
    from origen import reubicar
    r=ref['iso'][n-1]
    piezas=ref['discos'][n-1]
    archivos=r['ficheros']
    h=hashlib.sha256()
    def trozos(l):
        while l:
            a=f.read(min(l,8<<20))
            check(a,'lectura')
            h.update(a);l-=len(a)
            yield a
    def guardar(k,partes):
        check(k in piezas and k==Path(k).name,'pieza')
        hashpieza=hashlib.sha256()
        with (d/k).open('xb') as out:
            for dato in partes:
                hashpieza.update(dato)
                check(out.write(dato)==len(dato),'escritura')
        check(hashpieza.hexdigest()==piezas[k]['sha256'] and (d/k).stat().st_size==piezas[k]['bytes'],'datos_preparados')
    with p.open('rb') as f,p.open('rb') as extra:
        for k,(off,largo) in sorted(archivos.items(),key=lambda x:x[1][0]):
            check(f.tell()<=off and off+largo<=r['bytes'],'rango')
            for _ in trozos(off-f.tell()):pass
            if k in ('XENOSAGA.00','XENOSAGA.%d0'%n):
                pref=k[:-1];pos,tam=archivos[pref+'1']
                check(pos==off+largo,'ubicacion')
                toc,cola=reubicar(extra,off,b''.join(trozos(largo)),tam,r['bytes'],4 if k.endswith('.00') else int(n==1))
                guardar(k,[toc])
                if cola:guardar(pref+'2',[cola])
            else:guardar(k,trozos(largo))
        for _ in trozos(r['bytes']-f.tell()):pass
        check(not f.read(1) and h.hexdigest()==r['sha256'],'iso')
    check({p.name for p in d.iterdir()}==set(piezas),'seleccion')
