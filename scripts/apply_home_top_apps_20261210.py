#!/usr/bin/env python3
"""トップ(17言語)のファーストビューに主力5本+Play ボタンを置き、計測を直す(2026-12-10)。
再実行しても二重に入らない。使い方: python3 scripts/apply_home_top_apps_20261210.py
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGS = ["en", "ja", "zh", "zh-TW", "ko", "es", "pt", "fr", "de", "it", "ru", "ar", "th", "id", "tr", "nl", "vi"]
GA_ID = "G-5Z588FVC81"

# (slug, 表示名, パッケージ, アイコン)
APPS = [
    ("debate-me", "Debate Me", "jp.appdevelopsk.debate_me", "/icons/debate-me.png"),
    ("future-me", "FutureMe", "com.futureme.future_me", "/icons/future-me.png"),
    ("idea-market", "Idea Market", "jp.appdevelopsk.ideamarket", "/icons/apps/idea-market.png"),
    ("dotchi", "Dotchi", "com.dotchi.dotchi_app", None),
    ("tappitsu-battle", "Tappitsu Battle", "jp.appdevelopsk.tappitsubattle", "/icons/apps/tappitsu-battle.png"),
]
# トップの辞書(APP_DESC)に無い2本の1行説明
DESC = {
    "en": ("Browse startup ideas and post your own.", "This-or-that polls — vote and see the split."),
    "ja": ("起業アイデアを見つけて、自分の案も投稿。", "どっち派？2択の投票で結果がすぐ分かる。"),
    "zh": ("浏览创业点子，发布你的想法。", "二选一投票，立即查看结果。"),
    "zh-TW": ("瀏覽創業點子，發表你的想法。", "二選一投票，立即查看結果。"),
    "ko": ("창업 아이디어를 둘러보고 내 아이디어도 올려보세요.", "둘 중 하나 투표 — 결과를 바로 확인하세요."),
    "es": ("Explora ideas de negocio y publica la tuya.", "Encuestas de esto o aquello: vota y mira el resultado."),
    "pt": ("Explore ideias de negócio e publique a sua.", "Enquetes de isto ou aquilo: vote e veja o resultado."),
    "fr": ("Parcourez des idées de startup et publiez la vôtre.", "Sondages « ceci ou cela » : votez et voyez le résultat."),
    "de": ("Start-up-Ideen entdecken und eigene posten.", "Entweder-oder-Umfragen: abstimmen und Ergebnis sehen."),
    "it": ("Esplora idee di business e pubblica la tua.", "Sondaggi «questo o quello»: vota e guarda il risultato."),
    "ru": ("Смотрите идеи для стартапов и публикуйте свои.", "Опросы «или-или»: голосуйте и смотрите результат."),
    "ar": ("تصفّح أفكار المشاريع وانشر فكرتك.", "استطلاعات «هذا أم ذاك»: صوّت وشاهد النتيجة."),
    "th": ("ดูไอเดียธุรกิจและโพสต์ไอเดียของคุณ", "โพลสองตัวเลือก โหวตแล้วดูผลทันที"),
    "id": ("Jelajahi ide bisnis dan posting idemu sendiri.", "Polling pilih A atau B: pilih dan lihat hasilnya."),
    "tr": ("Girişim fikirlerini keşfet, kendi fikrini paylaş.", "İkisinden biri anketleri: oy ver, sonucu gör."),
    "nl": ("Bekijk startup-ideeën en plaats je eigen idee.", "Dit-of-dat-polls: stem en bekijk de uitslag."),
    "vi": ("Khám phá ý tưởng khởi nghiệp và đăng ý tưởng của bạn.", "Bình chọn A hay B: bỏ phiếu và xem kết quả."),
}

CSS = """    /* 主力アプリ(ファーストビュー) 2026-12-10 */
    /* nav{position:fixed} が <nav class="discovery-links"> にも効き、分類チップが画面上部に貼り付いて見出しとナビを隠していた */
    .discovery-links{position:static;background:none;-webkit-backdrop-filter:none;backdrop-filter:none;border-bottom:0;z-index:auto}
    .hero-content{width:100%}
    .top-apps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;max-width:760px;margin:0 auto 22px;text-align:left}
    .top-app{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:14px;background:var(--bg-card);border:1px solid rgba(255,255,255,.08)}
    .top-app-main{display:flex;align-items:center;gap:10px;flex:1;min-width:0;text-decoration:none;color:inherit}
    .top-app-main img,.top-app-ph{width:44px;height:44px;border-radius:11px;flex-shrink:0;object-fit:cover}
    .top-app-ph{display:flex;align-items:center;justify-content:center;background:rgba(108,123,255,.18);font-size:1rem}
    .top-app-txt{min-width:0}
    .top-app-txt b,.top-app-txt span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .top-app-txt b{font-size:.95rem}
    .top-app-txt span{font-size:.78rem;color:var(--text-secondary)}
    .top-app-play,.top-app-web{flex-shrink:0;border-radius:999px;font-size:.8rem;font-weight:700;text-decoration:none;white-space:nowrap}
    .top-app-play{padding:8px 12px;background:var(--accent);color:#fff}
    .top-app-web{padding:7px 10px;border:1px solid rgba(155,169,255,.5);color:var(--text-primary)}
    .top-app a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
    @media (max-width: 768px) {
      .hero { padding-top: 84px; }
      .hero h1 { font-size: 2rem; margin-bottom: 12px; }
      .hero p { margin-bottom: 18px; }
      .top-apps { grid-template-columns: minmax(0,1fr); gap: 8px; }
    }
"""

OLD_HANDLER = """      if (/play\\.google\\.com|apps\\.apple\\.com/.test(href)) {
        gtag('event', 'download_click', {
          store: /apple/.test(href) ? 'app_store' : 'google_play',
          location: a.closest('footer') ? 'footer' : (a.closest('.hero') ? 'hero' : 'other'),
          link_url: href
        });
      } else if (a.classList.contains('discovery-link')) {
        gtag('event', 'discovery_nav_click', { guide: a.getAttribute('data-guide') || 'catalog', origin: 'homepage' });
      } else if (a.classList.contains('app-card')) {
        gtag('event', 'app_detail_click', { app_slug: href.replace(/^support\\//, '').replace(/\\/$/, ''), placement: 'homepage_card' });
      }"""
NEW_HANDLER = """      var top = a.closest('.top-apps');
      if (/play\\.google\\.com|apps\\.apple\\.com/.test(href)) {
        var dl = {
          store: /apple/.test(href) ? 'app_store' : 'google_play',
          location: top ? 'hero_top_apps' : (a.closest('footer') ? 'footer' : (a.closest('.hero') ? 'hero' : 'other')),
          link_url: href
        };
        if (a.getAttribute('data-app')) dl.app_slug = a.getAttribute('data-app');
        gtag('event', 'download_click', dl);
      } else if (a.classList.contains('discovery-link') || a.classList.contains('top-app-web')) {
        gtag('event', 'discovery_nav_click', { guide: a.getAttribute('data-guide') || 'catalog', origin: top ? 'home_top_apps' : 'homepage' });
      } else if (a.classList.contains('app-card') || a.classList.contains('top-app-main')) {
        var slug = a.getAttribute('data-app') || href.replace(/^\\/?support\\//, '').replace(/\\/.*$/, '');
        if (top) gtag('event', 'app_detail_click', { app_slug: slug, placement: 'home_top_apps' });
        else gtag('event', 'app_detail_click', { app_slug: slug, placement: 'homepage_card' });
      }"""


def play_url(pkg, slug):
    ref = "utm_source%3Dappdevelopsk%26utm_medium%3Dweb%26utm_campaign%3Dhome_top%26utm_content%3D" + slug
    return ("https://play.google.com/store/apps/details?id=%s&amp;utm_source=appdevelopsk&amp;utm_medium=web"
            "&amp;utm_campaign=home_top&amp;utm_content=%s&amp;referrer=%s" % (pkg, slug, ref))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def once(text, old, new, what, path):
    if text.count(old) != 1:
        sys.exit("%s: %s が %d 箇所(1箇所のはず)" % (path, what, text.count(old)))
    return text.replace(old, new)


def block(lang, html):
    sub = "" if lang == "en" else lang + "/"
    dlang = "zh_TW" if lang == "zh-TW" else lang
    m = re.search(r'<a href="([^"]+)" class="btn btn-secondary">([^<]+)</a>', html)
    all_href, all_text = m.group(1), m.group(2)
    rows = []
    for slug, name, pkg, icon in APPS:
        if slug in ("idea-market", "dotchi"):
            desc = DESC[lang][0 if slug == "idea-market" else 1]
        else:
            d = re.search(r'<p data-app-desc="%s">([^<]*)</p>' % slug, html)
            desc = d.group(1) if d else ""
        img = ('<img src="%s" alt="" width="44" height="44">' % icon) if icon else '<span class="top-app-ph" aria-hidden="true">A/B</span>'
        txt = '<span class="top-app-txt"><b>%s</b><span data-app-desc="%s">%s</span></span>' % (name, slug, desc)
        if slug == "dotchi":  # 紹介ページが無いのでウェブ投票へ
            main = '<a class="top-app-main top-app-web-main" data-app="dotchi" href="https://dotchi.appdevelopsk.com/q">%s%s</a>' % (img, txt)
        else:
            main = '<a class="top-app-main" data-app="%s" href="/support/%s/%s">%s%s</a>' % (slug, slug, sub, img, txt)
        web = ""
        if slug == "debate-me":
            web = '<a class="top-app-web" data-guide="debate-topics" href="https://debateme.appdevelopsk.com/t/%s" aria-label="%s — Web">Web</a>' % (dlang, name)
        play = '<a class="top-app-play" data-app="%s" href="%s" target="_blank" rel="noopener" aria-label="%s — Google Play">Google Play</a>' % (slug, play_url(pkg, slug), name)
        rows.append('      <div class="top-app">%s%s%s</div>' % (main, web, play))
    return ('    <div class="top-apps" id="top-apps">\n' + "\n".join(rows) + "\n    </div>\n"), all_href, all_text


def js_desc():
    items = []
    for lang in LANGS:
        key = "zh_TW" if lang == "zh-TW" else lang
        items.append('%s:{"idea-market":"%s","dotchi":"%s"}' % (key, DESC[lang][0].replace('"', '\\"'), DESC[lang][1].replace('"', '\\"')))
    return ("const TOP_APPS_DESC={" + ",".join(items) + "};\n"
            "Object.keys(TOP_APPS_DESC).forEach(lang=>{if(APP_DESC[lang])Object.assign(APP_DESC[lang],TOP_APPS_DESC[lang]);});\n")


def patch_home(lang):
    path = ROOT / ("index.html" if lang == "en" else lang + "/index.html")
    html = path.read_text(encoding="utf-8")
    if 'id="top-apps"' in html:
        return "済"
    blk, _, _ = block(lang, html)
    html = once(html, "    .discovery-links{display:flex", CSS + "    .discovery-links{display:flex", "CSS 挿入位置", path)
    html = once(html, '    <div class="hero-buttons">', blk + '    <div class="hero-buttons">', "hero-buttons", path)
    html = once(html, OLD_HANDLER, NEW_HANDLER, "クリック計測", path)
    html = once(html, "// Re-apply to current lang", js_desc() + "// Re-apply to current lang", "APP_DESC 追記位置", path)
    if lang == "en":  # /apps と /apps.html の二重計上をやめる
        html = html.replace('href="apps.html?goal=', 'href="/apps?goal=').replace('href="apps.html"', 'href="/apps"')
    path.write_text(html, encoding="utf-8")
    return "更新"


def ga_snippet(lang):
    return """<!-- GA4 (2026-12-10: 言語別一覧は計測タグが無かった) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','%s');
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href')||'';
if(/play\\.google\\.com/.test(h)){gtag('event','download_click',{store:'google_play',location:'catalog_locale',link_url:h});}
else if(a.classList.contains('app')){gtag('event','app_detail_click',{app_slug:h.replace(/^\\/?support\\//,'').replace(/\\/.*$/,''),placement:'catalog_%s'});}
},true);
</script>
""" % (GA_ID, GA_ID, lang)


def patch_catalog(lang):
    path = ROOT / lang / "apps" / "index.html"
    html = path.read_text(encoding="utf-8")
    if "googletagmanager" in html:
        return "済"
    html = once(html, "</head>", ga_snippet(lang) + "</head>", "</head>", path)
    path.write_text(html, encoding="utf-8")
    return "更新"


if __name__ == "__main__":
    for lang in LANGS:
        print(lang, "top:", patch_home(lang), "apps:", patch_catalog(lang) if lang != "en" else "-")
