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
    'per_paul1': ['Павел I'],
    'per_elizabeth': ['Елизавета Петровна'],
    'per_anna': ['Анна Иоанновна'],
    'per_barclay': ['Барклай-де-Толли, Михаил Богданович'],
    'per_ermolov': ['Ермолов, Алексей Петрович'],
    'per_kornilov_v': ['Корнилов, Владимир Алексеевич'],
    'per_herzen': ['Герцен, Александр Иванович'],
    'per_pushkin': ['Пушкин, Александр Сергеевич'],
    'per_tolstoy': ['Толстой, Лев Николаевич'],
    'per_dostoevsky': ['Достоевский, Фёдор Михайлович'],
    'per_mendeleev': ['Менделеев, Дмитрий Иванович'],
    'per_pobedonostsev': ['Победоносцев, Константин Петрович'],
    'per_milyukov': ['Милюков, Павел Николаевич'],
    'per_kerensky': ['Керенский, Александр Фёдорович'],
    'per_kolchak': ['Колчак, Александр Васильевич'],
    'per_denikin': ['Деникин, Антон Иванович'],
    'per_trotsky': ['Троцкий, Лев Давидович'],
    'per_stalin': ['Сталин, Иосиф Виссарионович'],
    'per_khrushchev': ['Хрущёв, Никита Сергеевич'],
    'per_brezhnev': ['Брежнев, Леонид Ильич'],
    'per_gorbachev': ['Горбачёв, Михаил Сергеевич'],
    'per_rokossovsky': ['Рокоссовский, Константин Константинович'],
    'per_konev': ['Конев, Иван Степанович'],
    'per_sakharov': ['Сахаров, Андрей Дмитриевич'],
    'per_ivan4': ['Иван IV Васильевич', 'Иван Грозный'],
    'per_michael': ['Михаил Фёдорович'],
    'per_alexis': ['Алексей Михайлович'],
    'per_nikon': ['Никон (патриарх)', 'Патриарх Никон'],
    'per_peter1': ['Пётр I'],
    'per_menshikov': ['Меншиков, Александр Данилович'],
    'per_lomonosov': ['Ломоносов, Михаил Васильевич'],
    'per_catherine2': ['Екатерина II'],
    'per_potemkin': ['Потёмкин, Григорий Александрович'],
    'per_ushakov': ['Ушаков, Фёдор Фёдорович'],
    'per_suvorov': ['Суворов, Александр Васильевич'],
    'per_kutuzov': ['Кутузов, Михаил Илларионович'],
    'per_bagration': ['Багратион, Пётр Иванович'],
    'per_alexander1': ['Александр I'],
    'per_speransky': ['Сперанский, Михаил Михайлович'],
    'per_arakcheev': ['Аракчеев, Алексей Андреевич'],
    'per_uvarov': ['Уваров, Сергей Семёнович'],
    'per_nicholas1': ['Николай I'],
    'per_nakhimov': ['Нахимов, Павел Степанович'],
    'per_alexander2': ['Александр II'],
    'per_alexander3': ['Александр III'],
    'per_witte': ['Витте, Сергей Юльевич'],
    'per_stolypin': ['Столыпин, Пётр Аркадьевич'],
    'per_nicholas2': ['Николай II'],
    'per_lenin': ['Ленин, Владимир Ильич'],
    'per_zhukov': ['Жуков, Георгий Константинович'],
    'per_korolev': ['Королёв, Сергей Павлович'],
    'per_gagarin': ['Гагарин, Юрий Алексеевич'],
    'per_kurchatov': ['Курчатов, Игорь Васильевич'],
    'bld_pokrov': ['Храм Василия Блаженного'],
    'bld_arch': ['Триумфальная арка (Москва)'],
    'bld_saviour': ['Храм Христа Спасителя'],
    'bld_kolomen': ['Церковь Вознесения в Коломенском'],
    'bld_kazan': ['Казанский собор (Москва)'],
    'bld_column': ['Александровская колонна'],
    'bld_blood': ['Спас на Крови'],
    'bld_chesme': ['Чесменская церковь'],
    'bld_narva': ['Нарвские триумфальные ворота'],
    'bld_millennium': ['Тысячелетие России (памятник)', 'Памятник «Тысячелетие России»'],
    'bld_vladimir': ['Владимирский собор (Киев)'],
    'bld_sofia': ['Софийский собор (Киев)'],
    'art001': ['Запорожцы (картина)', 'Запорожцы пишут письмо турецкому султану'],
    'art002': ['Иван Грозный и сын его Иван 16 ноября 1581 года'],
    'art003': ['Не ждали (картина Репина)', 'Не ждали'],
    'art004': ['Крестный ход в Курской губернии'],
    'art005': ['Боярыня Морозова (картина)'],
    'art006': ['Меншиков в Берёзове'],
    'art007': ['Покорение Сибири Ермаком'],
    'art008': ['Переход Суворова через Альпы (картина)'],
    'art009': ['Богатыри (картина)', 'Богатыри (картина Васнецова)'],
    'art010': ['Алёнушка (картина)', 'Алёнушка (картина Васнецова)'],
    'art011': ['Витязь на распутье'],
    'art012': ['Иван-царевич на Сером Волке'],
    'art013': ['Последний день Помпеи'],
    'art014': ['Всадница (картина Брюллова)', 'Всадница (картина)'],
    'art015': ['Явление Христа народу'],
    'art016': ['Тройка (картина Перова)', 'Тройка (картина)'],
    'art017': ['Охотники на привале'],
    'art018': ['Неизвестная (картина Крамского)', 'Неизвестная (картина)'],
    'art019': ['Христос в пустыне (картина Крамского)', 'Христос в пустыне'],
    'art020': ['Утро в сосновом лесу'],
    'art021': ['Рожь (картина)', 'Рожь (картина Шишкина)'],
    'art022': ['Золотая осень (картина Левитана)', 'Золотая осень (картина)'],
    'art023': ['Над вечным покоем'],
    'art024': ['Девочка с персиками'],
    'art025': ['Апофеоз войны'],
    'art026': ['Сватовство майора'],
    'art027': ['Московский дворик (картина)', 'Московский дворик'],
    'art028': ['Лунная ночь на Днепре'],
    'art029': ['Купчиха за чаем'],
    'art030': ['Купание красного коня'],
    'art031': ['Демон сидящий'],
    'art032': ['Пётр I допрашивает царевича Алексея Петровича в Петергофе'],
    'art033': ['Княжна Тараканова (картина)', 'Княжна Тараканова (картина Флавицкого)'],
    'art034': ['Неравный брак (картина)', 'Неравный брак'],
    'art035': ['Кружевница (картина Тропинина)', 'Кружевница (картина)'],
    'art036': ['Портрет А. С. Пушкина (Кипренский)', 'Портрет Пушкина (Кипренский)'],
    'art037': ['Портрет М. И. Лопухиной'],
    'art038': ['Всюду жизнь'],
    'art039': ['Земство обедает'],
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
