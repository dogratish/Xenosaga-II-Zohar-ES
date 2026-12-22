"""Simula la decisión de avance del reproductor sin abrir una ventana ni decodificar imágenes."""
from collections import Counter
from fractions import Fraction
from medios import Incidencia, pedir, cronologia, eventos, ORDEN, inspeccionar, INICIO, FIN

def clase(b):
    if ORDEN.sub(b'',b).strip():
        return 'texto'
    return 'orden' if b.strip() else 'limpieza'

def lista(b):
    return [(t,clase(x)) for t,x,cab in eventos(b) if not cab]

def tick(fotograma,tasa):
    # Primer pulso en que floor(pulso * 1000 * fps / 59940) alcanza el fotograma.
    divisor=tasa.numerator*1000
    return (fotograma*59940*tasa.denominator+divisor-1)//divisor

def simular(filas,tasa):
    # El port consume como máximo una entrada por actualización. No ordena por tiempo.
    ant=-1
    turnos=[]
    for t,_ in filas:
        ant=max(ant+1,tick(t,tasa))
        turnos.append(ant)
    return turnos

def estudiar(filas,tasa=None,cuadros=None):
    pedir(bool(filas),'lista_sin_eventos')
    tasas=[tasa] if tasa else [Fraction(30000,1001),Fraction(30,1),Fraction(24000,1001),
                               Fraction(24,1),Fraction(25,1),Fraction(50,1),Fraction(60000,1001),Fraction(60,1)]
    simuladas=[simular(filas,t) for t in tasas]
    casos=[]
    for i in range(1,len(filas)):
        t,anterior=filas[i-1]
        u,nueva=filas[i]
        if t<=u:
            continue
        retardos=[lista[i]-tick(u,r) for lista,r in zip(simuladas,tasas)]
        caso=dict(anterior=anterior,actual=nueva,retroceso_fotogramas=t-u,
                  marca_cero=u==0,ultima=i==len(filas)-1,
                  retraso_min_pulsos=min(retardos),retraso_max_pulsos=max(retardos),
                  texto_anterior_un_pulso=anterior=='texto' and all(l[i]==l[i-1]+1 for l in simuladas))
        if i+1<len(filas):
            duraciones=[l[i+1]-l[i] for l in simuladas]
            caso.update(siguiente=filas[i+1][1],hasta_siguiente_min_pulsos=min(duraciones),
                        hasta_siguiente_max_pulsos=max(duraciones))
        prox=next((j for j in range(i+1,len(filas)) if filas[j][1]=='texto'),None)
        if prox is not None:
            tardanza=[l[prox]-tick(filas[prox][0],r) for l,r in zip(simuladas,tasas)]
            caso['demora_proximo_texto_max_pulsos']=max(tardanza)
        if cuadros is not None:
            caso['anterior_alcanzable']=t<cuadros
            caso['marca_alcanzable']=u<cuadros
        casos.append(caso)
    return casos

def contadores():
    return Counter(tablas=0,filas=0,con_ajuste=0,lineas=0,tiempos_descendentes=0,
                   tiempos_repetidos=0,cabeceras_visibles=0)

def comparar(antes,despues,contador):
    pedir(despues.replace(INICIO,b'').replace(FIN,b'')==antes,'cambio_de_bytes')
    cronologia(antes,despues,contador)
    a,b=lista(antes),lista(despues)
    pedir(a==b,'secuencia_diferente')
    return a

def riesgo_cola(filas,cuadros,tasa):
    # Una fila de limpieza posterior al último fotograma podría impedir que
    # el port llegue a una fila visible posterior, aun si ésta tiene tiempo válido.
    tope=tick(cuadros,tasa)
    turnos=simular(filas,tasa)
    bloqueado=False
    bloqueos=tardios=0
    for (marca,tipo),pulso in zip(filas,turnos):
        if tipo=='texto' and marca<cuadros:
            if bloqueado:
                bloqueos+=1
            elif pulso>=tope:
                tardios+=1
        bloqueado=bool(bloqueado or marca>=cuadros)
    return bloqueos,tardios

def informe(tablas,res,fuentes=None):
    # Usar grupos sin nombres, sin comienzos absolutos ni transcripción.
    incidencias=[]
    n_tablas=0
    muestra=Counter(videos_con_tabla=0,fuera_de_video=0,extras=0,extras_con_adx=0)
    avisos=Counter()
    grupos=fuentes if fuentes is not None else ({},{})
    procesadas=0
    for n,grupo in enumerate(grupos,1):
        for (disco,clave),filas in sorted(tablas.items()):
            if disco!=n:
                continue
            procesadas+=1
            tasa=cuadros=None
            if fuentes is not None:
                if clave not in grupo:
                    avisos['sin_pareja']+=1
                else:
                    try:
                        cuadros,cola,tasa=inspeccionar(grupo[clave]())
                        muestra['videos_con_tabla']+=1
                        muestra['fuera_de_video']+=sum(t>=cuadros for t,c in filas if c=='texto')
                        no_llega,fin=riesgo_cola(filas,cuadros,tasa)
                        muestra['texto_bloqueado_por_marca_anterior']+=no_llega
                        muestra['texto_despues_del_ultimo_cuadro']+=fin
                        if cola:
                            avisos['audio_prolongado']+=1
                    except Incidencia as e:
                        avisos[e.args[0]]+=1
            casos=estudiar(filas,tasa,cuadros)
            if casos:
                n_tablas+=1
                for c in casos:
                    c['grupo']=n_tablas
                incidencias.extend(casos)
        for clave in grupo:
            if (n,clave) in tablas:
                continue
            muestra['extras']+=1
            try:
                inspeccionar(grupo[clave]())
                muestra['extras_con_adx']+=1
            except Incidencia as e:
                muestra['extra_'+e.args[0]]+=1
    pedir(procesadas==len(tablas),'discos_incompletos')
    pedir(len(incidencias)==res['subtitulos']['tiempos_descendentes'],'conteo_tiempos')
    res['orden']=dict(tablas_afectadas=n_tablas,casos=incidencias,
         retrocesos_heredados=len(incidencias),retrocesos_introducidos=0,
         retrocesos_sin_texto_adyacente=sum('texto' not in (e['anterior'],e['actual']) for e in incidencias),
         retrocesos_con_texto=sum('texto' in (e['anterior'],e['actual']) for e in incidencias),
         con_demora_en_texto_posterior=sum(e.get('demora_proximo_texto_max_pulsos',0)>0 for e in incidencias),
         previos_visibles_de_un_pulso=sum(e['texto_anterior_un_pulso'] for e in incidencias),
         intervalo='pulsos de pantalla a 59,94 Hz',con_medicion_de_medios=fuentes is not None)
    if fuentes is not None:
        res.update(multimedia=muestra,avisos_medios=avisos)
    return (not avisos and not muestra['fuera_de_video'] and not muestra['texto_bloqueado_por_marca_anterior'] and
            not muestra['texto_despues_del_ultimo_cuadro'] and
            (fuentes is None or muestra['videos_con_tabla']==len(tablas)) and
            not res['subtitulos']['tiempos_repetidos'] and not res['orden']['retrocesos_con_texto'] and
            not res['orden']['con_demora_en_texto_posterior'])
