"""Pruebas aisladas con datos sintéticos. No necesitan el juego ni el port."""
import csv,sys,struct,tempfile,json,unittest,contextlib,io
from unittest.mock import patch
from types import SimpleNamespace
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'interno'))
import principal,lectura,origen,tiempos,guia
from medios import *

def pes(tipo,payload,meta=b'\x0f'):
    return PREFIJO+bytes([tipo])+struct.pack('>H',len(meta)+len(payload))+meta+payload

def sonido(muestras=32):
    cab=bytearray(32)
    struct.pack_into('>HHBBBBII',cab,0,0x8000,28,3,18,4,2,48000,muestras)
    cab[-6:]=b'(c)CRI'
    return bytes(cab)+bytes(36)+b'\x80\x01'+bytes(16)

def ejemplo(n=1100,audio=None):
    # Paquetes con cabeceras sintéticas. No contienen imagen ni audio reproducibles.
    if audio is None:
        audio=sonido()
    video=SERIE+bytes.fromhex('2001c014')+(IMAGEN+b'\xfe\xff')*n
    return (PREFIJO+b'\xba'+bytes(8)+pes(0xc1,IMAGEN+SERIE)+pes(0xc0,audio[:8])+pes(0xc0,audio[8:])+
            pes(0xe0,video[:5],b'\x80\0\0')+pes(0xe0,video[5:10],b'\xff\x40\x01\x0f')+
            pes(0xe0,video[10:],b'\x21'+bytes(4))+PREFIJO+b'\xb9')

def empaquetar(n,claves,peli,codificar=lambda b:b):
    registros=bytearray(64*len(claves))
    nombres=bytearray()
    tabla=bytearray()
    largo=sum(len(k)+11 for k in claves)
    for i,clave in enumerate(claves):
        k=b'movie\\'+clave+b'.sfd'
        struct.pack_into('<IIQQIII',registros,64*i+8,len(registros)+len(nombres),len(k),len(peli),
                         len(registros)+largo+len(tabla),1,n,1)
        nombres+=k+b'\0'
        tabla+=struct.pack('<QI',64+i*len(peli),len(peli)|0x80000000)
    blob=codificar(bytes(registros+nombres+tabla))
    cab=struct.pack('<4sIIIQQQ',b'ZPK1',1,1,0,64+len(peli)*len(claves),len(blob),len(claves))
    return cab.ljust(64,b'\0')+peli*len(claves)+blob

class Pruebas(unittest.TestCase):
    def test_paquetes_cortados(self):
        f=ejemplo()
        for salto in [1,2,7,19,512,2048,65536]:
            self.assertEqual(inspeccionar(f[i:i+salto] for i in range(0,len(f),salto)),(1100,False,Fraction(30000,1001)))

    def test_sin_adx(self):
        with self.assertRaisesRegex(Incidencia,'sin_adx'):
            inspeccionar([ejemplo(audio=b'')])

    def test_adx_corto(self):
        with self.assertRaisesRegex(Incidencia,'audio_corto'):
            inspeccionar([ejemplo(audio=sonido(64))])

    def test_sin_video(self):
        with self.assertRaisesRegex(Incidencia,'video_no_medido'):
            inspeccionar([ejemplo(0)])

    def test_paquete_incompleto(self):
        with self.assertRaisesRegex(Incidencia,'paquete_incompleto'):
            inspeccionar([ejemplo()[:-5]])

    def test_relativo_y_ordenes(self):
        t=b';a\n00:00:00\t$ay40;$xx0,22;\r\n00:01:02\tA\\n@B\n+00:00:06\tC\n00:04:00\t\nend'
        a=t.replace(b'A\\n@B',INICIO+b'A\\n@B'+FIN)
        c=Counter()
        self.assertEqual(cronologia(t,a,c),[32,38])
        self.assertEqual((c['lineas'],c['filas'],c['con_ajuste']),(3,2,1))

    def test_visibilidad(self):
        t=b'00:01:00\t@A\nend'
        with self.assertRaisesRegex(Incidencia,'visibilidad_modificada'):
            cronologia(t,t.replace(b'@A',INICIO+b'@A'+FIN),Counter())

    def test_alteraciones(self):
        t=b'00:01:00\tA\nend'
        for alt in [t.replace(b'A',b'B'),t.replace(b'01',b'02')]:
            with self.assertRaises(Incidencia):
                cronologia(t,alt,Counter())

    def test_limites(self):
        for t in [b'00:01:00\tA\n',b'99:00:00\tA\nend',b'00:01:T\tA\nend']:
            with self.assertRaises(Incidencia):
                list(eventos(t))

    def test_tiempos_no_crecientes(self):
        t=b'00:01:02\tA\n00:01:02\tB\n00:01:01\tC\nend'
        c=Counter()
        cronologia(t,t,c)
        self.assertEqual((c['tiempos_repetidos'],c['tiempos_descendentes']),(1,1))

    def test_indice_zpk(self):
        with tempfile.TemporaryDirectory() as x:
            p=Path(x)/'paquete'
            peli=ejemplo()
            b=empaquetar(1,[b'abc'],peli)
            p.write_bytes(b)
            self.assertEqual(b''.join(lectura.desde_zpk(p,1,lambda b:b)['abc']()),peli)
            with self.assertRaises(Incidencia):
                lectura.desde_zpk(p,2,lambda b:b)
            p.write_bytes(b[:-1]+b'\0')
            with self.assertRaises(Incidencia):
                lectura.desde_zpk(p,1,lambda b:b)

    def test_guia_no_ejecutable(self):
        with tempfile.TemporaryDirectory() as x:
            p=Path(x)
            guia.instrucciones(p,p,p/"pru'eba",p/'B.zpk')
            t=(p/'PARA_MAS_ADELANTE.txt').read_text(encoding='utf-8-sig').splitlines()[-1]
            self.assertIn("pru''eba",t)
            self.assertNotIn('--game',t)

    def test_clasificacion(self):
        ref=principal.a.cargar(principal.BASE/'ref.json')
        activos={}
        total=Counter()
        with (HERE/'clasificacion.csv').open(encoding='utf-8-sig',newline='') as f:
            for fila in csv.DictReader(f):
                k=fila['clave_sha256']
                self.assertNotIn(k,activos)
                activos[k]=fila['beta2_sha256']
                v=fila['decision']
                total[v]+=1
                self.assertEqual(v=='recuperada',fila['base_sha256']!=activos[k])
                if k==principal.a.sha(b'menus\0menu_scene_selection'):
                    self.assertEqual(v,'conservar_pc')
        self.assertEqual(total,dict(recuperada=95,sin_cambio=86,conservar_pc=35))
        self.assertEqual(activos,ref['activo'])
        self.assertEqual(len(ref['tablas']),46)

    def test_un_pulso(self):
        filas=[(3,'texto'),(1,'limpieza'),(6,'texto')]
        c=tiempos.estudiar(filas,Fraction(30000,1001),10)
        self.assertTrue(c[0]['texto_anterior_un_pulso'])
        self.assertEqual(c[0]['retroceso_fotogramas'],2)

    def test_cola_simple(self):
        f=[(3,'limpieza'),(1,'texto'),(2,'texto'),(9,'texto')]
        self.assertEqual(tiempos.simular(f,Fraction(30000,1001)),[6,7,8,18])

    def test_bloqueo(self):
        self.assertEqual(tiempos.riesgo_cola([(25,'limpieza'),(21,'texto')],24,30),(1,0))
        self.assertEqual(tiempos.riesgo_cola([(22,'limpieza'),(21,'texto')],24,30),(0,0))

    def test_cronologia(self):
        texto=b'00:00:00\t$xx0,22;\n00:00:04\tA\n00:00:03\t\nend'
        c=tiempos.contadores()
        activo=texto.replace(b'A',INICIO+b'A'+FIN)
        f=tiempos.comparar(texto,activo,c)
        r={'subtitulos':c}
        self.assertFalse(tiempos.informe({(1,'a'):f},r))
        self.assertEqual(r['orden']['retrocesos_introducidos'],0)
        self.assertEqual(r['orden']['retrocesos_con_texto'],1)

    def test_cierre_doble(self):
        t=b'00:00:01\tA\n00:00:04\t\n00:00:02\t\nend'
        c=tiempos.contadores()
        f=tiempos.comparar(t,t,c)
        r={'subtitulos':c}
        self.assertTrue(tiempos.informe({(1,'a'):f},r))
        self.assertEqual(r['orden']['retrocesos_sin_texto_adyacente'],1)

    def test_5_retrocesos(self):
        c=tiempos.contadores()
        tab={}
        for n in range(5):
            t=b'00:00:01\tA\n00:00:04\t\n00:00:02\t'+(b'X' if n<3 else b'')+b'\nend'
            tab[(1,str(n))]=tiempos.comparar(t,t,c)
        r={'subtitulos':c}
        self.assertFalse(tiempos.informe(tab,r))
        self.assertEqual(r['orden']['retrocesos_con_texto'],3)
        self.assertEqual(r['orden']['retrocesos_heredados'],5)

    def test_videos(self):
        t=b'00:00:01\tA\n00:00:04\t\n00:00:02\t\nend'
        c=tiempos.contadores()
        f=tiempos.comparar(t,t,c)
        r={'subtitulos':c}
        grupos=[{'a':lambda:[ejemplo(7)],'b':lambda:[ejemplo(15,b'')]},{}]
        self.assertTrue(tiempos.informe({(1,'a'):f},r,grupos))
        self.assertEqual(r['multimedia']['extra_sin_adx'],1)
        self.assertEqual(r['multimedia']['extras'],1)
        self.assertEqual(r['multimedia']['videos_con_tabla'],1)

    def test_intervalos(self):
        for tasa in [Fraction(30000,1001),24,25,30,50,Fraction(60000,1001),60,Fraction(24000,1001)]:
            for f in range(0,20001,157):
                i=tiempos.tick(f,tasa)
                self.assertLess((i-1)*1000*tasa//59940,f)
                self.assertGreaterEqual(i*1000*tasa//59940,f)

    def test_tres_formatos(self):
        self.assertEqual(origen.texto_pc(b'A',b'B'*23+b'\0xxx','suffix'),b'A'+bytes(23)+b'xxx')
        self.assertEqual(origen.texto_pc(b'ABCDE',bytes(56),'prefix'),bytes(56)+b'ABCDE')
        t=(b'\x19\0\0\0\xa1'*2).ljust(68,b'A')
        self.assertEqual(len(origen.texto_pc(t,b'','title')),64)
        self.assertEqual(origen.texto_pc(b't',b'','copy'),b't')

    def test_ubicacion(self):
        k=b'\0movie\\abc.sfd\0'
        toc=(b'\x01'+bytes([len(k)+1])+k+b'\x03\0\0'+struct.pack('<I',4)).ljust(2048,b'\0')
        iso=io.BytesIO(bytes(6144)+b'ABCD')
        nuevo,cola=origen.reubicar(iso,0,toc,2048,6148,1)
        self.assertEqual(next(lectura.indice(nuevo))[1],2)
        self.assertEqual(cola,b'ABCD'+bytes(2044))
        with self.assertRaises(Incidencia):
            origen.reubicar(iso,0,toc,2048,6147,1)

    def test_archivo_no_modificado(self):
        with tempfile.TemporaryDirectory() as x:
            p=Path(x)
            (p/'beta2.json').write_text('{}')
            with self.assertRaises(Incidencia):
                principal.usar_beta(p,p,{})
            with self.assertRaises(Incidencia):
                principal.detectar(p,{})
            with self.assertRaises(Incidencia):
                principal.herramienta(p,'zohar','prohibido')
            self.assertEqual(list(p.iterdir()),[p/'beta2.json'])

    def test_informe_sin_rutas(self):
        with tempfile.TemporaryDirectory() as x:
            p=Path(x)
            with contextlib.redirect_stdout(io.StringIO()):
                rep=principal.ejecutar(p,p,{})
            texto=(p/'compatibilidad.json').read_text()
            self.assertNotIn(p.name,texto)
            self.assertEqual(rep['estado'],'incompleto')
            self.assertEqual(json.loads(texto),rep)

    def test_atraso_por_dos_limpiezas(self):
        t=b'00:00:01\tA\n00:00:04\t\n00:00:02\t\n00:00:03\tB\nend'
        c=tiempos.contadores()
        f=tiempos.comparar(t,t,c)
        r={'subtitulos':c}
        self.assertFalse(tiempos.informe({(1,'a'):f},r))
        self.assertEqual(r['orden']['con_demora_en_texto_posterior'],1)

    def test_versiones(self):
        r=principal.a.cargar(principal.BASE/'ref.json')
        self.assertEqual(len(r['herramientas']),4)
        self.assertEqual(len(r['mapa']),95)
        for exe in ('zmod','zconv','zohar'):
            self.assertEqual(len(set(t[exe] for t in r['herramientas'].values())),4)

if __name__=='__main__':
    unittest.main()
