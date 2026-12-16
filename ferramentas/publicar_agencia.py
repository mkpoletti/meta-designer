# -*- coding: utf-8 -*-
"""Publica o site novo da agência (meta-designer/agencia*) dentro de site/ nas 3 versões.

  Brasil   agencia     -> /, /sites, /trafego-pago, /automacoes, /bater-a-meta   (versão principal, na raiz)
  Portugal agencia-pt  -> /pt, /pt/...
  Inglês   agencia-en  -> /en, /en/...

CSS e JS de cada versão ficam em /a/<versao>/ (mesma estrutura de pastas da fonte).
O script mete em cada página: canonical, hreflang, Open Graph, schema JSON-LD, seletor de idioma,
aviso de cookies e a medição (GA4 + Pixel + API de Conversões via config.js e medicao.js).
Uso: python ferramentas/publicar_agencia.py   (a partir de site/)
"""
import hashlib, html, json, os, re, shutil
from datetime import date
from urllib.parse import urljoin

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(SITE)
DOM = 'https://metadesigner.site'
HOJE = date.today().isoformat()

PAGINAS = ['', 'sites', 'trafego-pago', 'automacoes', 'bater-a-meta']
VERSOES = {
    'br': dict(src='agencia', lang='pt-BR', og='pt_BR', pais='BR', rot='BR', nome='Português (Brasil)'),
    'pt': dict(src='agencia-pt', lang='pt-PT', og='pt_PT', pais='PT', rot='PT', nome='Português (Portugal)'),
    'en': dict(src='agencia-en', lang='en', og='en_US', pais='INT', rot='EN', nome='English'),
}
LEGAL = {
    'br': ('/privacidade', '/termos', 'Privacidade', 'Termos de uso'),
    'pt': ('/pt/privacidade', '/pt/termos', 'Privacidade', 'Termos de utilização'),
    'en': ('/en/privacy', '/en/terms', 'Privacy', 'Terms of use'),
}
COOKIES = {
    'br': dict(txt='Usamos cookies essenciais para o site funcionar. Com a sua autorização, usamos também cookies de estatística, para melhorar o site, e de marketing, para medir nossos anúncios.',
               mais='Política de cookies', ess='Essenciais (sempre ativos)', est='Estatística (Google Analytics)', mkt='Marketing (Google Ads e Meta)',
               ac='Aceitar', rec='Recusar', per='Personalizar'),
    'pt': dict(txt='Usamos cookies essenciais para o site funcionar. Com a sua autorização, usamos também cookies de estatística, para melhorar o site, e de marketing, para medir os nossos anúncios.',
               mais='Política de cookies', ess='Essenciais (sempre ativos)', est='Estatística (Google Analytics)', mkt='Marketing (Google Ads e Meta)',
               ac='Aceitar', rec='Recusar', per='Personalizar'),
    'en': dict(txt='We use essential cookies to make the site work. With your permission, we also use analytics cookies to improve the site and marketing cookies to measure our ads.',
               mais='Cookie policy', ess='Essential (always on)', est='Analytics (Google Analytics)', mkt='Marketing (Google Ads and Meta)',
               ac='Accept', rec='Decline', per='Customize'),
}
EMPRESA = {
    "@type": "ProfessionalService", "@id": f"{DOM}/#empresa", "name": "Meta Designer", "url": f"{DOM}/",
    "logo": f"{DOM}/assets/logo.svg", "image": f"{DOM}/assets/br/og-br.jpg",
    "telephone": "+55 21 96628-9500", "taxID": "38.284.190/0001-99",
    "address": {"@type": "PostalAddress", "addressLocality": "Rio de Janeiro", "addressRegion": "RJ", "addressCountry": "BR"},
    "areaServed": [{"@type": "Country", "name": "Brasil"}, {"@type": "Country", "name": "Portugal"}, {"@type": "Place", "name": "Worldwide"}],
    "knowsAbout": ["Criação de sites", "Tráfego pago", "Google Ads", "Meta Ads", "Automação de atendimento no WhatsApp", "SEO", "GEO"],
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": "+55 21 96628-9500",
                     "url": "https://wa.me/5521966289500", "availableLanguage": ["pt-BR", "pt-PT", "en"]},
    "sameAs": ["https://www.instagram.com/metadesigner_1/", "https://www.behance.net/metadesigner1", "https://www.linkedin.com/company/metadesigner",
               "https://www.sortlist.com/agency/meta-designer", "https://clutch.co/profile/meta-designer",
               "https://www.solutudo.com.br/empresas/rj/rio-janeiro/criacao-de-sites/meta-designer-43972234",
               "https://maps.google.com/?cid=12508889502504519487"],
}


# nó "Service" de cada página de serviço, por versão (areaServed = país da versão)
AREA = {'br': {"@type": "Country", "name": "Brasil"}, 'pt': {"@type": "Country", "name": "Portugal"},
        'en': {"@type": "Place", "name": "Worldwide"}}
SERVICOS = {
    'sites': {'br': ("Criação de sites profissionais", "Criação de sites"),
              'pt': ("Criação de sites profissionais", "Criação de sites"),
              'en': ("Website design for small business", "Web design")},
    'trafego-pago': {'br': ("Gestão de tráfego pago (Google Ads e Meta Ads)", "Gestão de tráfego pago"),
                     'pt': ("Gestão de tráfego pago (Google Ads e Meta Ads)", "Gestão de tráfego pago"),
                     'en': ("Paid ads management (Google Ads and Meta Ads)", "Paid ads management")},
    'automacoes': {'br': ("Automação de atendimento no WhatsApp", "Automação de atendimento no WhatsApp"),
                   'pt': ("Automação de atendimento no WhatsApp", "Automação de atendimento no WhatsApp"),
                   'en': ("WhatsApp automation for business", "WhatsApp customer service automation")},
    'bater-a-meta': {'br': ("Plano Bater a Meta", "Marketing digital: site, tráfego pago e automação de atendimento"),
                     'pt': ("Plano Bater a Meta", "Marketing digital: site, tráfego pago e automação de atendimento"),
                     'en': ("Hit the Target Plan", "Digital marketing: website, paid ads and WhatsApp automation")},
}

# ligações do rodapé para as páginas de cidade e de setor do mesmo país (só as que existem em site/)
# ligações do rodapé para cidades/setores: retiradas a pedido do utilizador (04/12/2026)
LOCAIS = {'br': [], 'pt': [], 'en': []}


# endereços em inglês com palavras em inglês (melhor para o SEO internacional)
SLUG = {'en': {'sites': 'websites', 'trafego-pago': 'paid-ads', 'automacoes': 'automation', 'bater-a-meta': 'hit-the-target'}}


def cam(v, p):
    """Caminho público da página p na versão v, sem barra inicial (ex.: 'en/paid-ads'; o Brasil fica na raiz: '' e 'sites')."""
    p = SLUG.get(v, {}).get(p, p)
    if v == 'br':
        return p
    return v + (f"/{p}" if p else '')


def ficheiro(c):
    """Ficheiro em site/ que serve o caminho público c ('' = index.html)."""
    return os.path.join(SITE, (c or 'index') + '.html')


def url(v, p):
    return f"{DOM}/{cam(v, p)}"


def ler(c):
    with open(c, encoding='utf-8') as f:
        return f.read()


def gravar(c, s):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    with open(c, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def assets(s):
    return re.sub(r'(?:\.\./)+site/assets/', '/assets/', s)


def hash_versao(src):
    """Mesmo hash que copiar_estaticos() dá aos URLs de /a/<v>/ (usado também pela moldura das páginas antigas)."""
    h = hashlib.md5()
    for base, _, fs in os.walk(src):
        for f in sorted(fs):
            if f.endswith(('.css', '.js')) and not f.startswith('_'):
                h.update(assets(ler(os.path.join(base, f))).encode())
    return h.hexdigest()[:8]


def sincronizar_paginas():
    """paginas.css e paginas.js (moldura das páginas de cidade/setor/guias) vivem em agencia/; copia para as outras versões."""
    for v, c in VERSOES.items():
        if c['src'] == 'agencia':
            continue
        for f in ('paginas.css', 'paginas.js'):
            o, d = os.path.join(RAIZ, 'agencia', f), os.path.join(RAIZ, c['src'], f)
            if os.path.exists(o) and os.path.isdir(os.path.dirname(d)):
                shutil.copyfile(o, d)


def copiar_estaticos(v, src):
    """CSS e JS da versão em /a/<v>/; devolve um hash para versionar os URLs."""
    dst = os.path.join(SITE, 'a', v)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    h = hashlib.md5()
    for base, _, fs in os.walk(src):
        for f in sorted(fs):
            if not f.endswith(('.css', '.js')) or f.startswith('_'):
                continue
            rel = os.path.relpath(os.path.join(base, f), src)
            s = assets(ler(os.path.join(base, f)))
            h.update(s.encode())
            gravar(os.path.join(dst, rel), s)
    return h.hexdigest()[:8]


def reescrever_links(s, v, pag, ver):
    """Liga recursos e páginas aos endereços públicos."""
    dir_fonte = f"/{pag}/" if pag else '/'

    def troca(m):
        attr, q, val = m.group(1), m.group(2), m.group(3)
        if re.match(r'^(https?:|mailto:|tel:|#|data:|/|javascript:)', val):
            return m.group(0)
        alvo = urljoin('http://x' + dir_fonte, val)[len('http://x'):]
        caminho, _, frag = alvo.partition('#')
        frag = '#' + frag if frag else ''
        if caminho.endswith(('.css', '.js')):
            return f'{attr}={q}/a/{v}{caminho}?v={ver}{q}'
        p = caminho.strip('/').removesuffix('index.html').strip('/')
        if p in PAGINAS:
            return f'{attr}={q}/{cam(v, p)}{frag}{q}'
        return m.group(0)
    return re.sub(r'\b(href|src)=(["\'])([^"\']*)\2', troca, s)


def faq(s):
    itens = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', s, re.S)
    limpa = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()
    return [{"@type": "Question", "name": limpa(q), "acceptedAnswer": {"@type": "Answer", "text": limpa(a)}} for q, a in itens]


def cabeca(s, v, pag):
    c = VERSOES[v]
    titulo = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1).strip())
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    # tira o que a fonte trazia de pré-visualização
    s = re.sub(r'\s*<meta name="robots"[^>]*>', '', s)
    s = re.sub(r'\s*<link rel="alternate" hreflang[^>]*>', '', s)
    alt = ''.join(f'\n<link rel="alternate" hreflang="{VERSOES[x]["lang"]}" href="{url(x, pag)}">' for x in VERSOES)
    alt += f'\n<link rel="alternate" hreflang="x-default" href="{url("en", pag)}">'
    og_alt = ''.join(f'\n<meta property="og:locale:alternate" content="{VERSOES[x]["og"]}">' for x in VERSOES if x != v)
    e = lambda t: html.escape(t, quote=True)
    nomes = {'br': 'Início', 'pt': 'Início', 'en': 'Home'}
    trilho = [{"@type": "ListItem", "position": 1, "name": nomes[v], "item": url(v, '')}]
    if pag:
        trilho.append({"@type": "ListItem", "position": 2, "name": titulo.split('·')[0].split('|')[0].strip(), "item": url(v, pag)})
    grafo = [dict(EMPRESA),
             {"@type": "WebSite", "@id": f"{DOM}/#website", "url": DOM, "name": "Meta Designer", "inLanguage": ["pt-BR", "pt-PT", "en"],
              "publisher": {"@id": f"{DOM}/#empresa"}},
             {"@type": "WebPage", "@id": url(v, pag) + "#pagina", "url": url(v, pag), "name": titulo, "description": desc,
              "inLanguage": c['lang'], "isPartOf": {"@id": f"{DOM}/#website"}, "about": {"@id": f"{DOM}/#empresa"}, "dateModified": HOJE},
             {"@type": "BreadcrumbList", "itemListElement": trilho}]
    if pag in SERVICOS:
        nome, tipo = SERVICOS[pag][v]
        grafo.append({"@type": "Service", "@id": url(v, pag) + "#servico", "name": nome, "serviceType": tipo,
                      "description": desc, "provider": {"@id": f"{DOM}/#empresa"}, "areaServed": AREA[v],
                      "url": url(v, pag), "mainEntityOfPage": {"@id": url(v, pag) + "#pagina"}})
    perguntas = faq(s)
    if perguntas:
        grafo.append({"@type": "FAQPage", "@id": url(v, pag) + "#faq", "mainEntity": perguntas})
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)
    novo = f'''<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url(v, pag)}">{alt}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Meta Designer">
<meta property="og:url" content="{url(v, pag)}">
<meta property="og:locale" content="{c['og']}">{og_alt}
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{DOM}/assets/br/og-br.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(titulo)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{DOM}/assets/br/og-br.jpg">
<script type="application/ld+json">{ld}</script>
'''
    # imagem principal (fetchpriority="high") pré-carregada logo no <head>: ajuda o LCP
    m = re.search(r'<img[^>]*fetchpriority="high"[^>]*>', s)
    if m:
        src = re.search(r'src="([^"]+)"', m.group(0)).group(1)
        ss = re.search(r'srcset="([^"]+)"', m.group(0)); sz = re.search(r'sizes="([^"]+)"', m.group(0))
        novo = (f'<link rel="preload" as="image" href="{src}"' + (f' imagesrcset="{ss.group(1)}"' if ss else '')
                + (f' imagesizes="{sz.group(1)}"' if sz else '') + ' fetchpriority="high">' + NL) + novo
    s = s.replace('</head>', novo + '</head>', 1)
    s = re.sub(r'<html lang="[^"]*"', f'<html lang="{c["lang"]}" data-pais="{c["pais"]}"', s, 1)
    return s


def seletor(s, v, pag):
    c = VERSOES[v]
    itens = ''.join(
        f'\n        <li><a href="/{cam(x, pag)}" hreflang="{VERSOES[x]["lang"]}" lang="{VERSOES[x]["lang"]}" data-idioma="{x}"'
        + (' aria-current="true"' if x == v else '') + f'><b>{VERSOES[x]["rot"]}</b> {VERSOES[x]["nome"]}</a></li>' for x in VERSOES)
    s = re.sub(r'<ul class="idioma-lista" id="lista-idiomas">.*?</ul>', f'<ul class="idioma-lista" id="lista-idiomas">{itens}\n      </ul>', s, 1, re.S)
    s = re.sub(r'(<button class="idioma-btn"[^>]*>.*?<span>)[^<]*(</span>)', lambda m: m.group(1) + c['rot'] + m.group(2), s, 1, re.S)
    s = re.sub(r'(<button class="idioma-btn"[^>]*aria-label=")[^"]*"', lambda m: m.group(1) + f'{c["rot"]} · {c["nome"]}"', s, 1)
    s = re.sub(r'\s*<!-- versão em inglês[^>]*-->', '', s)
    return s


def rodape(s, v):
    pri, ter, tp, tt = LEGAL[v]
    locais = ''
    for rot, lista in LOCAIS[v]:
        ls = [f'<a href="/{l}">{n}</a>' for l, n in lista if os.path.exists(ficheiro(l))]
        if ls:
            locais += f'  <p class="rodape-legal">{rot}: ' + ' · '.join(ls) + '</p>\n  '
    return re.sub(r'(<footer class="rodape">.*?)(</footer>)',
                  lambda m: m.group(1) + locais + f'  <p class="rodape-legal"><a href="{pri}">{tp}</a> · <a href="{ter}">{tt}</a></p>\n  ' + m.group(2), s, 1, re.S)


def fim(s, v):
    k = COOKIES[v]
    pri = LEGAL[v][0]
    bloco = f'''
<div class="cookies" role="dialog" aria-live="polite" aria-label="Cookies" hidden>
  <p>{k['txt']} <a href="{pri}#cookies">{k['mais']}</a></p>
  <div class="cookies-opcoes" hidden>
    <label class="opcao"><input type="checkbox" checked disabled> {k['ess']}</label>
    <label class="opcao"><input type="checkbox" name="estatistica"> {k['est']}</label>
    <label class="opcao"><input type="checkbox" name="marketing"> {k['mkt']}</label>
  </div>
  <div class="cookies-botoes">
    <button type="button" data-cookies="aceitar">{k['ac']}</button>
    <button type="button" data-cookies="rejeitar">{k['rec']}</button>
    <button type="button" data-cookies="personalizar">{k['per']}</button>
  </div>
</div>
<script>(function(){{var b=document.currentScript.previousElementSibling;try{{if(localStorage.getItem("md-cookies"))return}}catch(e){{}}setTimeout(function(){{b.hidden=false}},1500)}})();
(function(){{var h=document.documentElement,f=function(){{h.classList.add("ativo")}};if(matchMedia("(min-width:981px)").matches)return f();["pointerdown","touchstart","scroll","keydown","wheel"].forEach(function(e){{addEventListener(e,f,{{once:true,passive:true}})}});setTimeout(f,15000)}})();
document.addEventListener("click",function(e){{var a=e.target.closest("[data-idioma]");if(a)document.cookie="md_lang="+a.dataset.idioma+";path=/;max-age=31536000;samesite=lax"}});</script>
<script src="/config.js?v=20261117f" defer></script>
<script src="/assets/br/medicao.js?v=20261204" defer></script>
'''
    return s.replace('</body>', bloco + '</body>', 1)


CSS_EXTRA = '''
/* publicação: aviso de cookies e rodapé legal */
.cookies{position:fixed;left:max(16px,env(safe-area-inset-left));bottom:max(16px,env(safe-area-inset-bottom));z-index:90;max-width:420px;padding:20px;border-radius:20px;background:rgba(21,21,23,.97);border:1px solid rgba(255,255,255,.12);box-shadow:0 20px 50px rgba(0,0,0,.6);font-size:14px;color:rgba(255,255,255,.72);line-height:1.5}
.cookies[hidden],.cookies-opcoes[hidden]{display:none}
.cookies a{color:#7db8ff;text-decoration:underline}
.cookies-opcoes{display:flex;flex-direction:column;gap:8px;margin-top:12px;color:#fff}
.cookies-botoes{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.cookies-botoes button{padding:9px 16px;border-radius:99px;font:600 13px/1 inherit;border:1px solid rgba(255,255,255,.14);background:#1d1f25;color:#fff;cursor:pointer}
.cookies-botoes button:first-child{background:#0D62FF;border-color:#0D62FF}
@media (max-width:980px){.cookies{bottom:calc(96px + env(safe-area-inset-bottom));right:16px;max-width:none}}
.rodape-legal a{color:inherit;text-decoration:underline;text-underline-offset:3px}
@media (max-width:980px){.abertura{display:none}}
@media (max-width:980px){html:not(.ativo) *,html:not(.ativo) *::before,html:not(.ativo) *::after{animation-play-state:paused!important}}
.pf-n b{color:#0a52d6}
'''


def main():
    sincronizar_paginas()
    publicadas = []
    for v, c in VERSOES.items():
        src = os.path.join(RAIZ, c['src'])
        if not os.path.isdir(src):
            print('  falta', src, '- versão', v, 'ignorada')
            continue
        ver = copiar_estaticos(v, src)
        with open(os.path.join(SITE, 'a', v, 'estilo.css'), 'a', encoding='utf-8') as f:
            f.write(CSS_EXTRA)
        for pag in PAGINAS:
            s = ler(os.path.join(src, pag, 'index.html'))
            s = assets(s)
            s = reescrever_links(s, v, pag, ver)
            s = cabeca(s, v, pag)
            s = seletor(s, v, pag)
            s = rodape(s, v)
            s = fim(s, v)
            destino = ficheiro(cam(v, pag))
            gravar(destino, s)
            publicadas.append((v, pag))
            print('  ok', url(v, pag))
    return publicadas


# Páginas de cidade, setor e guias (geradas por gerar_paginas.py e gerar_paginas_br.py no mesmo visual)
ANTIGAS = {
    'pt': ['pt/criacao-de-sites-lisboa', 'pt/criacao-de-sites-porto', 'pt/criacao-de-sites-braga', 'pt/criacao-de-sites-coimbra',
           'pt/criacao-de-sites-algarve', 'pt/criacao-de-sites-madeira', 'pt/sites-para-clinicas-dentarias', 'pt/sites-para-clinicas',
           'pt/sites-para-advogados', 'pt/sites-para-imobiliarias', 'pt/sites-para-restaurantes', 'pt/sites-para-alojamento-local',
           'pt/quanto-custa-um-site', 'pt/aparecer-no-chatgpt'],
    'br': ['criacao-de-sites-rio-de-janeiro', 'criacao-de-sites-sao-paulo', 'criacao-de-sites-belo-horizonte',
           'criacao-de-sites-barra-da-tijuca', 'criacao-de-sites-niteroi', 'sites-para-dentistas',
           'sites-para-advogados', 'sites-para-clinicas-de-estetica', 'criacao-de-sites-curitiba',
           'criacao-de-sites-porto-alegre', 'gestao-de-trafego-pago-rio-de-janeiro', 'automacao-whatsapp-para-clinicas'],
}
LEGAIS = [('privacidade', 'pt/privacidade', 'en/privacy'), ('termos', 'pt/termos', 'en/terms')]


NL = chr(10)


def sitemap():
    linhas = []
    def item(loc, pri, alts=None, freq='monthly'):
        x = f'  <url><loc>{DOM}/{loc}</loc><lastmod>{HOJE}</lastmod><changefreq>{freq}</changefreq><priority>{pri}</priority>'
        for lang, l in (alts or []):
            x += NL + f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{DOM}/{l}"/>'
        linhas.append(x + '</url>')
    for pag in PAGINAS:
        alts = [(VERSOES[v]['lang'], cam(v, pag)) for v in VERSOES]
        alts.append(('x-default', cam('en', pag)))
        for v in VERSOES:
            item(cam(v, pag), '1.0' if not pag and v == 'br' else '0.9' if v == 'br' else '0.8', alts)
    for v, lista in ANTIGAS.items():
        for l in lista:
            if os.path.exists(ficheiro(l)):
                item(l, '0.7' if v == 'br' else '0.6')
    for trio in LEGAIS:
        alts = list(zip(['pt-BR', 'pt-PT', 'en'], trio))
        for l in trio:
            if os.path.exists(ficheiro(l)):
                item(l, '0.3', [a for a in alts if os.path.exists(ficheiro(a[1]))], 'yearly')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>' + NL + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + NL + NL.join(linhas) + NL + '</urlset>' + NL)
    gravar(os.path.join(SITE, 'sitemap.xml'), xml)
    print('  sitemap:', len(linhas), 'endereços')


def antigas():
    """Páginas de cidade, setor, guias, legais e 404 na moldura nova (Brasil na raiz, Portugal em /pt/)."""
    import gerar_paginas, gerar_paginas_br
    gerar_paginas.main()
    gerar_paginas_br.main()
    import moldura
    moldura.legais_en()


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
    antigas()
    sitemap()
