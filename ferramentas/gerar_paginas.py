# Meta Designer · gera as páginas de SEO (serviços por setor, cidades e guias)
# Uso (na pasta site/):  python -I ferramentas/gerar_paginas.py
# Depois: rever, atualizar sitemap.xml (é feito aqui) e publicar com git push.
import html, os, re
import json
from datetime import date
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
DOMINIO = "https://metadesigner.site"
HOJE = date.today().isoformat()
WHATS = "https://wa.me/5521966289500?text=" + "Ol%C3%A1!%20Quero%20saber%20mais%20sobre%20um%20site%20para%20o%20meu%20neg%C3%B3cio."

SVG_WHATS = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.6a10.6 10.6 0 0 1-5.4-1.5l-.4-.2-3.9 1 1-3.8-.2-.4A10.6 10.6 0 1 1 16 26.6zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4 14.6 14.6 0 0 0 5.6 5c2.1.9 2.9 1 4 .8a3.4 3.4 0 0 0 2.2-1.6 2.8 2.8 0 0 0 .2-1.6c-.1-.1-.3-.2-.6-.4z"/></svg>'

# Projetos reais do portfólio (os "conceito" vão sempre identificados)
PROJ = {
    "dentix": ("Dentix", "Implantologia", "dentix"),
    "oralplus": ("OralPlus", "Medicina dentária", "oralplus"),
    "bica": ("Dr. António Bica", "Reabilitação oral", "antonio-bica"),
    "nacar": ("Nácar", "Projeto conceito · Medicina dentária · Lisboa", "nacar"),
    "legatus": ("Legatus", "Advocacia", "legatus"),
    "terraco": ("Terraço Nobre", "Imobiliário", "terraco-nobre"),
    "nevogilde": ("Residência Nevogilde", "Projeto conceito · Imobiliário · Porto", "nevogilde"),
    "serena": ("Serena", "Projeto conceito · Bem-estar e nutrição", "serena"),
    "gaspar": ("António Gaspar", "Fisioterapia e exercício", "antonio-gaspar"),
    "funchal": ("Clínica em Casa", "Saúde ao domicílio · Funchal", "clinica-domicilio-funchal"),
    "cdt": ("CDT", "Logística · Portugal", "cdt-logistica"),
    "amplify": ("Amplify", "Audiovisual", "amplify"),
    "seo": ("Agência de SEO", "Marketing digital · Lisboa", "agencia-seo"),
    "conecta": ("Conecta Viagens", "Viagens", "conecta-viagens"),
}

PAGINAS_MENU = [
    ("/criacao-de-sites-lisboa", "Criação de sites em Lisboa"),
    ("/criacao-de-sites-porto", "Criação de sites no Porto"),
    ("/sites-para-clinicas-dentarias", "Sites para clínicas dentárias"),
    ("/sites-para-advogados", "Sites para advogados"),
    ("/sites-para-imobiliarias", "Sites para imobiliárias"),
    ("/quanto-custa-um-site", "Quanto custa um site"),
    ("/aparecer-no-chatgpt", "Como aparecer no ChatGPT"),
    ("/criacao-de-sites-braga", "Criação de sites em Braga"),
    ("/criacao-de-sites-coimbra", "Criação de sites em Coimbra"),
    ("/criacao-de-sites-algarve", "Criação de sites no Algarve"),
    ("/criacao-de-sites-madeira", "Criação de sites na Madeira"),
    ("/sites-para-clinicas", "Sites para clínicas e saúde"),
    ("/sites-para-restaurantes", "Sites para restaurantes"),
    ("/sites-para-alojamento-local", "Sites para alojamento local"),
]

PROCESSO = """
<div class="passos">
  <div class="passo"><b>01</b><h3>Desenhar</h3><p>Design exclusivo com as cores, a tipografia e as animações da tua marca. Aprovas o desenho antes de avançarmos.</p></div>
  <div class="passo"><b>02</b><h3>Construir</h3><p>Site rápido, seguro (SSL) e perfeito no telemóvel. Um site de uma página fica online em 2 a 5 dias úteis depois de recebermos os conteúdos.</p></div>
  <div class="passo"><b>03</b><h3>Ser encontrado</h3><p>Estrutura, textos e dados estruturados para o Google e para os buscadores de IA (ChatGPT, Gemini e Perplexity), com ligação ao Google Maps.</p></div>
</div>"""

INCLUIDO = """
<ul class="lista-check">
  <li><strong>Design exclusivo com animações</strong>, sem modelos prontos.</li>
  <li><strong>Perfeito no telemóvel</strong>, onde está a maioria das visitas.</li>
  <li><strong>SEO e GEO incluídos</strong>: títulos, descrições, dados estruturados, velocidade e textos pensados para o Google e para a IA.</li>
  <li><strong>WhatsApp e formulário</strong> visíveis em todas as secções.</li>
  <li><strong>RGPD</strong>: política de privacidade e gestão de cookies.</li>
  <li><strong>Google Analytics</strong> e ligação ao Google Maps.</li>
  <li><strong>Suporte em português</strong> e formação de 15 minutos para editares o site.</li>
</ul>"""


def esc(t):
    return html.escape(t, quote=True)


# Mockups do portfólio no visual novo (assets/br/proj-<id>.webp e -640.webp). Quem não tem mockup usa o print antigo.
MOCKUPS = {"dentix", "oralplus", "antonio-bica", "nacar", "legatus", "terraco-nobre", "nevogilde", "serena",
           "clinica-domicilio-funchal", "cdt-logistica", "amplify", "agencia-seo", "conecta-viagens"}


def projetos(chaves):
    out = []
    for k in chaves:
        nome, setor, img = PROJ[k]
        alt = f"Site {esc(nome)}: {esc(setor)}"
        if img in MOCKUPS:
            tag = (f'<img src="/assets/br/proj-{img}-640.webp" srcset="/assets/br/proj-{img}-640.webp 640w, /assets/br/proj-{img}.webp 1240w" '
                   f'sizes="(max-width:860px) 92vw, 480px" alt="{alt}" width="1240" height="698" loading="lazy">')
        else:
            tag = f'<img class="tela" src="/assets/projetos/{img}.webp" alt="{alt}" width="700" height="522" loading="lazy">'
        out.append(f'<figure>{tag}<figcaption><strong>{esc(nome)}</strong>{esc(setor)}</figcaption></figure>')
    return '<div class="projetos">' + "".join(out) + "</div>"


def faq_html(faqs):
    return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faqs) + "</div>"


# ─────────────── moldura do visual novo (topo, rodapé, botão flutuante), partilhada com o gerador do Brasil ───────────────
SVG_WA = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/>'
          '<path class="cheio" d="M9 8.5c.3 2.6 2.4 5 5.2 5.9l1-1.2-1.6-.9-.7.6c-1-.4-1.8-1.3-2.2-2.3l.6-.7-.8-1.6z"/></svg>')

PT = dict(
    lang="pt-PT", locale="pt_PT", inicio="/", whats=WHATS, cta="Falar no WhatsApp", pular="Saltar para o conteúdo",
    menu=[("/#portfolio", "Projetos"), ("/#metodo", "Como trabalhamos"), ("/quanto-custa-um-site", "Preços"), ("/#contacto", "Contacto")],
    paginas=PAGINAS_MENU, paginas_titulo="Sites por cidade, setor e guias:",
    navegacao=[("/", "Início"), ("/#portfolio", "Portfólio"), ("/#metodo", "Como trabalhamos"), ("/#designer", "Designer"), ("/#contacto", "Contacto")],
    contacto=["Atendimento em todo Portugal", "Online, por vídeo e WhatsApp"],
    legais=[("/privacidade", "Privacidade"), ("/termos", "Termos")], outro=("/br", "pt-BR", "Brasil"),
    copy="© 2026 Meta Designer · Estúdio brasileiro de web design para negócios em Portugal",
    flutuante=("Atendimento personalizado", "Fala com o Mike"), whats_label="Falar com o Mike no WhatsApp",
    slogan="Sites que impressionam.<br>E que trazem clientes.", agenda="Agenda aberta para novos projetos",
    ver_projetos="Ver projetos", inicio_nome="Início",
)


def topo(c):
    menu = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in c["menu"])
    return f'''<a class="pular" href="#conteudo">{c["pular"]}</a>
<header class="topo">
  <a class="marca" href="{c["inicio"]}" aria-label="Meta Designer, início"><img src="/assets/logo-claro.svg" alt="Meta Designer" width="150" height="40"></a>
  <nav class="menu" aria-label="Principal">{menu}</nav>
  <a class="btn-azul" href="{c["whats"]}" target="_blank" rel="noopener">{c["cta"]}</a>
</header>'''


def rodape(c, atual=""):
    nav = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in c["navegacao"])
    atual_attr = ' aria-current="page"'
    pags = "".join(f'<a href="{u}"{atual_attr if u == atual else ""}>{esc(n)}</a>' for u, n in c["paginas"])
    cont = "".join(f"<span>{esc(t)}</span>" for t in c["contacto"])
    leg = " · ".join(f'<a href="{u}">{esc(n)}</a>' for u, n in c["legais"])
    ou, ol, on = c["outro"]
    return f'''<footer class="rodape">
  <div class="colunas">
    <div><img src="/assets/logo-claro.svg" alt="Meta Designer" width="150" height="40" loading="lazy"><p>{c["slogan"]}</p><p class="status">{c["agenda"]}</p><a class="btn-azul" href="{c["whats"]}" target="_blank" rel="noopener">{c["cta"]}</a></div>
    <div><h3>Navegação</h3>{nav}</div>
    <div><h3>{"Contacto" if c["lang"] == "pt-PT" else "Contato"}</h3><a href="{c["whats"]}" target="_blank" rel="noopener">WhatsApp +55 21 96628-9500</a>{cont}</div>
    <div><h3>Redes</h3><a href="https://www.instagram.com/metadesigner_1/" target="_blank" rel="noopener">Instagram @metadesigner_1</a><a href="https://www.behance.net/metadesigner1" target="_blank" rel="noopener">Behance</a><span>CNPJ 38.284.190/0001-99</span></div>
  </div>
  <nav class="paginas" aria-label="Páginas"><b>{c["paginas_titulo"]}</b>{pags}</nav>
  <p class="marca-gigante" aria-hidden="true"><span>Meta Designer</span><i></i></p>
  <div class="base"><span>{c["copy"]}</span><span>{leg} · <a href="{ou}" hreflang="{ol}" lang="{ol}">{on}</a></span></div>
</footer>
<a class="flutuante" href="{c["whats"]}" target="_blank" rel="noopener" aria-label="{c["whats_label"]}">
  <img src="/assets/br/mike-poletti-v2-420.webp" alt="" width="42" height="42">
  <span><small>{c["flutuante"][0]}</small><b>{c["flutuante"][1]}</b></span>
  <i class="wa-ico"></i>
</a>'''


def cabeca(c, p, url, ld, alternativos=""):
    robots = p.get("robots", "index, follow, max-image-preview:large")
    return f'''<!doctype html>
<html lang="{c["lang"]}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["titulo"])}</title>
<meta name="description" content="{esc(p["descricao"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{c["lang"]}" href="{url}">{alternativos}
<meta property="og:type" content="{"article" if p["tipo"] == "guia" else "website"}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{c["locale"]}">
<meta property="og:site_name" content="Meta Designer">
<meta property="og:title" content="{esc(p["titulo"])}">
<meta property="og:description" content="{esc(p["descricao"])}">
<meta property="og:image" content="{DOMINIO}/assets/br/og-br.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B0B0C">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fontes/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/paginas.css?v={HOJE.replace("-", "")}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
'''


def migalhas(c, p):
    return f'<nav class="migalhas" aria-label="Caminho"><ol><li><a href="{c["inicio"]}">{c["inicio_nome"]}</a></li><li aria-current="page">{esc(p["migalha"])}</li></ol></nav>'


def montar(c, p, url, ld, chamada_html, relacionados_html, alternativos=""):
    """Página completa na moldura do site novo (ver moldura.py). p["tipo"]: servico | guia | legal | 404."""
    import moldura
    v = moldura.versao(c["lang"])
    r = lambda t: moldura.realinhar(t, v)
    url_novo = DOMINIO + moldura.caminho(url[len(DOMINIO):] or "/", v)
    if p["tipo"] == "legal":
        chave = "privacidade" if "privacidade" in url else "termos"
        alternativos = moldura.alternativos_legais(chave).replace(f'\n<link rel="alternate" hreflang="{c["lang"]}" href="{url_novo}">', "")
    if p["tipo"] in ("legal", "404"):
        abertura = f'''<section class="pg-abertura pg-curta">
  {migalhas(c, p) if p["tipo"] == "legal" else ""}
  {"<h1>" + p["migalha"] + "</h1>" if p["tipo"] == "legal" else ""}
</section>'''
        corpo = f'<section class="bloco"><div class="cartao legal">{p["corpo"]}</div></section>'
        if p["tipo"] == "404":
            abertura = f'<section class="pg-abertura pg-curta">{p["corpo"]}</section>'
            corpo = ""
        conteudo = {"corpo": r(corpo)}
    else:
        abertura = f'''<section class="pg-abertura">
  {migalhas(c, p)}
  <p class="etiqueta">{p["etiqueta"]}</p>
  <h1>{p["h1"]}</h1>
  <p class="resumo">{p["resumo"]}</p>
  <div class="botoes"><a class="btn-wa" href="{c["whats"]}" target="_blank" rel="noopener">{SVG_WA}{p.get("cta", c["cta"])}</a><a class="btn-borda" href="{c["inicio"]}#portfolio">{c["ver_projetos"]}</a></div>
</section>'''
        corpo = (p["corpo"] + f'\n<section class="bloco" id="perguntas"><div class="cartao"><h2>{p.get("faq_titulo", "Perguntas <em>frequentes</em>")}</h2>{faq_html(p["faq"])}</div></section>'
                 + "\n" + relacionados_html)
        conteudo = {"corpo": r(corpo), "chamada": r(chamada_html)}
    robots = p.get("robots", "index, follow, max-image-preview:large")
    ver = moldura.pub.hash_versao(os.path.join(moldura.pub.RAIZ, moldura.pub.VERSOES[v]["src"]))
    h = moldura.envolver(v, p["titulo"], p["descricao"], robots, url_novo, r(ld), conteudo, r(abertura), ver, alternativos)
    if p["tipo"] == "404":
        h = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n?', "", h)
    return h


def chamada(titulo, texto):
    import moldura
    return moldura.chamada_final(titulo, texto, f'<a class="btn-wa" href="{WHATS}" target="_blank" rel="noopener">{SVG_WA}Falar no WhatsApp</a>',
                                 "Diagnóstico grátis de 15 minutos. Pagas 20% para começar e 80% só depois de aprovares o site.")


def relacionados(atual):
    links = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in PAGINAS_MENU if u != atual)
    return f'<section class="bloco"><div class="cartao"><h2>Também te pode <em>interessar</em></h2><div class="relacionados">{links}<a href="/#portfolio">Ver todos os projetos</a></div></div></section>'


def pagina(p):
    url = DOMINIO + p["caminho"]
    texto_faq = [(q, html.unescape(__import__("re").sub("<[^>]+>", "", a))) for q, a in p["faq"]]
    grafo = [
        {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": p["titulo"], "description": p["descricao"],
         "inLanguage": "pt-PT", "isPartOf": {"@id": DOMINIO + "/#website"}, "about": {"@id": DOMINIO + "/#organizacao"},
         "dateModified": HOJE, "breadcrumb": {"@id": url + "#migalhas"}},
        {"@type": "BreadcrumbList", "@id": url + "#migalhas", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMINIO + "/"},
            {"@type": "ListItem", "position": 2, "name": p["migalha"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in texto_faq]},
    ]
    if p["tipo"] == "servico":
        grafo.append({"@type": "Service", "@id": url + "#servico", "name": p["servico"], "serviceType": "Criação de sites",
                      "url": url, "provider": {"@id": DOMINIO + "/#organizacao"},
                      "areaServed": p.get("area", {"@type": "Country", "name": "Portugal"})})
    else:
        grafo.append({"@type": "Article", "@id": url + "#artigo", "headline": p["h1_texto"], "description": p["descricao"],
                      "inLanguage": "pt-PT", "datePublished": HOJE, "dateModified": HOJE,
                      "author": {"@id": DOMINIO + "/#organizacao"}, "publisher": {"@id": DOMINIO + "/#organizacao"},
                      "mainEntityOfPage": {"@id": url + "#pagina"}, "image": DOMINIO + "/assets/img/og.jpg"})
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)
    return montar(PT, p, url, ld, chamada(p["chamada_titulo"], p["chamada_texto"]), relacionados(p["caminho"]))


def pagina_simples(p):
    """Páginas legais e 404 de Portugal (conteúdo em ferramentas/legal_pt/ ou no próprio dicionário)."""
    url = DOMINIO + p["caminho"]
    grafo = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": p["titulo"], "description": p["descricao"],
              "inLanguage": "pt-PT", "isPartOf": {"@id": DOMINIO + "/#website"}, "publisher": {"@id": DOMINIO + "/#organizacao"}},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMINIO + "/"},
                 {"@type": "ListItem", "position": 2, "name": p["migalha"], "item": url}]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)
    return montar(PT, p, url, ld, "", "")


def sec(titulo, conteudo):
    return f'<section class="bloco"><div class="cartao"><h2>{titulo}</h2>{conteudo}</div></section>'


# ───────────────────────── conteúdo ─────────────────────────
P = []

P.append(dict(
    caminho="/criacao-de-sites-lisboa", tipo="servico", migalha="Criação de sites em Lisboa",
    servico="Criação de sites em Lisboa",
    area={"@type": "City", "name": "Lisboa", "containedInPlace": {"@type": "Country", "name": "Portugal"}},
    titulo="Criação de Sites em Lisboa · Design Exclusivo | Meta Designer",
    descricao="Criação de sites profissionais para negócios em Lisboa: design exclusivo com animações, perfeito no telemóvel e pronto para o Google e para o ChatGPT. Diagnóstico grátis.",
    etiqueta="Web design · Lisboa", h1_texto="Criação de sites em Lisboa",
    h1="Criação de sites <em>em Lisboa</em>",
    resumo="A Meta Designer cria sites profissionais para negócios de Lisboa e da Grande Lisboa: design exclusivo com animações, rápido no telemóvel e preparado para aparecer no Google e nas respostas do ChatGPT. Atendimento 100% online em português, com diagnóstico grátis de 15 minutos.",
    corpo=sec("Um site feito para <em>competir em Lisboa</em>",
              "<p>Em Lisboa, quase todas as áreas têm dezenas de negócios a disputar a mesma pesquisa: clínicas, restaurantes, imobiliárias, advogados, estúdios. Quem aparece primeiro e transmite mais confiança nos primeiros segundos fica com o contacto.</p>"
              "<p>Por isso cada site que criamos começa pelo que o cliente procura (o serviço, o bairro, a urgência) e só depois passa para o design. O resultado é um site que impressiona, mas que também responde de forma clara a quem pesquisa “perto de mim” no telemóvel.</p>"
              "<h3>Pesquisa local: Lisboa, bairro a bairro</h3><p>Ligamos o site ao teu perfil no Google Maps e escrevemos os textos com a tua zona de atuação (por exemplo Avenidas Novas, Parque das Nações, Alvalade, Oeiras ou Cascais), para que o Google perceba onde estás e a quem serves.</p>")
          + sec("Como <em>trabalhamos</em>", "<p>Tudo online, por videochamada, WhatsApp e e-mail. Não precisas de te deslocar: aprovas cada etapa no teu tempo.</p>" + PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO)
          + sec("Projetos <em>com ligação a Lisboa</em>", "<p>Alguns trabalhos do nosso portfólio. Os projetos conceito estão identificados como tal.</p>" + projetos(["seo", "nacar", "dentix", "legatus"])),
    faq=[
        ("Quanto custa criar um site em Lisboa?", "O valor depende do número de páginas e das funcionalidades de que precisas. Num diagnóstico grátis de 15 minutos dizemos-te quanto custa o teu, antes de avançares."),
        ("Têm escritório em Lisboa?", "Não. A Meta Designer é um estúdio brasileiro que trabalha 100% online para negócios em Portugal, em português de Portugal, por videochamada, WhatsApp e e-mail."),
        ("Quanto tempo demora a ficar online?", "Um site de uma página fica online em 2 a 5 dias úteis depois de recebermos os conteúdos. Sites maiores dependem do tamanho e da estrutura."),
        ("O site vai aparecer no Google?", "O site sai preparado para competir: estrutura, velocidade, textos e dados estruturados otimizados, e ligação ao Google Maps. Ninguém pode garantir o 1.º lugar, mas o teu site entra na corrida com a base certa."),
    ],
    chamada_titulo="Tens um negócio <em>em Lisboa?</em>",
    chamada_texto="Conversa grátis de 15 minutos: mostramos-te projetos do teu setor e dizemos-te quanto custa o teu site.",
))

P.append(dict(
    caminho="/criacao-de-sites-porto", tipo="servico", migalha="Criação de sites no Porto",
    servico="Criação de sites no Porto",
    area={"@type": "City", "name": "Porto", "containedInPlace": {"@type": "Country", "name": "Portugal"}},
    titulo="Criação de Sites no Porto · Design Exclusivo | Meta Designer",
    descricao="Criação de sites profissionais para negócios do Porto: design com animações, rápido no telemóvel e pronto para o Google e para a IA. Atendimento online e diagnóstico grátis.",
    etiqueta="Web design · Porto", h1_texto="Criação de sites no Porto",
    h1="Criação de sites <em>no Porto</em>",
    resumo="Sites profissionais para negócios do Porto e do Grande Porto, de Matosinhos a Gaia: design exclusivo com animações, perfeito no telemóvel e preparado para o Google e para os buscadores de IA. Atendimento 100% online e diagnóstico grátis de 15 minutos.",
    corpo=sec("Um site à altura <em>do teu negócio</em>",
              "<p>O Porto tem cada vez mais negócios que vivem da pesquisa online: clínicas, imobiliárias, restaurantes, alojamento local, serviços para empresas. Um site lento ou desatualizado faz o cliente voltar à pesquisa e escolher o vizinho.</p>"
              "<p>Desenhamos cada site do zero para a tua marca e escrevemos os textos a pensar em quem pesquisa no Porto: o serviço, a zona e as dúvidas que aparecem antes de ligar.</p>"
              "<h3>Visível no Google Maps e na pesquisa local</h3><p>Integramos o teu perfil do Google Maps e indicamos a tua zona de atuação (Boavista, Foz, Baixa, Matosinhos, Maia, Gaia), para que apareças a quem procura perto.</p>")
          + sec("Como <em>trabalhamos</em>", "<p>Tudo online e em português, com aprovação tua em cada etapa.</p>" + PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO)
          + sec("Projetos <em>do portfólio</em>", "<p>A Residência Nevogilde é um projeto conceito para o mercado imobiliário do Porto.</p>" + projetos(["nevogilde", "terraco", "cdt", "gaspar"])),
    faq=[
        ("Quanto custa um site no Porto?", "Depende do número de páginas e das funcionalidades de que precisas. Dizemos-te o valor exato num diagnóstico grátis de 15 minutos."),
        ("Preciso de reunir presencialmente?", "Não. Trabalhamos 100% online, por videochamada, WhatsApp e e-mail, em português de Portugal."),
        ("Posso editar o site depois?", "Sim. Mostramos-te como, em 15 minutos."),
        ("Emitem fatura?", "Sim. Explicamos como funciona a faturação na conversa grátis, antes de avançares."),
    ],
    chamada_titulo="O teu negócio <em>no Porto</em>, com um site à altura.",
    chamada_texto="Fala connosco: em 15 minutos dizemos-te o que precisas, quanto custa e quando fica pronto.",
))

P.append(dict(
    caminho="/sites-para-clinicas-dentarias", tipo="servico", migalha="Sites para clínicas dentárias",
    servico="Criação de sites para clínicas dentárias",
    titulo="Sites para Clínicas Dentárias e Dentistas | Meta Designer",
    descricao="Criação de sites para clínicas dentárias e dentistas em Portugal: marcação por WhatsApp, especialidades explicadas, pronto para o Google e o ChatGPT. Diagnóstico grátis.",
    etiqueta="Medicina dentária", h1_texto="Sites para clínicas dentárias",
    h1="Sites para <em>clínicas dentárias</em>",
    resumo="Criamos sites para clínicas dentárias, implantologia e reabilitação oral em Portugal: transmitem confiança logo no primeiro ecrã, explicam cada tratamento com clareza e levam o paciente a marcar consulta pelo WhatsApp ou formulário.",
    corpo=sec("O que um paciente procura <em>antes de marcar</em>",
              "<p>Quem procura um dentista quer resolver três dúvidas depressa: se a clínica trata o seu caso, se é de confiança e como marcar. O site tem de responder às três no telemóvel, em segundos.</p>"
              "<ul class=\"lista-check\">"
              "<li><strong>Especialidades explicadas</strong>: implantes, ortodontia, estética dentária, higiene oral, cada uma com a sua secção.</li>"
              "<li><strong>Equipa e instalações</strong> com fotografia real, que é o que gera confiança.</li>"
              "<li><strong>Marcação a um toque</strong>: WhatsApp, telefone e formulário sempre visíveis.</li>"
              "<li><strong>Localização e horários</strong> ligados ao Google Maps.</li>"
              "<li><strong>Perguntas frequentes</strong> sobre dor, preços indicativos e acordos, escritas para o Google e para a IA.</li>"
              "</ul>")
          + sec("Projetos <em>de medicina dentária</em>", "<p>Clínicas dentárias que já estão online connosco. O Nácar é um projeto conceito.</p>" + projetos(["dentix", "oralplus", "bica", "nacar"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para uma clínica dentária?", "Depende do número de páginas e das funcionalidades. Uma clínica com várias especialidades costuma precisar de mais páginas; num diagnóstico grátis de 15 minutos dizemos-te o valor exato."),
        ("O site permite marcar consultas?", "Sim. Incluímos WhatsApp e formulário em todas as secções. Se já usas um software de marcação online, podemos ligar o botão de marcação a esse sistema."),
        ("Posso mostrar casos antes e depois?", "Podes, desde que tenhas autorização dos pacientes e respeites as regras da Ordem dos Médicos Dentistas sobre publicidade. Ajudamos-te a apresentar os casos de forma cuidada."),
        ("O site aparece quando alguém pesquisa “dentista perto de mim”?", "Preparamos o site para a pesquisa local: textos com a tua zona, dados estruturados e ligação ao Google Maps. A posição depende também do teu perfil no Google e das avaliações dos pacientes."),
    ],
    chamada_titulo="Mais pacientes a <em>marcar pelo site</em>.",
    chamada_texto="Mostramos-te outros projetos de clínicas e dizemos-te quanto custa o teu site, numa conversa grátis de 15 minutos.",
))

P.append(dict(
    caminho="/sites-para-advogados", tipo="servico", migalha="Sites para advogados",
    servico="Criação de sites para advogados e escritórios de advocacia",
    titulo="Sites para Advogados e Escritórios | Meta Designer",
    descricao="Criação de sites para advogados e sociedades de advogados em Portugal: sóbrios, credíveis, com áreas de prática claras e prontos para o Google e a IA. Diagnóstico grátis.",
    etiqueta="Advocacia", h1_texto="Sites para advogados",
    h1="Sites para <em>advogados</em>",
    resumo="Criamos sites para advogados e sociedades de advogados em Portugal: sóbrios e credíveis, com as áreas de prática bem explicadas e um contacto simples e discreto. Prontos para o Google e para os buscadores de IA.",
    corpo=sec("Credibilidade <em>antes do primeiro contacto</em>",
              "<p>Quem procura um advogado está muitas vezes preocupado e com pressa. O site tem de transmitir seriedade, mostrar experiência e explicar em linguagem simples como podes ajudar.</p>"
              "<ul class=\"lista-check\">"
              "<li><strong>Áreas de prática</strong> com páginas próprias: família, laboral, imobiliário, empresas, imigração.</li>"
              "<li><strong>Perfil dos advogados</strong> com formação e percurso.</li>"
              "<li><strong>Contacto discreto</strong> por formulário, telefone ou WhatsApp, com política de privacidade em regra.</li>"
              "<li><strong>Conteúdo informativo</strong> que responde às perguntas que as pessoas fazem ao Google e ao ChatGPT.</li>"
              "</ul>"
              "<p>Os textos respeitam as regras do Estatuto da Ordem dos Advogados sobre informação e publicidade: informativos, sem promessas de resultados.</p>")
          + sec("Projeto <em>de advocacia</em>", projetos(["legatus"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para um escritório de advogados?", "Depende do número de páginas e das funcionalidades. Escritórios com várias áreas de prática e advogados costumam precisar de mais páginas; dizemos-te o valor exato num diagnóstico grátis de 15 minutos."),
        ("Os textos respeitam as regras da Ordem dos Advogados?", "Sim. Escrevemos textos informativos e sóbrios, sem promessas de resultados nem comparações. A revisão final do conteúdo é sempre tua."),
        ("Posso ter um blog com artigos jurídicos?", "Sim. Artigos que respondem a dúvidas comuns são uma das melhores formas de aparecer no Google e nas respostas da IA."),
        ("O site está preparado para o RGPD?", "Sim. Incluímos política de privacidade, gestão de cookies e formulários com consentimento."),
    ],
    chamada_titulo="Um site <em>à altura do teu escritório</em>.",
    chamada_texto="Conversa grátis de 15 minutos, sem compromisso.",
))

P.append(dict(
    caminho="/sites-para-imobiliarias", tipo="servico", migalha="Sites para imobiliárias",
    servico="Criação de sites para imobiliárias e empreendimentos",
    titulo="Sites para Imobiliárias e Empreendimentos | Meta Designer",
    descricao="Criação de sites para imobiliárias, consultores e empreendimentos em Portugal: imagens de grande impacto, plantas, galeria e contacto rápido. Diagnóstico grátis.",
    etiqueta="Imobiliário", h1_texto="Sites para imobiliárias",
    h1="Sites para <em>imobiliárias</em>",
    resumo="Criamos sites para imobiliárias, consultores e empreendimentos em Portugal, com imagens de grande impacto, animações de cinema e um caminho curto até ao pedido de visita. Prontos para o Google e para a IA.",
    corpo=sec("Vender <em>o espaço antes da visita</em>",
              "<p>No imobiliário, o site é a primeira visita ao imóvel. Fotografia, vídeo e animação têm de mostrar a luz, a vista e os acabamentos, e o pedido de informação tem de estar sempre à mão.</p>"
              "<ul class=\"lista-check\">"
              "<li><strong>Landing pages de empreendimento</strong> com galeria, plantas, tipologias e localização.</li>"
              "<li><strong>Pedido de visita</strong> por WhatsApp ou formulário, em todas as secções.</li>"
              "<li><strong>Mapa e pontos de interesse</strong> da zona: escolas, transportes, praia, comércio.</li>"
              "<li><strong>Versão em inglês</strong> para compradores estrangeiros, quando fizer sentido.</li>"
              "</ul>")
          + sec("Projetos <em>de imobiliário</em>", "<p>A Residência Nevogilde é um projeto conceito.</p>" + projetos(["terraco", "nevogilde"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para um empreendimento imobiliário?", "Depende do número de páginas e das funcionalidades: uma página de apresentação é a opção mais simples, e sites com vários imóveis ou integração com portais exigem mais trabalho. Dizemos-te o valor numa conversa grátis de 15 minutos."),
        ("Posso ligar o site ao meu software de imóveis ou aos portais?", "Depende do software. Avaliamos contigo na conversa inicial se a integração é possível e qual o custo."),
        ("O site pode ter versão em inglês?", "Sim, quando o público inclui compradores estrangeiros."),
        ("Quanto tempo demora?", "Uma página de empreendimento fica online em 2 a 5 dias úteis depois de recebermos as imagens e os textos."),
    ],
    chamada_titulo="O teu próximo empreendimento, <em>com um site de cinema</em>.",
    chamada_texto="Mostramos-te projetos do setor e dizemos-te quanto custa, em 15 minutos.",
))

P.append(dict(
    caminho="/quanto-custa-um-site", tipo="guia", migalha="Quanto custa um site",
    titulo="Quanto Custa um Site em Portugal (2026) | Meta Designer",
    descricao="Quanto custa um site profissional em Portugal: o que faz variar o preço (páginas, funcionalidades, loja online, conteúdos, línguas), custos anuais e como evitar surpresas.",
    etiqueta="Guia · Preços", h1_texto="Quanto custa um site em Portugal?",
    h1="Quanto custa <em>um site em Portugal?</em>",
    resumo="Depende do que o site tem de fazer. Uma página de apresentação simples custa muito menos do que uma loja online ou um site com dezenas de páginas. Neste guia explicamos o que faz variar o preço, os custos anuais que muitas vezes ficam esquecidos e como chegamos ao valor de um site na Meta Designer.",
    corpo=sec("O que <em>entra no preço</em> de um site",
              "<table class=\"tabela\"><thead><tr><th>Componente</th><th>O que é</th><th>Pesa no preço?</th></tr></thead><tbody>"
              "<tr><td>Número de páginas</td><td>Uma página única (landing page) ou várias páginas (serviços, sobre, blog, contactos).</td><td>Muito</td></tr>"
              "<tr><td>Design</td><td>Modelo pronto ou design exclusivo, com ou sem animações.</td><td>Muito</td></tr>"
              "<tr><td>Funcionalidades</td><td>Marcações, área de cliente, formulários avançados, integrações com outros sistemas.</td><td>Muito</td></tr>"
              "<tr><td>Loja online</td><td>Catálogo de produtos, pagamentos, envios e gestão de encomendas.</td><td>Muito</td></tr>"
              "<tr><td>Línguas</td><td>Cada língua extra (inglês, francês, espanhol) é mais uma versão de todas as páginas.</td><td>Médio</td></tr>"
              "<tr><td>Textos e imagens</td><td>Se és tu a fornecer ou se a agência escreve e trata as imagens.</td><td>Médio</td></tr>"
              "<tr><td>SEO</td><td>Preparação para o Google: estrutura, velocidade, dados estruturados.</td><td>Médio</td></tr>"
              "<tr><td>Domínio e alojamento</td><td>O endereço (.pt, .com) e o servidor onde o site vive. Pagam-se todos os anos.</td><td>Baixo, mas recorrente</td></tr>"
              "</tbody></table>")
          + sec("Custos <em>que se esquecem</em>",
                "<p>Além do valor do projeto, um site tem custos anuais: o domínio, o alojamento e, se houver, licenças de plugins ou de software de marcações. Antes de fechar qualquer orçamento, pergunta sempre:</p>"
                "<ul class=\"lista-check\"><li><strong>O domínio fica em meu nome?</strong> Deve ficar.</li><li><strong>Quanto custa o alojamento por ano</strong> e quem o renova?</li><li><strong>Consigo editar o site sozinho</strong> ou cada alteração é paga?</li><li><strong>O site é meu</strong> se mudar de agência?</li></ul>")
          + sec("Quanto custa <em>na Meta Designer</em>",
                "<p>Não temos tabela fechada, porque cada negócio precisa de coisas diferentes. O valor depende do número de páginas e das funcionalidades: se tem loja online, quantas línguas, se escrevemos nós os textos ou se já os tens. Em todos os casos, design exclusivo, animações, versão para telemóvel, SEO e preparação para a IA vêm incluídos.</p>"
                "<p>Num <strong>diagnóstico grátis de 15 minutos</strong> percebemos o que precisas e dizemos-te o valor exato, por escrito, antes de avançares.</p>"
                "<p>Pagas só 20% para começar. Os restantes 80% só depois de aprovares a última fase, com o site pronto. Domínio e alojamento dependem do plano que escolheres e explicamos tudo antes de avançares.</p>"
                "<div class=\"botoes\"><a class=\"btn-borda\" href=\"/#contacto\">Saber quanto custa o meu</a></div>")
          + sec("Barato <em>pode sair caro?</em>",
                "<p>Um site muito barato pode sair caro se for lento, se não aparecer no Google ou se ficar preso a uma plataforma que não controlas. O preço certo é o de um site que traz contactos e que é teu. Compara sempre o que está incluído, não só o valor.</p>"),
    faq=[
        ("Quanto custa um site simples em Portugal?", "Uma página de apresentação simples é a opção mais económica, porque tem menos conteúdo e menos funcionalidades. Na Meta Designer inclui sempre design exclusivo, versão para telemóvel e SEO, e dizemos-te o valor exato num diagnóstico grátis de 15 minutos."),
        ("O domínio e o alojamento estão incluídos?", "Depende do plano. Explicamos-te tudo na conversa grátis de 15 minutos, antes de avançares."),
        ("Tenho de pagar tudo no início?", "Na Meta Designer pagas 20% para começar e 80% só depois de aprovares o site pronto."),
        ("Quanto custa manter um site por ano?", "Os custos anuais fixos são o domínio e o alojamento. Alterações de conteúdo podes fazer tu, depois de uma formação de 15 minutos."),
    ],
    chamada_titulo="Queres saber <em>quanto custa o teu?</em>",
    chamada_texto="Em 15 minutos dizemos-te o que precisas, quanto custa e quando fica pronto.",
))

P.append(dict(
    caminho="/aparecer-no-chatgpt", tipo="guia", migalha="Como aparecer no ChatGPT",
    titulo="Como Aparecer no ChatGPT e Gemini (GEO) | Meta Designer",
    descricao="Como fazer o teu negócio aparecer nas respostas do ChatGPT, Gemini e Perplexity: o que é GEO, o que a IA lê num site e uma checklist prática para negócios em Portugal.",
    etiqueta="Guia · SEO para IA", h1_texto="Como aparecer no ChatGPT, no Gemini e no Perplexity",
    h1="Como aparecer <em>no ChatGPT</em>",
    resumo="Cada vez mais pessoas perguntam ao ChatGPT, ao Gemini ou ao Perplexity qual é o melhor serviço perto delas. A IA responde com poucos nomes. Para estares entre eles, o teu site tem de ser fácil de ler, de entender e de citar. A isto chama-se GEO (Generative Engine Optimization).",
    corpo=sec("O que é <em>GEO</em>?",
              "<p>GEO é a otimização de um site para os buscadores de inteligência artificial. Enquanto o SEO tradicional trabalha para aparecer nos links do Google, o GEO trabalha para que a IA use o teu site como fonte quando responde a uma pergunta.</p>"
              "<p>As duas coisas somam-se: muitos buscadores de IA consultam a web em tempo real e apoiam-se em sites bem posicionados e bem estruturados.</p>")
          + sec("O que a IA <em>lê antes de recomendar</em>",
                "<ul class=\"lista-check\">"
                "<li><strong>Serviços explicados com clareza</strong>: o que fazes, onde e para quem, em frases diretas.</li>"
                "<li><strong>Dados estruturados (schema.org)</strong>: nome, serviços, zona, contactos e perguntas frequentes num formato que as máquinas entendem.</li>"
                "<li><strong>Perguntas frequentes reais</strong>, com respostas curtas e completas.</li>"
                "<li><strong>Presença local consistente</strong>: o mesmo nome, morada e telefone no site, no Google Maps e nos diretórios.</li>"
                "<li><strong>Velocidade e acesso</strong>: páginas leves e um robots.txt que deixa entrar os robôs de IA.</li>"
                "<li><strong>Sinais de confiança</strong>: avaliações, menções noutros sites, projetos e equipa reais.</li>"
                "</ul>")
          + sec("Checklist <em>para o teu site</em>",
                "<table class=\"tabela\"><thead><tr><th>Verificar</th><th>Como</th></tr></thead><tbody>"
                "<tr><td>Os robôs de IA podem ler o site?</td><td>No ficheiro robots.txt, não bloquear GPTBot, OAI-SearchBot, PerplexityBot, ClaudeBot e Google-Extended.</td></tr>"
                "<tr><td>Há dados estruturados?</td><td>Organization ou LocalBusiness, Service e FAQPage, validados no teste de resultados avançados do Google.</td></tr>"
                "<tr><td>A primeira frase de cada página responde?</td><td>Começa por dizer o que é, para quem e onde. A IA cita frases que se percebem sozinhas.</td></tr>"
                "<tr><td>Tens um ficheiro llms.txt?</td><td>Um resumo em texto do negócio, pensado para modelos de linguagem.</td></tr>"
                "<tr><td>O Google Maps está completo?</td><td>Categoria, horário, fotos e avaliações. Muitos assistentes usam estes dados.</td></tr>"
                "</tbody></table>")
          + sec("Garantias? <em>Não há</em>.",
                "<p>Ninguém controla o que a IA responde, tal como ninguém pode garantir o 1.º lugar no Google. O que se pode fazer é dar à IA a melhor informação possível sobre o teu negócio. Todos os sites da Meta Designer saem com esta base: dados estruturados, perguntas frequentes, llms.txt e acesso aberto aos buscadores de IA.</p>"),
    faq=[
        ("O que é GEO?", "GEO (Generative Engine Optimization) é a otimização de um site para aparecer nas respostas de buscadores de IA como o ChatGPT, o Gemini e o Perplexity."),
        ("SEO e GEO são a mesma coisa?", "Não, mas complementam-se. O SEO trabalha a posição nos resultados do Google; o GEO trabalha a forma como a IA lê, entende e cita o teu site. Uma boa base técnica serve os dois."),
        ("Posso pagar para aparecer no ChatGPT?", "Não é possível comprar uma recomendação orgânica no ChatGPT. O caminho é ter um site claro, estruturado e com sinais de confiança."),
        ("Os sites da Meta Designer já vêm preparados para a IA?", "Sim. Incluem dados estruturados, perguntas frequentes, llms.txt e robots.txt aberto aos buscadores de IA."),
    ],
    chamada_titulo="Queres que a IA <em>recomende o teu negócio?</em>",
    chamada_texto="Criamos sites preparados para o Google e para a IA. Fala connosco: a conversa é grátis.",
))


FAQ_CIDADE = lambda cidade: [
    (f"Quanto custa criar um site em {cidade}?", "O valor depende do número de páginas e das funcionalidades de que precisas. Dizemos-te o preço exato num diagnóstico grátis de 15 minutos, antes de avançares."),
    ("Preciso de reunir presencialmente?", "Não. A Meta Designer é um estúdio brasileiro que trabalha 100% online para negócios em Portugal, em português de Portugal, por videochamada, WhatsApp e e-mail."),
    ("Quanto tempo demora?", "Um site de uma página fica online em 2 a 5 dias úteis depois de recebermos os conteúdos. Sites maiores dependem do tamanho e da estrutura."),
    ("O site aparece no Google Maps?", "Ligamos o site ao teu perfil do Google Maps e indicamos a tua zona de atuação nos textos e nos dados estruturados. A posição no mapa depende também do teu perfil e das avaliações."),
]


def cidade(caminho, nome, prep, regiao, intro, contexto, zonas, proj, nota_proj=""):
    return dict(
        caminho=caminho, tipo="servico", migalha=f"Criação de sites {prep} {nome}",
        servico=f"Criação de sites {prep} {nome}",
        area={"@type": "AdministrativeArea" if regiao else "City", "name": nome, "containedInPlace": {"@type": "Country", "name": "Portugal"}},
        titulo=f"Criação de Sites {prep} {nome} · Design Exclusivo | Meta Designer",
        descricao=f"Criação de sites profissionais para negócios {prep} {nome}: design com animações, rápido no telemóvel e pronto para o Google e para a IA. Atendimento online e diagnóstico grátis.",
        etiqueta=f"Web design · {nome}", h1_texto=f"Criação de sites {prep} {nome}",
        h1=f"Criação de sites <em>{prep} {nome}</em>",
        resumo=intro,
        corpo=sec(f"Pensado para <em>quem pesquisa {prep} {nome}</em>", contexto
                  + f"<h3>Pesquisa local {prep} {nome}</h3><p>Escrevemos os textos com a tua zona de atuação ({zonas}) e ligamos o site ao teu perfil do Google Maps, para que o Google perceba onde estás e a quem serves.</p>")
              + sec("Como <em>trabalhamos</em>", "<p>Tudo online e em português, com aprovação tua em cada etapa.</p>" + PROCESSO)
              + sec("O que vem <em>incluído</em>", INCLUIDO)
              + sec("Projetos <em>do portfólio</em>", (f"<p>{nota_proj}</p>" if nota_proj else "") + projetos(proj)),
        faq=FAQ_CIDADE(nome),
        chamada_titulo=f"Tens um negócio <em>{prep} {nome}?</em>",
        chamada_texto="Conversa grátis de 15 minutos: mostramos-te projetos do teu setor e dizemos-te quanto custa o teu site.",
    )


P.append(cidade("/criacao-de-sites-braga", "Braga", "em", False,
    "Sites profissionais para negócios de Braga e do Minho, de Guimarães a Barcelos: design exclusivo com animações, perfeito no telemóvel e preparado para o Google e para os buscadores de IA. Atendimento 100% online, com diagnóstico grátis de 15 minutos.",
    "<p>Braga é uma das cidades mais jovens do país, com uma universidade forte, uma indústria tecnológica em crescimento e muito comércio e serviços de proximidade. É um público que pesquisa no telemóvel e decide depressa.</p><p>Um site rápido, claro e com contacto a um toque faz a diferença entre receber o pedido ou vê-lo ir para o concorrente da rua ao lado.</p>",
    "centro histórico, Maximinos, São Victor, Guimarães, Barcelos, Vila Verde", ["cdt", "gaspar", "legatus", "dentix"]))

P.append(cidade("/criacao-de-sites-coimbra", "Coimbra", "em", False,
    "Sites profissionais para negócios de Coimbra e da Região Centro: design exclusivo com animações, rápido no telemóvel e pronto para o Google e para a IA. Atendimento 100% online em português, com diagnóstico grátis de 15 minutos.",
    "<p>Coimbra junta saúde, ensino e turismo: clínicas e consultórios, explicações e formação, restauração e alojamento. Em todos estes setores, a primeira impressão acontece no Google, muitas vezes antes de o cliente saber o teu nome.</p><p>Por isso desenhamos o site a partir do que as pessoas pesquisam em Coimbra e das dúvidas que têm antes de ligar.</p>",
    "Baixa, Celas, Solum, Santa Clara, Figueira da Foz, Cantanhede", ["oralplus", "funchal", "gaspar", "conecta"]))

P.append(cidade("/criacao-de-sites-algarve", "Algarve", "no", True,
    "Sites profissionais para negócios do Algarve, de Faro a Lagos: design exclusivo com animações, perfeito no telemóvel, em português e em inglês quando fizer sentido, e preparado para o Google e para a IA. Atendimento 100% online.",
    "<p>No Algarve, grande parte dos clientes chega pela pesquisa: turistas à procura de alojamento, restaurantes e experiências, e residentes estrangeiros à procura de serviços. Um site bonito mas lento, ou só em português, perde metade dessas pessoas.</p><p>Criamos sites rápidos, com galeria de impacto, reservas e contacto por WhatsApp, e versão em inglês para o público internacional.</p>",
    "Faro, Loulé, Albufeira, Portimão, Lagos, Tavira, Vilamoura", ["conecta", "terraco", "serena", "amplify"], "A Serena é um projeto conceito."))

P.append(cidade("/criacao-de-sites-madeira", "Madeira", "na", True,
    "Sites profissionais para negócios da Madeira, do Funchal ao Porto Santo: design exclusivo com animações, rápido no telemóvel e preparado para o Google e para os buscadores de IA. Atendimento 100% online, com diagnóstico grátis de 15 minutos.",
    "<p>Na Madeira, turismo, saúde e serviços vivem da pesquisa online. Quem chega à ilha procura no telemóvel, e quem vive cá compara antes de marcar.</p><p>Já temos clientes na Madeira, como a Clínica em Casa, de saúde ao domicílio no Funchal. Sabemos o que um site tem de mostrar para gerar confiança e contactos na ilha.</p>",
    "Funchal, Santa Cruz, Câmara de Lobos, Machico, Caniço, Porto Santo", ["funchal", "gaspar", "oralplus", "conecta"]))

P.append(dict(
    caminho="/sites-para-clinicas", tipo="servico", migalha="Sites para clínicas e saúde",
    servico="Criação de sites para clínicas, consultórios e profissionais de saúde",
    titulo="Sites para Clínicas, Fisioterapia e Saúde | Meta Designer",
    descricao="Criação de sites para clínicas, fisioterapia, nutrição e saúde ao domicílio em Portugal: confiança, especialidades claras e marcação por WhatsApp. Diagnóstico grátis.",
    etiqueta="Saúde e bem-estar", h1_texto="Sites para clínicas e profissionais de saúde",
    h1="Sites para <em>clínicas e saúde</em>",
    resumo="Criamos sites para clínicas, consultórios, fisioterapia, nutrição e saúde ao domicílio em Portugal: transmitem confiança, explicam cada serviço com clareza e levam o paciente a marcar pelo WhatsApp ou formulário.",
    corpo=sec("O que um paciente <em>precisa de ver</em>",
              "<ul class=\"lista-check\">"
              "<li><strong>Serviços e especialidades</strong> explicados em linguagem simples.</li>"
              "<li><strong>Equipa, formação e instalações</strong> com fotografia real.</li>"
              "<li><strong>Marcação a um toque</strong> por WhatsApp, telefone ou formulário.</li>"
              "<li><strong>Zona de atendimento</strong>, horários e acordos ou seguros aceites.</li>"
              "<li><strong>Perguntas frequentes</strong> que respondem às dúvidas antes da primeira consulta.</li>"
              "</ul>"
              "<p>Para clínicas dentárias temos uma página própria: <a href=\"/sites-para-clinicas-dentarias\">sites para clínicas dentárias</a>.</p>")
          + sec("Projetos <em>de saúde e bem-estar</em>", "<p>A Serena é um projeto conceito.</p>" + projetos(["gaspar", "funchal", "serena", "oralplus"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para uma clínica?", "Depende do número de páginas e das funcionalidades. Clínicas com várias especialidades costumam precisar de mais páginas; num diagnóstico grátis de 15 minutos dizemos-te o valor exato."),
        ("Posso ligar o site ao meu sistema de marcações?", "Sim, se o sistema tiver ligação ou página de marcação online. Avaliamos contigo na conversa inicial."),
        ("Os dados dos pacientes ficam protegidos?", "O site usa ligação cifrada (HTTPS), formulários com consentimento e política de privacidade conforme o RGPD."),
        ("Fazem sites para saúde ao domicílio?", "Sim. A Clínica em Casa, no Funchal, é um dos nossos clientes de saúde ao domicílio."),
    ],
    chamada_titulo="Mais pacientes a <em>marcar pelo site</em>.",
    chamada_texto="Conversa grátis de 15 minutos: dizemos-te o que precisas, quanto custa e quando fica pronto.",
))

P.append(dict(
    caminho="/sites-para-restaurantes", tipo="servico", migalha="Sites para restaurantes",
    servico="Criação de sites para restaurantes, cafés e pastelarias",
    titulo="Sites para Restaurantes, Cafés e Pastelarias | Meta Designer",
    descricao="Criação de sites para restaurantes em Portugal: menu sempre atualizado, reservas por WhatsApp, fotos que dão fome e presença no Google Maps. Diagnóstico grátis.",
    etiqueta="Restauração", h1_texto="Sites para restaurantes",
    h1="Sites para <em>restaurantes</em>",
    resumo="Criamos sites para restaurantes, cafés e pastelarias em Portugal: menu fácil de atualizar, reservas por WhatsApp, fotografia que abre o apetite e ligação ao Google Maps.",
    corpo=sec("O que quem procura <em>onde comer</em> quer ver",
              "<p>Quem pesquisa um restaurante quer saber três coisas, quase sempre no telemóvel: o que se come, quanto custa e se há mesa. Tudo o resto é secundário.</p>"
              "<ul class=\"lista-check\">"
              "<li><strong>Menu em texto</strong>, não em PDF: o Google lê-o e o cliente vê-o sem fazer zoom.</li>"
              "<li><strong>Reservas por WhatsApp</strong> ou ligação ao teu sistema de reservas.</li>"
              "<li><strong>Fotografia de impacto</strong> dos pratos e do espaço.</li>"
              "<li><strong>Horários, localização e estacionamento</strong> ligados ao Google Maps.</li>"
              "<li><strong>Versão em inglês</strong> para zonas turísticas.</li>"
              "</ul>")
          + sec("O nosso <em>portfólio</em>", "<p>Ainda não temos restaurantes no portfólio público. Estes são exemplos do nível de design e de detalhe que trazemos a cada projeto (a Serena é um projeto conceito).</p>" + projetos(["serena", "conecta", "amplify", "terraco"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para um restaurante?", "Depende do número de páginas e das funcionalidades. Uma página com menu, galeria, horários e reservas é a opção mais simples; dizemos-te o valor exato num diagnóstico grátis de 15 minutos."),
        ("Consigo atualizar o menu sozinho?", "Sim. Mostramos-te como, em 15 minutos."),
        ("O site pode receber reservas?", "Sim: por WhatsApp, por formulário ou com ligação ao sistema de reservas que já usas."),
        ("Vale a pena ter site se já estou no Instagram e no Google Maps?", "Sim. O site é o único canal que é teu, aparece nas pesquisas do Google e da IA e junta menu, reservas e contactos num só sítio."),
    ],
    chamada_titulo="Mais mesas cheias <em>a partir do Google</em>.",
    chamada_texto="Fala connosco: a conversa é grátis e sem compromisso.",
))

P.append(dict(
    caminho="/sites-para-alojamento-local", tipo="servico", migalha="Sites para alojamento local",
    servico="Criação de sites para alojamento local, guest houses e turismo rural",
    titulo="Sites para Alojamento Local e Guest Houses | Meta Designer",
    descricao="Criação de sites para alojamento local, guest houses e turismo rural em Portugal: reservas diretas, galeria de impacto, português e inglês. Diagnóstico grátis.",
    etiqueta="Turismo", h1_texto="Sites para alojamento local",
    h1="Sites para <em>alojamento local</em>",
    resumo="Criamos sites para alojamento local, guest houses e turismo rural em Portugal: galeria de impacto, reservas diretas por WhatsApp ou motor de reservas, e versão em português e inglês.",
    corpo=sec("Mais <em>reservas diretas</em>",
              "<p>As plataformas de reservas trazem hóspedes, mas cobram comissão em cada estadia. Um site próprio dá-te um canal direto para quem já te conhece, para quem volta e para quem te encontra no Google.</p>"
              "<ul class=\"lista-check\">"
              "<li><strong>Galeria e vídeo</strong> que mostram a luz, a vista e os quartos.</li>"
              "<li><strong>Reserva direta</strong> por WhatsApp, formulário ou ligação ao teu motor de reservas.</li>"
              "<li><strong>Português e inglês</strong> para o público internacional.</li>"
              "<li><strong>O que fazer na zona</strong>, que responde a pesquisas e à IA.</li>"
              "<li><strong>Número de registo de AL</strong> visível, como a lei exige.</li>"
              "</ul>")
          + sec("Projetos <em>do portfólio</em>", "<p>A Residência Nevogilde é um projeto conceito.</p>" + projetos(["conecta", "nevogilde", "terraco", "amplify"]))
          + sec("Como <em>trabalhamos</em>", PROCESSO)
          + sec("O que vem <em>incluído</em>", INCLUIDO),
    faq=[
        ("Quanto custa um site para alojamento local?", "Depende do número de páginas e das funcionalidades: várias unidades, motor de reservas ou várias línguas pedem mais trabalho. Dizemos-te o valor exato numa conversa grátis de 15 minutos."),
        ("O site pode ligar ao meu motor de reservas?", "Sim, se o teu motor tiver widget ou página de reserva. Avaliamos contigo na conversa inicial."),
        ("Faz sentido ter site se já estou no Booking e no Airbnb?", "Sim: o site traz reservas diretas sem comissão, sobretudo de hóspedes que voltam ou que te encontram no Google."),
        ("O site pode ter versão em inglês?", "Sim, e para alojamento local recomendamos."),
    ],
    chamada_titulo="Mais reservas, <em>menos comissões</em>.",
    chamada_texto="Conversa grátis de 15 minutos para veres o que um site pode fazer pelo teu alojamento.",
))


def escrever_sitemap():
    """Sitemap com Portugal (raiz) e Brasil (/br). Usado por este gerador e pelo gerar_paginas_br.py."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import gerar_paginas_br as br
    urls = [("/", "1.0", "monthly")] + [(p["caminho"], "0.8" if p["tipo"] == "servico" else "0.7", "monthly") for p in P] + [("/privacidade", "0.3", None), ("/termos", "0.3", None)]
    urls += [("/br", "0.9", "monthly")] + [(p["caminho"], "0.8", "monthly") for p in br.P_BR] + [(p["caminho"], "0.3", None) for p in br.P_LEGAL]
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr, cf in urls:
        cfx = f"<changefreq>{cf}</changefreq>" if cf else ""
        linhas.append(f"  <url><loc>{DOMINIO}{u}</loc><lastmod>{HOJE}</lastmod>{cfx}<priority>{pr}</priority></url>")
    linhas.append("</urlset>")
    (SITE / "sitemap.xml").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("ok sitemap.xml", len(urls), "URLs")


def legais_pt():
    import re
    out = []
    for nome, migalha in (("privacidade", "Política de Privacidade"), ("termos", "Termos e Condições")):
        s = (SITE / "ferramentas" / "legal_pt" / f"{nome}.html").read_text(encoding="utf-8")
        titulo = re.search(r"<!-- titulo: (.*?) -->", s).group(1)
        descricao = re.search(r"<!-- descricao: (.*?) -->", s).group(1)
        out.append(dict(caminho=f"/{nome}", tipo="legal", migalha=migalha, titulo=titulo, descricao=descricao,
                        robots="index, follow", corpo=s.split("\n", 2)[2]))
    return out


P404 = dict(caminho="/404", tipo="404", migalha="Página não encontrada", titulo="Página não encontrada | Meta Designer",
            descricao="O endereço que procuras não existe ou mudou de lugar.", robots="noindex, follow",
            corpo='<p class="etiqueta">Erro 404</p><h1>Esta página <em>saiu da rota.</em></h1>'
                  '<p>O endereço que procuras não existe ou mudou de lugar. A meta continua no mesmo sítio.</p>'
                  '<div class="botoes"><a class="btn-wa" href="/">Ir para a página principal</a>'
                  '<a class="btn-borda" href="/br" hreflang="pt-BR" lang="pt-BR">Estou no Brasil</a></div>')


def main():
    import moldura
    (SITE / "pt").mkdir(exist_ok=True)
    for p in P:
        destino = SITE / (moldura.caminho(p["caminho"], "pt").strip("/") + ".html")
        destino.write_text(pagina(p), encoding="utf-8")
        print("ok", destino.relative_to(SITE))
    for p in legais_pt():
        destino = SITE / (moldura.caminho(p["caminho"], "pt").strip("/") + ".html")
        destino.write_text(pagina_simples(p), encoding="utf-8")
        print("ok", destino.relative_to(SITE))


if __name__ == "__main__":
    main()
