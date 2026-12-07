"""Build the Polish and English static pages. Requires Python 3.9 or newer."""
from datetime import date
from html import escape
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
CONTENT = ROOT / 'content'
LANGUAGES = ('pl', 'en')
PHOTOS = json.loads((CONTENT / 'photos.json').read_text(encoding='utf-8'))
REVIEWS = json.loads((CONTENT / 'reviews.json').read_text(encoding='utf-8'))
CATEGORIES = {
    'strollers': ('Do wózków', 'Strollers', 'thule-double-organiser'),
    'trailers': ('Do przyczepek', 'Bike trailers', 'thule-bike'),
    'chairs': ('Do krzesełek', 'High chairs', 'hauck-trofast'),
    'bikes': ('Na rower i jeździk', 'Bikes & ride-ons', 'scoot-basket'),
    'home': ('Do domu', 'At home', 'trofast-lego'),
}
PAGES = {
    'home': ('index.html', 'en/index.html'),
    'catalog': ('katalog/index.html', 'en/catalog/index.html'),
    'custom': ('wlasny-projekt/index.html', 'en/custom-project/index.html'),
    'enquiry': ('zapytanie/index.html', 'en/enquiry/index.html'),
    'contact': ('kontakt/index.html', 'en/contact/index.html'),
}
PRODUCTS = {}
for line in (CONTENT / 'products.txt').read_text(encoding='utf-8').splitlines():
    folder, category, brand, pl, en, fit, desc_pl, desc_en, notes_pl, notes_en, _ = line.split('|')
    slug = folder.replace('_', '-').replace(' ', '-')
    PRODUCTS[slug] = dict(
        name=(pl, en), description=(desc_pl, desc_en), fit_notes=(notes_pl, notes_en),
        category=category, brand=brand, fit=fit,
    )
    PAGES[slug] = (f'katalog/{slug}/index.html', f'en/catalog/{slug}/index.html')

SITE_URL = os.environ.get('FORME_SITE_URL', '').rstrip('/')


class Page:
    def __init__(self, language, page):
        self.lang = language
        self.index = LANGUAGES.index(language)
        self.page = page
        self.path = PAGES[page][self.index]
        self.directory = str(Path(self.path).parent)

    def t(self, pl, en):
        return pl if self.lang == 'pl' else en

    def link(self, page, index=None):
        return os.path.relpath(PAGES[page][self.index if index is None else index], self.directory)

    def asset(self, name):
        return os.path.relpath(f'assets/{name}', self.directory)

    def image(self, slug, *, full=False, eager=False, secondary=False):
        product = PRODUCTS[slug]
        source = PHOTOS[slug][0] if full else f'{slug}-thumb.jpg'
        alt = '' if secondary else f"{self.t(*product['name'])} · {product['fit']}"
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<img src="{self.asset("photos/" + source)}" alt="{escape(alt)}" decoding="async" {load}>'

    def button(self, label, page, style='primary'):
        return f'<a class="button {style}" href="{self.link(page)}">{label}</a>'

    def shell(self, title, description, body, cover=None):
        t = self.t
        short_title = title + ' | FORME'
        links = (
            ('catalog', t('Katalog', 'Catalog')),
            ('custom', t('Własny projekt', 'Custom project')),
            ('contact', t('Kontakt', 'Contact')),
        )
        nav = ''.join(f'<a href="{self.link(page)}">{label}</a>' for page, label in links)
        switch = self.link(self.page, 1 - self.index)
        privacy = t('Zasady kontaktu', 'Contact and privacy')
        desc = escape(description)
        meta = ''
        if SITE_URL:
            url = f'{SITE_URL}/{self.path.removesuffix("index.html")}'
            alternates = ''.join(
                f'<link rel="alternate" hreflang="{lang}" href="{escape(SITE_URL + "/" + PAGES[self.page][i].removesuffix("index.html"))}">'
                for i, lang in enumerate(LANGUAGES)
            )
            image = escape(SITE_URL + '/assets/photos/' + PHOTOS[cover or 'thule-bike'][0])
            meta = f'<link rel="canonical" href="{escape(url)}">{alternates}<meta property="og:url" content="{escape(url)}"><meta property="og:image" content="{image}">'
        return f'''<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101821">
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(short_title)}">
<meta property="og:description" content="{desc}">
{meta}
<title>{escape(short_title)}</title>
<link rel="icon" type="image/svg+xml" sizes="any" href="{self.asset('favicon.svg')}">
<script src="{self.asset('theme.js')}"></script>
<link rel="stylesheet" href="{self.asset('style.css')}">
<script src="{self.asset('site.js')}" defer></script>
</head>
<body>
<a class="skip" href="#main">{t('Przejdź do treści', 'Skip to content')}</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="{self.link('home')}">FORME<span>.</span><small>{t('Studio obiektów', 'Object studio')}</small></a>
    <div class="header-right">
      <nav class="main-nav" id="main-nav" aria-label="{t('Nawigacja główna', 'Main navigation')}">{nav}</nav>
      <div class="header-actions">
        <button type="button" class="theme-toggle" data-theme-toggle aria-label="{t('Jasny motyw','Light theme')}" aria-pressed="false" hidden>
          <span data-theme-icon aria-hidden="true">☼</span>
        </button>
        <a class="language" href="{switch}" hreflang="{t('en','pl')}" lang="{t('en','pl')}" aria-label="{t('View in English','Zobacz po polsku')}">{t('EN', 'PL')}</a>
        <a class="enquiry-link" href="{self.link('enquiry')}">{t('Zapytanie', 'Enquiry')} <span data-count>0</span></a>
        <button type="button" class="menu-toggle" aria-expanded="false" aria-controls="main-nav" hidden>{t('Menu','Menu')}</button>
      </div>
    </div>
  </div>
</header>
<main id="main" class="container">{body}</main>
<footer class="site-footer"><div class="container footer-inner">
  <a class="brand" href="{self.link('home')}">FORME<span>.</span><small>{t('Studio obiektów', 'Object studio')}</small></a>
  <nav aria-label="{t('Stopka','Footer')}">{nav}<a href="{self.link('contact')}#privacy">{privacy}</a></nav>
</div></footer>
<p class="sr-only" data-live aria-live="polite"></p>
</body>
</html>
'''

    def add(self, slug):
        name = self.t(*PRODUCTS[slug]['name'])
        return f'''<button class="button secondary add" type="button" data-add="{slug}"
            data-name="{escape(name)}" data-fit="{escape(PRODUCTS[slug]['fit'])}"
            aria-pressed="false">{self.t('+ Dodaj do zapytania', '+ Add to enquiry')}</button>'''

    def card(self, slug):
        p = PRODUCTS[slug]
        name = self.t(*p['name'])
        return f'''<article class="product-card" data-item data-category="{p['category']}" data-brand="{escape(p['brand'])}">
  <a class="product-photo" href="{self.link(slug)}" aria-label="{escape(name)}: {escape(p['fit'])}">{self.image(slug, secondary=True)}</a>
  <div class="product-info"><p class="model">{escape(p['fit'])}</p>
    <h3><a href="{self.link(slug)}">{escape(name)}</a></h3>
    {self.add(slug)}
  </div>
</article>'''

    def home(self):
        t = self.t
        intro = t('Akcesoria drukowane w 3D do wózków, przyczepek i krzesełek. Zobacz, co pasuje do Twojego sprzętu.',
                  '3D printed accessories for strollers, bike trailers and high chairs. Find what fits your gear.')
        hero_photos = (
            self.image('thule-double-organiser', full=True, eager=True),
            self.image('stokke-tray', eager=True),
        )
        categories = ''.join(
            f'<a class="category" href="{self.link("catalog")}?category={category}">{self.image(slug, secondary=True)}<span>{escape(t(pl,en))}</span></a>'
            for category, (pl, en, slug) in CATEGORIES.items()
        )
        selected = ''.join(self.card(slug) for slug in ('thule-bike', 'qeridoo-mudguard', 'hauck-trofast'))
        content = f'''
<section class="hero">
  <div class="hero-intro">
    <h1>{t('Codzienność dopasowana do Ciebie.', 'Everyday life, designed around you.')}</h1>
    <p class="lead">{intro}</p>
    <div class="button-row">{self.button(t('Zobacz katalog','Browse the catalog'),'catalog')}
      {self.button(t('Własny projekt','Custom project'),'custom','secondary')}</div>
  </div>
  <div class="hero-products">{''.join(hero_photos)}</div>
</section>
<section class="section" aria-labelledby="categories-title">
  <div class="section-heading"><h2 id="categories-title">{t('Co chcesz dopasować?', 'What are you fitting out?')}</h2>
    <a href="{self.link('catalog')}" class="text-link">{t('Cały katalog','Full catalog')}</a></div>
  <div class="categories">{categories}</div>
</section>
<section class="section" aria-labelledby="selected-title">
  <div class="section-heading"><h2 id="selected-title">{t('Wybrane produkty','Selected products')}</h2></div>
  <div class="products">{selected}</div>
</section>
{self.reviews()}
<section class="custom-panel">
  <div><p class="eyebrow">{t('Projekt indywidualny','Custom project')}</p>
  <h2>{t('Opowiedz, czego potrzebujesz.', 'Tell me what you need.')}</h2>
  <p>{t('Wystarczy opis. Zdjęcie, szkic lub plik 3D możesz dołączyć opcjonalnie.',
        'Start with a description. A photo, sketch or 3D file is optional.')}</p></div>
  {self.button(t('Opisz pomysł','Describe your idea'),'custom')}
</section>
'''
        return self.shell(t('Akcesoria do wózków, przyczepek i krzesełek','Accessories for strollers, trailers and high chairs'),
                          intro, content, 'thule-double-organiser')

    def reviews(self):
        if not REVIEWS:
            return ''

        t = self.t

        def date_label(iso):
            labels = date.fromisoformat(iso)
            return labels.strftime(t('%d.%m.%Y', '%d %b %Y'))

        platforms = []
        for review in REVIEWS:
            source = escape(review['source'])
            count = review['count']
            # Polish counts use a different ending for 1 and for 2 to 4.
            plural = 'oceny' if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14) else 'ocen'
            count_label = t('ocena' if count == 1 else plural, 'rating' if count == 1 else 'ratings')
            score = escape(str(review['score']).replace('.', ',') if self.lang == 'pl' else str(review['score']))
            snapshot = escape(review['date'])
            five_star = review.get('five_star_count')
            breakdown = (t(f'{five_star} na 5/5', f'{five_star} at 5/5')
                         if five_star is not None else '')
            metrics = ''.join(
                f'<div><dt>{escape(metric[self.lang])}</dt><dd>{metric["count"]}</dd></div>'
                for metric in review.get('highlights', [])
            )
            highlights = f'<dl class="review-highlights">{metrics}</dl>' if metrics else ''
            examples = ''.join(
                f'''<li>
  <strong>{escape(example[self.lang])}</strong>
  <p><span class="review-star" aria-hidden="true">★</span> {escape(example["score"])} <span aria-hidden="true">·</span>
  <time datetime="{escape(example["date"])}">{date_label(example["date"])}</time></p>
</li>'''
                for example in review.get('examples', [])
            )
            sample_section = (f'''<div class="review-examples">
  <h4>{t('Wybrane oceny akcesoriów 3D', 'Selected ratings for 3D printed accessories')}</h4>
  <ul>{examples}</ul>
</div>''' if examples else '')
            platforms.append(f'''<article class="review-panel">
  <div class="review-summary">
    <div>
      <h3>{t('Profil sprzedającego', 'Seller profile')} · {source}</h3>
      <p class="review-score"><span class="review-star" aria-hidden="true">★</span> {score}</p>
      <p>{count} {count_label}{f'<span aria-hidden="true"> · </span>{breakdown}' if breakdown else ''}</p>
    </div>
    {highlights}
  </div>
  {sample_section}
  <p class="review-date">{t('Oceny profilu obejmują wszystkie kategorie sprzedaży. Stan na',
                             'Profile ratings include all sales categories. As of')}
    <time datetime="{snapshot}">{date_label(review['date'])}</time>.</p>
</article>''')
        return f'''<section class="section" id="opinie" aria-labelledby="reviews-title">
  <div class="section-heading"><h2 id="reviews-title">{t('Oceny Klientów', 'Customer ratings')}</h2></div>
  <div class="reviews">{''.join(platforms)}</div>
</section>'''

    def catalog(self):
        t = self.t
        title = t('Katalog akcesoriów', 'Accessory catalog')
        desc = t('Wybierz model i dodaj interesujące Cię produkty do jednego zapytania.',
                 'Find your model and add the products you are interested in to one enquiry.')
        options = ''.join(f'<option value="{key}">{t(pl,en)}</option>' for key, (pl,en,_) in CATEGORIES.items())
        brands = ''.join(f'<option>{escape(brand)}</option>' for brand in sorted({p["brand"] for p in PRODUCTS.values()}))
        return self.shell(title, desc, f'''
<section class="page-heading"><p class="eyebrow">{t('Kolekcja FORME','FORME collection')}</p><h1>{title}</h1><p class="lead">{desc}</p></section>
<div class="filters" hidden data-filters>
  <label>{t('Szukaj produktu lub modelu','Search by product or model')}<input type="search" data-search placeholder="{t('np. Urban Glide','e.g. Urban Glide')}"></label>
  <label>{t('Kategoria','Category')}<select data-category-filter><option value="">{t('Wszystkie kategorie','All categories')}</option>{options}</select></label>
  <label>{t('Marka sprzętu','Equipment brand')}<select data-brand-filter><option value="">{t('Wszystkie marki','All brands')}</option>{brands}</select></label>
</div>
<p class="results-count" data-results aria-live="polite">{t('Liczba produktów','Products')}: {len(PRODUCTS)}</p>
<div class="products catalog-products">{''.join(self.card(slug) for slug in PRODUCTS)}</div>
<p class="empty" data-no-results hidden>{t('Brak produktów pasujących do filtrów. Zmień kategorię lub wpisz inną nazwę.',
                                            'No products match these filters. Change the category or try a different search.')}</p>
''')

    def product(self, slug):
        t = self.t
        p = PRODUCTS[slug]
        name, desc = t(*p['name']), t(*p['description'])
        gallery = PHOTOS[slug]
        category = t(*CATEGORIES[p['category']][:2])
        thumbs = []
        for i, photo in enumerate(gallery, 1):
            src = self.asset(f'photos/{photo}')
            label = t(f'Zdjęcie {i} z {len(gallery)}', f'Photo {i} of {len(gallery)}')
            thumbs.append(f'<a href="{src}" data-photo="{src}" aria-label="{label}" {"aria-current=true" if i == 1 else ""}><img src="{src}" alt="" loading="lazy"></a>')
        related = [key for key, item in PRODUCTS.items() if item['category'] == p['category'] and key != slug][:3]
        return self.shell(f"{name} · {p['fit']}", desc, f'''
<nav class="breadcrumb" aria-label="{t('Ścieżka','Breadcrumb')}"><a href="{self.link('catalog')}">{t('Katalog','Catalog')}</a>
  <span aria-hidden="true">/</span> <a href="{self.link('catalog')}?category={p['category']}">{category}</a></nav>
<div class="product-layout">
  <section class="gallery" aria-label="{t('Galeria produktu','Product gallery')}">
    <a class="gallery-main" data-large-photo href="{self.asset('photos/' + gallery[0])}">{self.image(slug, full=True, eager=True)}</a>
    <div class="thumbnails">{''.join(thumbs)}</div>
  </section>
  <section class="product-detail">
    <p class="eyebrow">{escape(p['fit'])}</p><h1>{escape(name)}</h1><p class="lead">{escape(desc)}</p>
    <div class="product-notes">
      <h2>{t('Dopasowanie i szczegóły','Fit and details')}</h2>
      <p>{escape(t(*p['fit_notes']))}</p>
    </div>
    <dl><div><dt>{t('Marka sprzętu','Equipment brand')}</dt><dd>{escape(p['brand'])}</dd></div>
    <div><dt>{t('Kategoria','Category')}</dt><dd>{category}</dd></div></dl>
    <div class="button-row">{self.add(slug)}{self.button(t('Przejdź do zapytania','Go to enquiry'),'enquiry','secondary')}</div>
  </section>
</div>
<section class="section"><div class="section-heading"><h2>{t('Z tej samej kategorii','From the same category')}</h2></div>
  <div class="products">{''.join(self.card(key) for key in related)}</div>
</section>''', slug)

    def form(self, kind):
        t = self.t
        attachment = ''
        if kind == 'custom':
            attachment = f'''<label>{t('Zdjęcie, szkic lub plik 3D (opcjonalnie)','Photo, sketch or 3D file (optional)')}
              <input name="attachment" type="file" accept=".jpg,.jpeg,.png,.webp,.pdf,.stl,.3mf,.step,.stp">
              <small>JPG, PNG, WebP, PDF, STL, 3MF, STEP · {t('do 8 MB','up to 8 MB')}</small></label>'''
        label = t('Opisz swój pomysł','Describe your idea') if kind == 'custom' else t('Wiadomość','Message')
        hint = t('Co ma robić? Gdzie będzie używane? Możesz podać wymiary lub model sprzętu.',
                 'What should it do? Where will it be used? You can include dimensions or the equipment model.') if kind == 'custom' else ''
        optional = t(' (opcjonalnie)',' (optional)') if kind == 'enquiry' else ''
        endpoint = os.path.relpath('api/send.php', self.directory)
        return f'''<form class="request-form" data-form action="{endpoint}" method="post" enctype="multipart/form-data">
  <input type="hidden" name="kind" value="{kind}"><input type="hidden" name="lang" value="{self.lang}">
  <input type="hidden" name="products" value="[]">
  <label hidden>{t('Zostaw puste','Leave blank')}<input type="text" name="website" autocomplete="off" tabindex="-1"></label>
  <div class="field-row">
    <label>{t('Imię (opcjonalnie)','Name (optional)')}<input name="name" autocomplete="name" maxlength="100"></label>
    <label>{t('Twój e-mail','Your email')}<input type="email" name="email" autocomplete="email" required maxlength="254"></label>
  </div>
  <label>{label}{optional}<textarea name="message" rows="5" maxlength="4000" {"required" if not optional else ""} placeholder="{escape(hint)}"></textarea></label>
  {attachment}
  <p class="detail-note"><a href="{self.link('contact')}#privacy">{t('Jak wykorzystuję dane z formularza','How I use form data')}</a></p>
  <button class="button primary" type="submit">{t('Wyślij wiadomość','Send message')}</button>
  <p role="status" class="form-status" data-status></p>
</form>'''

    def custom(self):
        t = self.t
        title = t('Własny projekt', 'Custom project')
        desc = t('Opisz przedmiot albo problem, który chcesz rozwiązać. Do pierwszej wiadomości wystarczy sam opis.',
                 'Describe the part you need or the problem you want to solve. A description is enough to get started.')
        return self.shell(title, desc, f'''
<div class="page-heading"><p class="eyebrow">{t('Projekt indywidualny','Made for your setup')}</p><h1>{title}</h1><p class="lead">{desc}</p></div>
<div class="form-layout"><aside class="info-panel">
  <h2>{t('Od opisu do projektu','From description to design')}</h2>
  <ol class="process"><li>{t('Napisz, czego potrzebujesz.','Tell me what you need.')}</li>
  <li>{t('Dopytam o szczegóły i sprawdzę, czy da się to wykonać.','I’ll ask for details and check what can be made.')}</li>
  <li>{t('Jeśli projekt jest możliwy, ustalimy zakres i kolejne kroki.','If the project is feasible, we’ll agree on scope and next steps.')}</li></ol>
  <div class="form-image">{self.image('thule-double-organiser', full=True)}</div>
</aside>{self.form('custom')}</div>''')

    def enquiry(self):
        t = self.t
        title = t('Twoje zapytanie', 'Your enquiry')
        desc = t('Wyślij jedną wiadomość o wszystkich wybranych produktach.', 'Send one message about all of your selected products.')
        items = {slug: dict(name=t(*p['name']), fit=p['fit'], url=self.link(slug)) for slug, p in PRODUCTS.items()}
        encoded = escape(json.dumps(items, ensure_ascii=False))
        return self.shell(title, desc, f'''
<div class="page-heading"><h1>{title}</h1><p class="lead">{desc}</p></div>
<div class="form-layout"><section class="info-panel">
  <h2>{t('Wybrane produkty','Selected products')}</h2>
  <ul class="selection" data-selection data-products="{encoded}"></ul>
  <p class="detail-note" data-empty>{t('Lista jest pusta. Dodaj produkty z katalogu.','Your list is empty. Add products from the catalog.')}</p>
  {self.button(t('Wróć do katalogu','Back to the catalog'),'catalog','secondary')}
</section>{self.form('enquiry')}</div>''')

    def contact(self):
        t = self.t
        title = t('Kontakt', 'Contact')
        desc = t('Masz pytanie o produkt, dopasowanie lub wysyłkę? Napisz do mnie.', 'Have a question about a product, fit or shipping? Get in touch.')
        return self.shell(title, desc, f'''
<div class="page-heading"><h1>{title}</h1><p class="lead">{desc}</p></div>
<div class="form-layout"><aside class="info-panel">
  <h2>{t('O czym chcesz porozmawiać?','What can I help with?')}</h2>
  <p>{t('Jeśli pytasz o kilka akcesoriów, dodaj je do wspólnego zapytania. W wiadomości możesz podać model i generację sprzętu.',
        'For questions about several accessories, add them to one enquiry. You can include the equipment model and generation in your message.')}</p>
  {self.button(t('Otwórz katalog','Open the catalog'),'catalog','secondary')}
</aside>{self.form('contact')}</div>
<section class="section privacy" id="privacy"><h2>{t('Dane z formularza','Form data')}</h2>
<p>{t('Adres e-mail i przesłaną treść wykorzystuję do obsługi zapytania. Nie musisz podawać nazwiska ani adresu dostawy na tym etapie. W razie pytań o dane skorzystaj z formularza kontaktowego.',
       'I use your email address and the information you send to respond to your enquiry. You do not need to provide your surname or delivery address at this stage. Please use the contact form for questions about your data.')}</p></section>''')


for lang in LANGUAGES:
    for key in PAGES:
        page = Page(lang, key)
        render = getattr(page, key, None) if key not in PRODUCTS else None
        output = DIST / page.path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render() if render else page.product(key), encoding='utf-8')
(DIST / 'api/products.json').write_text(
    json.dumps(
        {slug: f"{product['name'][0]} · {product['fit']}" for slug, product in PRODUCTS.items()},
        ensure_ascii=False,
        indent=2,
    ) + '\n',
    encoding='utf-8',
)
print(f'Built {len(PAGES) * len(LANGUAGES)} pages for {len(PRODUCTS)} products.')
