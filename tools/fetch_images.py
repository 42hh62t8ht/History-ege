"""Downloads free pictures for culture questions from Russian Wikipedia before the APK build."""
import html, json, pathlib, re, time, urllib.parse, urllib.request

WWW = pathlib.Path(__file__).resolve().parent.parent / 'app/src/main/assets/www'
ARTICLES = {
    'c002': ['Софийский собор (Киев)'],
    'c004': ['Троица (икона Рублёва)', 'Троица (икона Андрея Рублёва)'],
    'c005': ['Храм Василия Блаженного'],
    'c007': ['Бурлаки на Волге'],
    'c008': ['Утро стрелецкой казни'],
    'c010': ['Главное адмиралтейство', 'Адмиралтейство (Санкт-Петербург)'],
    'c012': ['Девятый вал (картина)'],
    'c014': ['Памятник Минину и Пожарскому'],
    'c015': ['Исаакиевский собор'],
    'c016': ['Грачи прилетели'],
}
UA = {'User-Agent': 'HistoryEge/0.1 (https://github.com/42hh62t8ht/History-ege)'}

def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5)

def api(host, **params):
    params.update(action='query', format='json', formatversion='2')
    return json.loads(get(f'https://{host}/w/api.php?' + urllib.parse.urlencode(params)))['query']['pages'][0]

def fetch(qid, titles):
    for title in titles:
        page = api('ru.wikipedia.org', titles=title, redirects=1, prop='pageimages',
                   piprop='thumbnail|name', pithumbsize=960, pilicense='free')
        if 'thumbnail' not in page:
            continue
        info = api('commons.wikimedia.org', titles='File:' + page['pageimage'],
                   prop='imageinfo', iiprop='extmetadata')
        meta = info.get('imageinfo', [{}])[0].get('extmetadata', {})
        clean = lambda k: html.unescape(re.sub('<[^>]+>', '', meta.get(k, {}).get('value', ''))).strip()
        (WWW / 'images' / f'{qid}.jpg').write_bytes(get(page['thumbnail']['source']))
        return ', '.join(x for x in (clean('Artist'), clean('LicenseShortName'), 'Wikimedia Commons') if x)
    raise LookupError('no free picture')

credits = {}
for qid, titles in ARTICLES.items():
    try:
        credits[qid] = fetch(qid, titles)
        print('OK', qid, titles[0], '|', credits[qid])
    except Exception as e:
        print(f'::warning::{qid} {titles[0]}: {e}')
    time.sleep(1)
if not credits:
    raise SystemExit('No pictures downloaded')
(WWW / 'credits.js').write_text('window.CREDITS=' + json.dumps(credits, ensure_ascii=False) + ';\n', encoding='utf-8')
