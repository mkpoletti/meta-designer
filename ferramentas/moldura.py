# -*- coding: utf-8 -*-
"""Moldura do site novo (topo, menu, rodapé, cookies e medição) para as páginas de cidade, setor, guias e legais.

Os geradores gerar_paginas.py (Portugal) e gerar_paginas_br.py (Brasil) fazem o conteúdo; aqui ele é posto dentro
do mesmo topo e rodapé da página inicial da versão (agencia/ ou agencia-pt/), com o CSS de /a/<v>/paginas.css e só
dois scripts pequenos (menu do celular e paginas.js), sem GSAP, para o PageSpeed ficar em 100.

Endereços: Brasil na raiz (/criacao-de-sites-rio-de-janeiro), Portugal em /pt/... (ver realinhar()).
"""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publicar_agencia as pub  # noqa: E402

DOM = pub.DOM
PT_PAGINAS = ['criacao-de-sites-lisboa', 'criacao-de-sites-porto', 'criacao-de-sites-braga', 'criacao-de-sites-coimbra',
              'criacao-de-sites-algarve', 'criacao-de-sites-madeira', 'sites-para-clinicas-dentarias', 'sites-para-clinicas',
              'sites-para-advogados', 'sites-para-imobiliarias', 'sites-para-restaurantes', 'sites-para-alojamento-local',
              'quanto-custa-um-site', 'aparecer-no-chatgpt', 'privacidade', 'termos']
# âncoras da página inicial antiga -> secções da página inicial nova
ANCORAS = {'portfolio': 'projetos', 'metodo': 'sistema', 'designer': 'projetos', 'duvidas': 'duvidas', 'contacto': 'duvidas'}


def versao(lang):
    return 'pt' if lang == 'pt-PT' else 'br'


def caminho(c, v):
    """Caminho antigo do gerador -> caminho público novo."""
    c = c or '/'
    if v == 'br':
        if c == '/br' or c.startswith('/br#'):
            return '/' + c[3:]
        if c.startswith('/br/'):
            return c[3:]
        return c
    base, _, frag = c.partition('#')
    frag = ('#' + ANCORAS.get(frag, frag)) if frag else ''
    if base in ('', '/'):
        return '/pt' + frag
    if base.strip('/') in PT_PAGINAS:
        return '/pt/' + base.strip('/') + frag
    return c


def realinhar(s, v):
    """Corrige ligações internas e URLs absolutos do conteúdo gerado para os endereços novos."""
    def href(m):
        val = m.group(2)
        novo = caminho(val, v)
        if v == 'br' and '#' in novo:
            b, _, f = novo.partition('#')
            novo = b + '#' + ANCORAS.get(f, f)
        return f'{m.group(1)}"{novo}"'
    s = re.sub(r'(href=)"(/[^"]*)"', href, s)

    def absoluto(m):
        resto = m.group(1)
        if resto.startswith('/#'):          # ids de entidades (#website, #empresa…)
            return DOM + resto.replace('#organizacao', '#empresa')
        if resto.startswith('/br#'):
            return DOM + '/#' + resto[4:].replace('organizacao', 'empresa')
        novo = caminho(resto, v)
        return DOM + (novo if novo != '/' or v == 'br' else '/pt')
    s = re.sub(r'https://metadesigner\.site(/[A-Za-z0-9#/_\-]*)', absoluto, s)
    s = s.replace(f'"{DOM}"', f'"{DOM}/"')
    return s


def _fonte(v):
    return pub.ler(os.path.join(pub.RAIZ, pub.VERSOES[v]['src'], 'index.html'))


def envolver(v, titulo, descricao, robots, url_pag, ld, conteudo, abertura, ver, alternativos=''):
    """Página completa: cabeça + topo da home da versão + abertura escura + corpo claro + chamada + rodapé."""
    src = _fonte(v)
    cab = src[:src.index('</head>')]
    cab = re.sub(r'<title>.*?</title>', f'<title>{html.escape(titulo)}</title>', cab, 1, re.S)
    cab = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(descricao, quote=True)}">', cab, 1)
    cab = re.sub(r'\s*<meta name="robots"[^>]*>', '', cab)
    cab = re.sub(r'\s*<link rel="alternate" hreflang[^>]*>', '', cab)
    # fontes do título e do texto pré-carregadas: chegam antes de pintar e o texto não salta (CLS 0)
    cab = cab.replace('<link rel="stylesheet"', '<link rel="preload" href="../site/assets/fontes/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet"', 1)
    cab += '<link rel="stylesheet" href="paginas.css">\n'
    e = lambda t: html.escape(t, quote=True)
    og = pub.VERSOES[v]['og']
    cab += f'''<meta name="robots" content="{robots}">
<link rel="canonical" href="{url_pag}">
<link rel="alternate" hreflang="{pub.VERSOES[v]['lang']}" href="{url_pag}">{alternativos}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Meta Designer">
<meta property="og:url" content="{url_pag}">
<meta property="og:locale" content="{og}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:image" content="{DOM}/assets/br/og-br.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
</head>
'''
    corpo = src[src.index('</head>') + len('</head>'):]
    i_topo, f_topo = corpo.index('<header class="topo">'), corpo.index('</header>') + len('</header>')
    inicio = corpo[:i_topo]
    inicio = re.sub(r'<div class="abertura".*?</div>\s*', '', inicio, 1, re.S)
    topo = corpo[i_topo:f_topo]
    topo = topo.replace('class="topo-logo" href="#"', 'class="topo-logo" href="./"')
    topo = re.sub(r'href="#(\w[\w-]*)"', r'href="./#\1"', topo)
    final = re.search(r'<section class="final".*?</section>', corpo, re.S).group(0)
    rodape = re.search(r'<footer class="rodape">.*?</footer>', corpo, re.S).group(0)
    zap = re.search(r'<a class="zap".*?</a>', corpo, re.S).group(0)
    final = final.replace(' data-split', '')
    if conteudo.get('chamada'):
        final = conteudo['chamada']
    s = (cab + '<body class="pg-pagina">\n' + inicio + topo + '\n\n' + abertura + '\n<main id="conteudo" class="corpo pg">\n'
         + conteudo['corpo'] + '\n' + final + '\n' + rodape + '\n</main>\n\n' + zap + '\n\n'
         + '<script src="menu-mobile.js"></script>\n<script src="paginas.js"></script>\n</body>\n</html>\n')
    s = pub.assets(s)
    s = pub.reescrever_links(s, v, '', ver)
    s = re.sub(r'<html lang="[^"]*"', f'<html lang="{pub.VERSOES[v]["lang"]}" data-pais="{pub.VERSOES[v]["pais"]}"', s, 1)
    s = pub.seletor(s, v, '')
    s = pub.rodape(s, v)
    s = pub.fim(s, v)
    s = re.sub(r'<script src="([^"]+)"(?![^>]*\bdefer)>', r'<script src="\1" defer>', s)
    return s


def chamada_final(titulo, texto, botoes, nota=''):
    """Chamada final azul (mesma secção .final do site) com o texto da página."""
    nota = f'<p class="nota">{nota}</p>' if nota else ''
    return f'''<section class="final chamada">
    <svg class="final-simbolo" aria-hidden="true"><use href="#simbolo"/></svg>
    <h2 class="h-final">{titulo}</h2>
    <p>{texto}</p>
    <div class="botoes">{botoes}</div>{nota}
  </section>'''


LEGAIS_TRIO = {'privacidade': ('/privacidade', '/pt/privacidade', '/en/privacy'), 'termos': ('/termos', '/pt/termos', '/en/terms')}


def alternativos_legais(chave):
    br, pt, en = LEGAIS_TRIO[chave]
    return (f'\n<link rel="alternate" hreflang="pt-BR" href="{DOM}{br}">\n<link rel="alternate" hreflang="pt-PT" href="{DOM}{pt}">'
            f'\n<link rel="alternate" hreflang="en" href="{DOM}{en}">\n<link rel="alternate" hreflang="x-default" href="{DOM}{en}">')


def legais_en():
    """en/privacy e en/terms (texto em ferramentas/legal_en/) na moldura da versão inglesa."""
    v = 'en'
    ver = pub.hash_versao(os.path.join(pub.RAIZ, pub.VERSOES[v]['src']))
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'legal_en')
    for nome, chave in (('privacy', 'privacidade'), ('terms', 'termos')):
        s = pub.ler(os.path.join(pasta, nome + '.html'))
        meta = dict(re.findall(r'<!-- (\w+): (.*?) -->', s))
        corpo = re.sub(r'<!-- \w+: .*? -->\n', '', s)
        url = f'{DOM}/en/{nome}'
        abertura = (f'<section class="pg-abertura pg-curta"><nav class="migalhas" aria-label="Breadcrumb"><ol><li><a href="/en">Home</a></li>'
                    f'<li aria-current="page">{meta["h1"]}</li></ol></nav><h1>{meta["h1"]}</h1></section>')
        conteudo = {'corpo': f'<section class="bloco"><div class="cartao legal">{corpo}</div></section>'}
        alt = alternativos_legais(chave).replace(f'\n<link rel="alternate" hreflang="en" href="{url}">', '')
        h = envolver(v, html.unescape(meta['titulo']), html.unescape(meta['descricao']), 'index, follow', url, meta['ld'], conteudo, abertura, ver, alt)
        pub.gravar(os.path.join(pub.SITE, 'en', nome + '.html'), h)
        print('ok en/' + nome)
