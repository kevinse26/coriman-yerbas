import hashlib, json, os, re, sys, urllib.request

raiz = sys.argv[1] if len(sys.argv) > 1 else '.'
salida = os.environ.get('GITHUB_OUTPUT')


def avisar(**datos):
    if salida:
        with open(salida, 'a', encoding='utf-8') as f:
            for k, v in datos.items():
                f.write(f'{k}={v}\n')


def leer(nombre):
    return open(os.path.join(raiz, nombre), encoding='utf-8', newline='').read()


def escribir(nombre, texto):
    open(os.path.join(raiz, nombre), 'w', encoding='utf-8', newline='').write(texto)


cfg = re.search(r'window\.APP_CFG = (\{.*?\});</script>', leer('index.html'))
api = sys.argv[2] if len(sys.argv) > 2 else (json.loads(cfg.group(1)).get('api') if cfg else '')
if not api:
    print('La página no tiene servidor: no hay nombre para revisar.')
    avisar(cambio='no')
    sys.exit(0)

pedido = urllib.request.Request(api, data=json.dumps({'fn': 'nombre'}).encode(), headers={'Content-Type': 'text/plain;charset=utf-8'})
r = json.loads(urllib.request.urlopen(pedido, timeout=90).read())
nuevo = re.sub(r'\s+', ' ', str((r.get('data') or {}).get('negocio') or '')).strip()[:40]
man = json.loads(leer('manifest.json'))
viejo = man.get('name', '')
if not r.get('ok') or not nuevo or nuevo == viejo:
    print('Sin cambios: el ícono ya dice «' + viejo + '».')
    avisar(cambio='no')
    sys.exit(0)

man['name'] = nuevo
man['short_name'] = nuevo if len(nuevo) <= 12 else nuevo.split(' ')[0][:12]
man['description'] = 'Ventas, clientes y caja de ' + nuevo
escribir('manifest.json', json.dumps(man, ensure_ascii=False, indent=2) + '\n')

sw = leer('sw.js')
m = re.search(r"const CACHE = '([^']*)';", sw)
if m:
    base = re.sub(r'-n[0-9a-f]{8}$', '', m.group(1))
    marca = hashlib.sha1(nuevo.encode('utf-8')).hexdigest()[:8]
    escribir('sw.js', sw.replace(m.group(0), "const CACHE = '" + base + '-n' + marca + "';", 1))

print('El ícono pasa de «' + viejo + '» a «' + nuevo + '».')
avisar(cambio='si')
