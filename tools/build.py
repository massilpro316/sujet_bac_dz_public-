#!/usr/bin/env python3
"""
Build the styled legal pages from the Markdown sources.

  pip install markdown
  python3 tools/build.py

Sources:  content/privacy-policy.md, content/terms.md
          (each has an Arabic <div dir="rtl"> block and an English <div dir="ltr"> block)
Output:   index.html, privacy-policy.html, terms.html  (served by GitHub Pages)
"""
import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
CONTACT = 'contact@sujetbacdz.com'

PAGES = {
    'privacy-policy': {
        'icon': 'shield',
        'ar': {'title': 'سياسة الخصوصية', 'lead': 'كيف يتعامل تطبيق SujetBacDz مع معلوماتك، وما الذي يبقى على هاتفك، وما هي حقوقك.'},
        'en': {'title': 'Privacy Policy', 'lead': 'How the SujetBacDz app handles your information, what stays on your device, and your rights.'},
    },
    'terms': {
        'icon': 'file',
        'ar': {'title': 'الشروط والأحكام', 'lead': 'القواعد التي تنظّم استخدامك لتطبيق SujetBacDz ومشاركتك للوثائق.'},
        'en': {'title': 'Terms and Conditions', 'lead': 'The rules for using the SujetBacDz app and sharing documents.'},
    },
}

UI = {
    'ar': {'privacy': 'سياسة الخصوصية', 'terms': 'الشروط والأحكام', 'toc': 'المحتويات', 'effective': 'تاريخ السريان',
           'app': 'تطبيق SujetBacDz', 'q': 'هل لديك سؤال؟', 'qsub': 'نجيب على كل الرسائل في أقرب وقت.', 'mail': 'راسلنا',
           'home': 'الوثائق القانونية', 'homeLead': 'سياسة الخصوصية والشروط والأحكام الخاصة بتطبيق SujetBacDz لمواضيع البكالوريا الجزائرية.',
           'read': 'اقرأ ←', 'site': 'الموقع'},
    'en': {'privacy': 'Privacy Policy', 'terms': 'Terms and Conditions', 'toc': 'Contents', 'effective': 'Effective date',
           'app': 'SujetBacDz app', 'q': 'Have a question?', 'qsub': 'We reply to every message as soon as we can.', 'mail': 'Email us',
           'home': 'Legal documents', 'homeLead': 'Privacy Policy and Terms and Conditions for the SujetBacDz Algerian Baccalaureate app.',
           'read': 'Read →', 'site': 'Website'},
}

ICONS = {
    'shield': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>',
    'file': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
    'calendar': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/></svg>',
}


def t(key):
    """Both languages for a UI string."""
    return f'<span data-lang-inline="ar">{UI["ar"][key]}</span><span data-lang-inline="en">{UI["en"][key]}</span>'


def split_langs(md_text):
    md_text = re.sub(r'^---\n.*?\n---\n', '', md_text, flags=re.S)
    blocks = {}
    for m in re.finditer(r'<div dir="(rtl|ltr)" lang="(ar|en)"[^>]*>(.*?)</div>', md_text, flags=re.S):
        blocks[m.group(2)] = m.group(3).strip()
    return blocks


def render_block(md_text, lang, page):
    # take out H1 and effective date (shown in the hero)
    md_text = re.sub(r'^# .*\n', '', md_text, count=1, flags=re.M)
    date = ''
    m = re.search(r'^\*\*(?:تاريخ السريان|Effective date):\*\*\s*(.+)$', md_text, flags=re.M)
    if m:
        date = m.group(1).strip()
        md_text = md_text.replace(m.group(0), '', 1)
    # drop the final "Contact" section: replaced by the contact card
    md_text = re.sub(r'\n## \d+\.\s*(?:التواصل|Contact)\s*\n.*$', '\n', md_text, flags=re.S)

    # Python-Markdown needs a blank line before a list that follows a paragraph
    md_text = re.sub(r'(?m)^([^\n\-|].*)\n(- )', r'\1\n\n\2', md_text)
    body = markdown.markdown(md_text, extensions=['tables'])
    body = body.replace('href="privacy-policy"', 'href="privacy-policy.html"').replace('href="terms"', 'href="terms.html"')
    body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)
    body = re.sub(r'<table>(.*?)</table>', r'<div class="table-wrap"><table>\1</table></div>', body, flags=re.S)

    toc = []

    def h2(match):
        text = match.group(1)
        n = re.match(r'(\d+)\.\s*(.*)', text)
        idx = len(toc) + 1
        anchor = f'{lang}-{idx}'
        if n:
            toc.append((anchor, f'{n.group(1)}. {n.group(2)}'))
            return f'<h2 id="{anchor}"><span class="num">{n.group(1)}</span><span>{n.group(2)}</span></h2>'
        toc.append((anchor, text))
        return f'<h2 id="{anchor}">{text}</h2>'

    body = re.sub(r'<h2>(.*?)</h2>', h2, body)
    # first un-numbered section (باختصار / Summary) → highlighted box
    body = re.sub(r'(<h2 id="[^"]+">(?:باختصار|Summary)</h2>\s*<ul>.*?</ul>)', r'<section class="summary">\1</section>', body, count=1, flags=re.S)

    contact = f'''<div class="contact">
  <div><b>{UI[lang]["q"]}</b><span>{UI[lang]["qsub"]}</span></div>
  <a class="btn" href="mailto:{CONTACT}">{ICONS["mail"]}<span dir="ltr">{CONTACT}</span></a>
</div>'''
    toc_html = ''.join(f'<li><a href="#{a}">{html.escape(re.sub("<[^>]+>", "", x))}</a></li>' for a, x in toc)
    return body + contact, toc_html, date


def shell(page_key, title_ar, title_en, main_html, active=None):
    nav = ''.join(
        f'<a href="{k}.html"{" aria-current=\"page\"" if k == active else ""}>{t("privacy" if k == "privacy-policy" else "terms")}</a>'
        for k in ('privacy-policy', 'terms')
    )
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_ar} — SujetBacDz</title>
<meta name="description" content="{title_en} — SujetBacDz">
<meta name="theme-color" content="#0d7d6b">
<link rel="icon" href="assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<style>[data-lang-inline]{{display:none}}html[lang="ar"] [data-lang-inline="ar"],html[lang="en"] [data-lang-inline="en"]{{display:inline}}</style>
</head>
<body>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="index.html"><img src="assets/logo.png" alt="" width="40" height="40"><b>SujetBac<span>Dz</span></b></a>
    <nav class="nav">{nav}</nav>
    <div class="lang" role="group" aria-label="Language">
      <button type="button" data-set-lang="ar" aria-pressed="true">عربي</button>
      <button type="button" data-set-lang="en" aria-pressed="false">EN</button>
    </div>
  </div>
</header>
{main_html}
<footer>
  <div class="wrap">
    <span>© 2026 SujetBacDz</span>
    <nav>
      <a href="privacy-policy.html">{t("privacy")}</a>
      <a href="terms.html">{t("terms")}</a>
      <a href="https://sujetbacdz.com" target="_blank" rel="noopener">{t("site")}</a>
      <a href="mailto:{CONTACT}" dir="ltr">{CONTACT}</a>
    </nav>
  </div>
</footer>
<script>
(function () {{
  var root = document.documentElement;
  function stored() {{ try {{ return localStorage.getItem('lang'); }} catch (e) {{ return null; }} }}
  function store(l) {{ try {{ localStorage.setItem('lang', l); }} catch (e) {{}} }}
  function setLang(l, save) {{
    root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {{ b.setAttribute('aria-pressed', String(b.dataset.setLang === l)); }});
    var t = document.querySelector('[data-title-' + l + ']');
    if (t) document.title = t.getAttribute('data-title-' + l) + ' — SujetBacDz';
    if (save) {{ store(l); var u = new URL(location); u.searchParams.set('lang', l); history.replaceState(null, '', u); }}
    spy();
  }}
  var q = new URLSearchParams(location.search).get('lang');
  var l = q || stored() || ((navigator.language || 'ar').slice(0, 2) === 'ar' ? 'ar' : (navigator.language || '').slice(0, 2) === 'en' ? 'en' : 'ar');
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {{ b.addEventListener('click', function () {{ setLang(b.dataset.setLang, true); }}); }});

  // highlight the current section in the table of contents
  var obs;
  function spy() {{
    if (obs) obs.disconnect();
    var block = document.querySelector('[data-lang-block="' + root.lang + '"]');
    if (!block || !('IntersectionObserver' in window)) return;
    var links = {{}};
    block.querySelectorAll('.toc a').forEach(function (a) {{ links[a.getAttribute('href').slice(1)] = a; }});
    obs = new IntersectionObserver(function (entries) {{
      entries.forEach(function (e) {{
        if (e.isIntersecting && links[e.target.id]) {{
          Object.values(links).forEach(function (a) {{ a.classList.remove('active'); }});
          links[e.target.id].classList.add('active');
        }}
      }});
    }}, {{ rootMargin: '-90px 0px -70% 0px' }});
    block.querySelectorAll('.doc h2[id]').forEach(function (h) {{ obs.observe(h); }});
  }}
  setLang(l === 'en' ? 'en' : 'ar', false);
}})();
</script>
</body>
</html>
'''


def build_page(key):
    cfg = PAGES[key]
    blocks = split_langs((ROOT / 'content' / f'{key}.md').read_text(encoding='utf-8'))
    parts = []
    for lang in ('ar', 'en'):
        body, toc, date = render_block(blocks[lang], lang, key)
        c = cfg[lang]
        parts.append(f'''<div data-lang-block="{lang}" lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}" data-title-{lang}="{c["title"]}">
<section class="hero">
  <div class="wrap">
    <span class="eyebrow">{ICONS[cfg["icon"]].replace("<svg", "<svg width=\"16\" height=\"16\"")}{UI[lang]["app"]}</span>
    <h1>{c["title"]}</h1>
    <p>{c["lead"]}</p>
    <div class="meta">
      <span class="chip">{ICONS["calendar"]}{UI[lang]["effective"]}: {date}</span>
      <span class="chip">{ICONS["phone"]}Android · iOS</span>
    </div>
  </div>
</section>
<div class="wrap layout">
  <aside class="toc"><h2>{UI[lang]["toc"]}</h2><ol>{toc}</ol></aside>
  <article class="doc">
{body}
  </article>
</div>
</div>''')
    out = shell(key, cfg['ar']['title'], cfg['en']['title'], '\n'.join(parts), active=key)
    (ROOT / f'{key}.html').write_text(out, encoding='utf-8')
    print(f'✓ {key}.html')


def build_index():
    parts = []
    for lang in ('ar', 'en'):
        cards = ''.join(f'''<a class="card" href="{k}.html?lang={lang}">
  <div class="icon">{ICONS[PAGES[k]["icon"]]}</div>
  <h2>{PAGES[k][lang]["title"]}</h2>
  <p>{PAGES[k][lang]["lead"]}</p>
  <div class="go">{UI[lang]["read"]}</div>
</a>''' for k in PAGES)
        parts.append(f'''<div data-lang-block="{lang}" lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}" data-title-{lang}="{UI[lang]["home"]}">
<section class="hero"><div class="wrap">
  <span class="eyebrow">{UI[lang]["app"]}</span>
  <h1>{UI[lang]["home"]}</h1>
  <p>{UI[lang]["homeLead"]}</p>
</div></section>
<div class="wrap cards">{cards}</div>
</div>''')
    (ROOT / 'index.html').write_text(shell('index', UI['ar']['home'], UI['en']['home'], '\n'.join(parts)), encoding='utf-8')
    print('✓ index.html')


if __name__ == '__main__':
    for k in PAGES:
        build_page(k)
    build_index()
