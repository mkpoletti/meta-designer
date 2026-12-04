# Meta Designer · páginas de SEO do BRASIL (pt-BR, "você", sem preço), em /br/...
# Uso (na pasta site/):  python -I ferramentas/gerar_paginas_br.py
# Gera site/br/*.html e reescreve o sitemap.xml com as páginas de Portugal e do Brasil.
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_paginas as pt  # noqa: E402  (reaproveita PROJ, projetos(), faq_html(), sec(), SVG e o sitemap)

SITE, DOMINIO, HOJE = pt.SITE, pt.DOMINIO, pt.HOJE
esc, sec, faq_html = pt.esc, pt.sec, pt.faq_html
WHATS = "https://wa.me/5521966289500?text=" + "Ol%C3%A1!%20Vim%20pelo%20site%20e%20quero%20um%20or%C3%A7amento%20de%20site%20para%20a%20minha%20empresa."

PAGINAS_MENU_BR = [
    ("/br/criacao-de-sites-sao-paulo", "Criação de sites em São Paulo"),
    ("/br/criacao-de-sites-rio-de-janeiro", "Criação de sites no Rio de Janeiro"),
    ("/br/criacao-de-sites-belo-horizonte", "Criação de sites em Belo Horizonte"),
    ("/br/criacao-de-sites-barra-da-tijuca", "Criação de sites na Barra da Tijuca"),
    ("/br/criacao-de-sites-niteroi", "Criação de sites em Niterói"),
    ("/br/sites-para-dentistas", "Sites para dentistas"),
    ("/br/sites-para-advogados", "Sites para advogados"),
    ("/br/sites-para-clinicas-de-estetica", "Sites para clínicas de estética"),
]

PROCESSO = """
<div class="passos">
  <div class="passo"><b>01</b><h3>Desenhar</h3><p>Design exclusivo com as cores, as fontes e as animações da sua marca. Você aprova o layout antes de seguirmos.</p></div>
  <div class="passo"><b>02</b><h3>Construir</h3><p>Site rápido, seguro (SSL) e perfeito no celular. Um site de uma página fica no ar em 2 a 5 dias úteis depois que recebemos os conteúdos.</p></div>
  <div class="passo"><b>03</b><h3>Ser encontrado</h3><p>Estrutura, textos e dados estruturados para o Google e para os buscadores de IA (ChatGPT, Gemini e Perplexity), com integração ao Google Maps.</p></div>
</div>"""

INCLUIDO = """
<ul class="lista-check">
  <li><strong>Design exclusivo com animações</strong>, nada de modelo pronto.</li>
  <li><strong>Perfeito no celular</strong>, onde está a maior parte das visitas.</li>
  <li><strong>SEO e GEO incluídos</strong>: títulos, descrições, dados estruturados, velocidade e textos pensados para o Google e para a IA.</li>
  <li><strong>WhatsApp e formulário</strong> à vista em todas as seções.</li>
  <li><strong>LGPD</strong>: política de privacidade e controle de cookies.</li>
  <li><strong>Google Analytics</strong> e integração com o Google Maps e o Perfil da Empresa.</li>
  <li><strong>Atendimento humano</strong> e um treinamento de 15 minutos para você editar o site.</li>
</ul>"""


BR = dict(pt.PT,
    lang="pt-BR", locale="pt_BR", inicio="/br", whats=WHATS, cta="Falar no WhatsApp", pular="Pular para o conteúdo",
    menu=[("/br#portfolio", "Projetos"), ("/br#metodo", "Método"), ("/br#designer", "Designer"), ("/br#duvidas", "Dúvidas")],
    paginas=PAGINAS_MENU_BR, paginas_titulo="Sites por cidade e setor:",
    navegacao=[("/br", "Início"), ("/br#portfolio", "Portfólio"), ("/br#metodo", "Como funciona"), ("/br#designer", "Designer"), ("/br#duvidas", "Dúvidas")],
    contacto=["Rio de Janeiro, RJ", "Atendimento em todo o Brasil", "Online, por vídeo e WhatsApp"],
    legais=[("/br/privacidade", "Privacidade"), ("/br/termos", "Termos")], outro=("/", "pt-PT", "Portugal"),
    copy="© 2026 Meta Designer · Estúdio de web design no Rio de Janeiro, atendendo todo o Brasil",
    flutuante=("Atendimento personalizado", "Fale com o Mike"), whats_label="Falar com o Mike no WhatsApp",
    ver_projetos="Ver projetos", inicio_nome="Início",
)


# Entidade da empresa no Brasil (sem morada de rua e sem preço: negócio de área de atendimento)
EMPRESA_ID = DOMINIO + "/br#empresa"
EMPRESA = {
    "@type": "ProfessionalService", "@id": EMPRESA_ID, "name": "Meta Designer",
    "url": DOMINIO + "/br", "logo": DOMINIO + "/assets/logo.svg", "image": DOMINIO + "/assets/br/og-br.jpg",
    "description": "Estúdio de criação de sites profissionais no Rio de Janeiro, com atendimento 100% online para empresas de todo o Brasil.",
    "telephone": "+55 21 96628-9500", "email": "mike.polettiaarte@gmail.com", "taxID": "38.284.190/0001-99",
    "address": {"@type": "PostalAddress", "addressLocality": "Rio de Janeiro", "addressRegion": "RJ", "addressCountry": "BR"},
    "areaServed": [{"@type": "Country", "name": "Brasil"}] + [
        {"@type": "City", "name": c, "containedInPlace": {"@type": "State", "name": "Rio de Janeiro"}}
        for c in ("Rio de Janeiro", "Niterói", "São Gonçalo", "Duque de Caxias", "Nova Iguaçu", "Maricá")],
    "knowsAbout": ["Criação de sites", "Landing page", "Site institucional", "SEO", "GEO (otimização para buscadores de IA)", "Google Meu Negócio"],
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": "+55 21 96628-9500",
                     "url": "https://wa.me/5521966289500", "areaServed": "BR", "availableLanguage": ["pt-BR"]},
    "sameAs": ["https://www.instagram.com/metadesigner_1/", "https://www.behance.net/metadesigner1",
               "https://www.linkedin.com/company/metadesigner",
               "https://www.sortlist.com/agency/meta-designer",
               "https://clutch.co/profile/meta-designer",
               "https://www.solutudo.com.br/empresas/rj/rio-janeiro/criacao-de-sites/meta-designer-43972234",
               "https://maps.google.com/?cid=12508889502504519487"],
}


# Portfólio no Brasil: todos os projetos, sem cidade nas etiquetas (só o tipo ou setor).
# Ordem = a do carrossel da /br (os mais fortes primeiro). A página de Portugal usa pt.PROJ, que não muda.
PROJ_BR = {
    "serena": ("Serena", "Projeto conceito · Bem-estar e nutrição", "serena"),
    "nacar": ("Nácar", "Projeto conceito · Odontologia", "nacar"),
    "nevogilde": ("Residência Nevogilde", "Projeto conceito · Imobiliário", "nevogilde"),
    "vita": ("Vita em Casa", "Saúde em domicílio", "vita-em-casa"),
    "santazita": ("Santa Zita", "Odontologia", "santa-zita"),
    "terraco": ("Terraço Nobre", "Imobiliário", "terraco-nobre"),
    "dentix": ("Dentix", "Implantes dentários", "dentix"),
    "legatus": ("Legatus", "Advocacia", "legatus"),
    "cdt": ("CDT", "Logística e mudanças", "cdt-logistica"),
    "amplify": ("Amplify", "Audiovisual", "amplify"),
    "bica": ("Dr. António Bica", "Reabilitação oral", "antonio-bica"),
    "oralplus": ("OralPlus", "Odontologia", "oralplus"),
    "funchal": ("Clínica em Casa", "Atendimento de saúde em domicílio", "clinica-domicilio-funchal"),
    "conecta": ("Conecta Viagens", "Agência de viagens", "conecta-viagens"),
    "seo": ("Agência de SEO", "Marketing digital", "agencia-seo"),
    "gaspar": ("António Gaspar", "Fisioterapia e exercício", "antonio-gaspar"),
}
MOCKUPS_BR = set(pt.MOCKUPS) | {"santa-zita", "vita-em-casa"}


def projetos(destaque=()):
    """Todos os projetos: primeiro os mais ligados à página, depois os restantes pela ordem da /br."""
    ordem = list(destaque) + [k for k in PROJ_BR if k not in destaque]
    out = []
    for k in ordem:
        nome, setor, img = PROJ_BR[k]
        alt = f"Site {esc(nome)}: {esc(setor)}"
        if img in MOCKUPS_BR:
            tag = (f'<img src="/assets/br/proj-{img}-640.webp" srcset="/assets/br/proj-{img}-640.webp 640w, /assets/br/proj-{img}.webp 1240w" '
                   f'sizes="(max-width:860px) 92vw, 480px" alt="{alt}" width="1240" height="698" loading="lazy" decoding="async">')
        else:
            tag = f'<img class="tela" src="/assets/projetos/{img}.webp" alt="{alt}" width="700" height="522" loading="lazy" decoding="async">'
        out.append(f'<figure>{tag}<figcaption><strong>{esc(nome)}</strong>{esc(setor)}</figcaption></figure>')
    return '<div class="projetos">' + "".join(out) + "</div>"


def chamada(titulo, texto):
    import moldura
    return moldura.chamada_final(titulo, texto, f'<a class="btn-wa" href="{WHATS}" target="_blank" rel="noopener">{pt.SVG_WA}Pedir orçamento pelo WhatsApp</a>',
                                 "Abre o WhatsApp direto, sem preencher nada.")


def relacionados(atual):
    links = "".join(f'<a href="{u}">{esc(n)}</a>' for u, n in PAGINAS_MENU_BR if u != atual)
    return f'<section class="bloco"><div class="cartao"><h2>Veja <em>também</em></h2><div class="relacionados">{links}<a href="/br#portfolio">Ver todos os projetos</a></div></div></section>'


def pagina(p):
    url = DOMINIO + p["caminho"]
    texto_faq = [(q, html.unescape(re.sub("<[^>]+>", "", a))) for q, a in p.get("faq", [])]
    grafo = [
        {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": p["titulo"], "description": p["descricao"],
         "inLanguage": "pt-BR", "isPartOf": {"@id": DOMINIO + "/#website"}, "about": {"@id": EMPRESA_ID},
         "dateModified": HOJE, "breadcrumb": {"@id": url + "#migalhas"}},
        EMPRESA,
        {"@type": "BreadcrumbList", "@id": url + "#migalhas", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMINIO + "/br"},
            {"@type": "ListItem", "position": 2, "name": p["migalha"], "item": url}]},
    ]
    if texto_faq:
        grafo.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in texto_faq]})
    if p["tipo"] == "servico":
        grafo.append({"@type": "Service", "@id": url + "#servico", "name": p["servico"], "serviceType": "Criação de sites",
                      "url": url, "provider": {"@id": EMPRESA_ID},
                      "areaServed": p.get("area", {"@type": "Country", "name": "Brasil"})})
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)
    if p["tipo"] == "legal":
        return pt.montar(BR, p, url, ld, "", "")
    p = dict(p, cta="Pedir orçamento pelo WhatsApp")
    return pt.montar(BR, p, url, ld, chamada(p["chamada_titulo"], p["chamada_texto"]), relacionados(p["caminho"]))


FAQ_BASE = [
    ("Vocês atendem presencialmente?", "Não. O atendimento é 100% online, por WhatsApp, videochamada e e-mail, o que deixa o processo mais rápido e sem deslocamento. O estúdio fica no Rio de Janeiro e atende empresas de todo o Brasil."),
    ("Em quanto tempo o site fica pronto?", "Um site de uma página fica no ar em 2 a 5 dias úteis depois que recebemos os conteúdos. Sites maiores dependem do tamanho e da estrutura, e o prazo fica combinado antes de começar."),
    ("Como funciona o pagamento?", "Você paga 50% para começar e os outros 50% só depois de aprovar a última etapa, com o site pronto."),
]


def cidade(caminho, nome, prep, uf, intro, contexto, bairros, proj, sigla, extra, faq_extra, titulo=None, tipo_area="City",
           descricao=None, unico=""):
    return dict(
        caminho=caminho, tipo="servico", migalha=f"Criação de sites {prep} {nome}",
        servico=f"Criação de sites {prep} {nome}",
        area={"@type": tipo_area, "name": nome, "containedInPlace": {"@type": "State", "name": uf}},
        titulo=titulo or f"Criação de Sites {prep} {nome} ({sigla}) | Meta Designer",
        descricao=descricao or f"Criação de sites {prep} {nome} para empresas: design exclusivo, rápido no celular e pronto para o Google e o ChatGPT. Orçamento grátis no WhatsApp.",
        etiqueta=f"Web design · {nome}", h1=f"Criação de sites <em>{prep} {nome}</em>",
        resumo=intro,
        corpo=sec(f"Um site feito para <em>competir {prep} {nome}</em>", contexto
                  + f"<h3>Busca local {prep} {nome}</h3><p>Integramos o site ao seu Perfil da Empresa no Google e escrevemos os textos citando a sua região de atendimento (por exemplo {bairros}), para o Google entender onde você está e a quem atende.</p>")
              + unico
              + sec(f"Para quem criamos sites <em>{prep} {nome}</em>", extra)
              + sec("Como <em>funciona</em>", "<p>Tudo online, por WhatsApp e videochamada. Você não precisa se deslocar e aprova cada etapa no seu tempo.</p>" + PROCESSO)
              + sec("O que vem <em>incluído</em>", INCLUIDO)
              + sec("Projetos <em>do portfólio</em>", "<p>Todos os nossos trabalhos. Os projetos conceito estão identificados.</p>" + projetos(proj)),
        faq=[
            (f"Quanto custa um site {prep} {nome}?", "Depende do número de páginas e das funcionalidades. Numa conversa grátis pelo WhatsApp entendemos o que a sua empresa precisa e passamos o valor exato, sem compromisso."),
        ] + ([] if unico else [
            (f"O site vai aparecer no Google {prep} {nome}?", "O site sai pronto para competir: estrutura, velocidade, textos e dados estruturados otimizados, além da integração com o Google Maps. Ninguém pode garantir a primeira posição, mas o seu site entra na disputa com a base certa."),
        ]) + list(faq_extra) + (FAQ_BASE[1:] if unico else FAQ_BASE),
        chamada_titulo=f"Sua empresa {prep} {nome}, <em>em destaque</em>.",
        chamada_texto="Conversa grátis pelo WhatsApp: dizemos o que você precisa, quanto custa e quando fica pronto.",
    )


SETORES = ('<ul class="lista-check">'
           '<li><strong><a href="/br/sites-para-dentistas">Sites para dentistas</a></strong> e clínicas odontológicas, com agendamento pelo WhatsApp e textos dentro das regras do CFO.</li>'
           '<li><strong><a href="/br/sites-para-advogados">Sites para advogados</a></strong> e escritórios, com as áreas de atuação explicadas e dentro do Provimento 205/2021 da OAB.</li>'
           '<li><strong><a href="/br/sites-para-clinicas-de-estetica">Sites para clínicas de estética</a></strong> e harmonização facial, com visual premium e uma página por procedimento.</li>'
           '<li><strong>Outros serviços locais</strong>: imobiliárias, restaurantes, arquitetos, psicólogos, academias e prestadores de serviço.</li>'
           '</ul>')


def formato(texto):
    return "<h3>Site de uma página, institucional ou landing page?</h3><p>" + texto + "</p>"


P_BR = [
    cidade("/br/criacao-de-sites-sao-paulo", "São Paulo", "em", "São Paulo",
           "A Meta Designer cria sites profissionais para empresas de São Paulo e da Grande São Paulo: design exclusivo com animações, rápido no celular e preparado para aparecer no Google e nas respostas do ChatGPT. Atendimento 100% online, com orçamento sem compromisso pelo WhatsApp.",
           "<p>São Paulo é o mercado mais disputado do país. Em quase todo segmento existem centenas de empresas brigando pela mesma busca: clínicas, escritórios, restaurantes, imobiliárias, estúdios. Quem aparece primeiro e passa mais confiança nos primeiros segundos fica com o contato.</p>"
           "<p>Por isso cada site começa pelo que o cliente procura (o serviço, o bairro, a urgência) e só depois vai para o design. O resultado é um site que impressiona e que responde de forma clara a quem pesquisa “perto de mim” no celular.</p>",
           "Pinheiros, Vila Mariana, Moema, Itaim Bibi, Santana, Tatuapé ou o ABC", ["seo", "dentix", "legatus", "terraco"],
           "SP",
           "<p>Em São Paulo atendemos principalmente empresas de serviço que dependem da busca local: consultórios e clínicas, escritórios, estúdios e prestadores de serviço da capital, do ABC, de Guarulhos, de Osasco e do interior.</p>" + SETORES
           + formato("Para a maior parte das pequenas empresas de São Paulo, um site de uma página bem feito resolve: apresenta o serviço, mostra prova e leva ao WhatsApp. Quem atende vários bairros ou oferece vários serviços ganha com páginas separadas, uma por serviço ou por região, porque cada uma responde a uma busca diferente. Na conversa inicial dizemos qual formato faz sentido para o seu caso."),
           [("A Meta Designer é uma agência de criação de sites de São Paulo?", "Não. É um estúdio do Rio de Janeiro que atende empresas de São Paulo 100% online. Você fala direto com o designer responsável pelo projeto, sem intermediários."),
            ("Vocês atendem o ABC, Guarulhos, Osasco e o interior de SP?", "Sim. Como o atendimento é online, atendemos da mesma forma a capital, a Grande São Paulo, Campinas, Santos, Ribeirão Preto e qualquer cidade do estado.")]),
    cidade("/br/criacao-de-sites-rio-de-janeiro", "Rio de Janeiro", "no", "Rio de Janeiro",
           "A Meta Designer é um estúdio do Rio de Janeiro que cria sites profissionais para empresas cariocas e de todo o estado: design exclusivo com animações, rápido no celular e pronto para o Google e para o ChatGPT. Orçamento sem compromisso pelo WhatsApp.",
           "<p>No Rio, boa parte dos clientes chega pelo celular, entre uma praia e o trabalho, procurando alguém perto e de confiança. Um site lento ou confuso perde esse cliente para o concorrente da rua de baixo.</p>"
           "<p>Somos do Rio e conhecemos a forma como o carioca pesquisa: por bairro, por indicação e cada vez mais perguntando para a inteligência artificial. O site é pensado para responder a essas três frentes.</p>",
           "Copacabana, Botafogo, Centro, Tijuca, Méier, Barra da Tijuca ou Campo Grande", ["amplify", "conecta", "terraco", "oralplus"],
           "RJ",
           "<p>No Rio atendemos empresas da capital, da Baixada, de Niterói e da Região Serrana. Temos páginas próprias para a <a href=\"/br/criacao-de-sites-barra-da-tijuca\">Barra da Tijuca</a> e para <a href=\"/br/criacao-de-sites-niteroi\">Niterói</a>.</p>" + SETORES
           + formato("No Rio, muita empresa pequena começa só com o Instagram e sente falta do site quando o cliente procura no Google e não encontra. Um site de uma página já resolve esse primeiro passo. Clínicas, escritórios e empresas com várias unidades ou serviços costumam precisar de um site institucional, com uma página para cada serviço."),
           [("A Meta Designer fica no Rio de Janeiro?", "Sim. É um estúdio do Rio de Janeiro, com CNPJ carioca. O atendimento é online, por WhatsApp e videochamada, para a capital e para todo o estado."),
            ("Vocês atendem a Zona Norte, a Zona Sul, o Centro e a Baixada?", "Sim. Atendemos empresas de qualquer bairro do Rio e também da Baixada Fluminense (Duque de Caxias, Nova Iguaçu, São João de Meriti), de Niterói, de São Gonçalo e da Região Serrana."),
            ("Minha empresa tem mais de uma unidade no Rio. Preciso de um site para cada?", "Não. O mais indicado é um único site com uma página para cada unidade, cada uma com o seu endereço, horário, mapa e WhatsApp, ligada ao Perfil da Empresa no Google daquela unidade. Assim cada bairro tem a sua página para aparecer nas buscas locais.")],
           descricao="Criação de sites no Rio de Janeiro para empresas: design exclusivo, rápido no celular e pronto para o Google e o ChatGPT. Orçamento grátis no WhatsApp.",
           unico=sec("Cada região do Rio <em>pesquisa de um jeito</em>",
                     "<p>O Rio é uma cidade de bairros. Quem procura um serviço quase sempre digita o nome do bairro junto, ou procura “perto de mim” no celular. Por isso o site precisa dizer com clareza onde você atende, e não só “Rio de Janeiro”.</p>"
                     "<ul class=\"lista-check\">"
                     "<li><strong>Zona Sul</strong> (Copacabana, Ipanema, Leblon, Botafogo, Flamengo): consultórios, clínicas, restaurantes e serviços de bairro, com muita busca feita na rua, pelo celular. O site precisa abrir rápido e mostrar o endereço e o WhatsApp logo no início.</li>"
                     "<li><strong>Centro</strong>: escritórios de advocacia, contabilidade e empresas que atendem outras empresas. Aqui pesa a credibilidade: quem são os profissionais, quais serviços, como é o primeiro contato.</li>"
                     "<li><strong>Zona Norte</strong> (Tijuca, Vila Isabel, Méier, Madureira): comércio e serviços com clientela fiel do bairro. Horário, ponto de referência e avaliações do Google fazem diferença.</li>"
                     "<li><strong>Zona Oeste</strong> (Barra, Jacarepaguá, Campo Grande): bairros grandes e espalhados, em que o cliente procura o que está mais perto. Para a Barra e arredores temos uma <a href=\"/br/criacao-de-sites-barra-da-tijuca\">página própria</a>.</li>"
                     "</ul>"
                     "<h3>O que costuma fazer diferença para empresas cariocas</h3>"
                     "<p>Endereço com ponto de referência (perto de qual estação de metrô, praça ou shopping), horário atualizado, botão de WhatsApp com a mensagem já escrita e o site ligado ao Perfil da Empresa no Google, com as mesmas informações nos dois lugares.</p>")),
    cidade("/br/criacao-de-sites-belo-horizonte", "Belo Horizonte", "em", "Minas Gerais",
           "A Meta Designer cria sites profissionais para empresas de Belo Horizonte e da região metropolitana: design exclusivo com animações, rápido no celular e preparado para aparecer no Google e no ChatGPT. Atendimento online e orçamento pelo WhatsApp.",
           "<p>Belo Horizonte tem um mercado de serviços forte e exigente, em especial saúde, advocacia, gastronomia e construção. O cliente mineiro pesquisa, compara e só depois entra em contato: o site precisa explicar bem e transmitir segurança.</p>"
           "<p>Por isso trabalhamos textos claros, prova do seu trabalho (fotos, casos, avaliações) e um caminho direto para o WhatsApp, sem formulário longo nem página confusa.</p>",
           "Savassi, Lourdes, Funcionários, Pampulha, Buritis ou Contagem e Nova Lima", ["bica", "legatus", "oralplus", "serena"],
           "MG",
           "<p>Em Belo Horizonte atendemos empresas da capital e da região metropolitana, como Contagem, Betim e Nova Lima, sempre online.</p>" + SETORES
           + formato("Em BH o cliente costuma comparar duas ou três opções antes de chamar. Um site de uma página funciona para quem tem um serviço principal. Quem tem várias especialidades, como clínicas e escritórios, ganha com um site institucional em que cada serviço tem a sua página, com perguntas frequentes e prova do trabalho."),
           [("A Meta Designer é uma empresa de Belo Horizonte?", "Não. É um estúdio do Rio de Janeiro que atende empresas de Belo Horizonte 100% online, por WhatsApp e videochamada."),
            ("Vocês atendem Contagem, Betim e Nova Lima?", "Sim. Atendemos toda a região metropolitana de Belo Horizonte e as outras cidades de Minas Gerais da mesma forma.")]),
    cidade("/br/criacao-de-sites-barra-da-tijuca", "Barra da Tijuca", "na", "Rio de Janeiro",
           "A Meta Designer cria sites profissionais para empresas da Barra da Tijuca, de Jacarepaguá e de toda a Zona Oeste: design exclusivo com animações, rápido no celular e pronto para o Google e para o ChatGPT. Estúdio do Rio de Janeiro, com orçamento sem compromisso pelo WhatsApp.",
           "<p>A Barra concentra clínicas, consultórios, escritórios e lojas em centros empresariais e shoppings ao longo da Avenida das Américas. Quem mora na região resolve quase tudo por perto e procura no celular: “dentista na Barra”, “advogado em Jacarepaguá”, “clínica de estética perto de mim”.</p>"
           "<p>Para aparecer nessas buscas, o site precisa dizer com clareza o que você faz e onde atende, abrir rápido e levar ao WhatsApp em um toque. É isso que entregamos.</p>",
           "Jardim Oceânico, Península, Barra Olímpica, Vargem Grande ou Jacarepaguá", ["dentix", "legatus", "serena", "terraco"],
           "RJ",
           "<p>Na Barra da Tijuca e em Jacarepaguá atendemos principalmente profissionais liberais e empresas de serviço. Para o restante da cidade, veja a página de <a href=\"/br/criacao-de-sites-rio-de-janeiro\">criação de sites no Rio de Janeiro</a>.</p>" + SETORES
           + formato("Consultórios e profissionais que atendem em um único endereço na Barra costumam resolver com um site de uma página. Clínicas com várias especialidades e empresas com unidades na Barra e em Jacarepaguá ganham com uma página por serviço ou por unidade, cada uma com o seu endereço e o seu mapa."),
           [("Vocês atendem Jacarepaguá e o resto da Zona Oeste?", "Sim. Atendemos a Barra da Tijuca, a Barra Olímpica, Jacarepaguá, Vargem Grande, Vargem Pequena e toda a Zona Oeste do Rio, sempre online. E, como o atendimento é online, atendemos empresas de todo o Brasil."),
            ("Atendo em um centro empresarial na Barra. O que o site precisa mostrar?", "O nome do edifício ou do centro médico, o bloco e a sala, como chegar e onde estacionar, o horário e o mapa. Essas informações precisam ser iguais no site e no Perfil da Empresa no Google, para o cliente não se perder e para o Google confiar no endereço."),
            ("Atendo na Barra e em Jacarepaguá. Preciso de duas páginas?", "Se são dois endereços, sim: uma página para cada unidade, com o seu mapa e o seu horário, dentro do mesmo site. Se é um endereço só e você atende clientes dos dois bairros, uma página bem escrita, que cite os dois, costuma bastar.")],
           titulo="Criação de Sites na Barra da Tijuca (RJ) | Meta Designer", tipo_area="Place",
           descricao="Criação de sites na Barra da Tijuca, em Jacarepaguá e na Zona Oeste do Rio: design exclusivo, rápido no celular e pronto para o Google. Orçamento no WhatsApp.",
           unico=sec("Barra, Jacarepaguá e Vargens: <em>o que muda no site</em>",
                     "<p>A região é grande e o cliente raramente atravessa a Barra inteira por um serviço que encontra mais perto. Por isso o site precisa deixar claro em qual ponto você está e quais bairros atende.</p>"
                     "<ul class=\"lista-check\">"
                     "<li><strong>Jardim Oceânico e Península</strong>: consultórios, clínicas e serviços para quem mora ali perto. Destaque o endereço e o acesso, inclusive pelo metrô.</li>"
                     "<li><strong>Avenida das Américas e Barra Olímpica</strong>: centros empresariais, centros médicos e shoppings. O site precisa indicar o edifício, o bloco e a sala, e como chegar.</li>"
                     "<li><strong>Vargem Grande e Vargem Pequena</strong>: serviços de bairro, academias, escolas e prestadores que atendem em casa ou no condomínio. Aqui funciona bem listar as regiões atendidas e deixar o WhatsApp em destaque.</li>"
                     "<li><strong>Jacarepaguá</strong> (Freguesia, Taquara, Pechincha): comércio e clínicas de bairro, com cliente que pesquisa pelo nome do sub-bairro.</li>"
                     "</ul>"
                     "<h3>Imobiliárias e corretores da região</h3>"
                     "<p>Para quem trabalha com imóveis na Barra e na Zona Oeste, o site pode ter uma página por lançamento ou por empreendimento, com fotos, planta e contato direto pelo WhatsApp, em vez de mandar o cliente para um portal onde estão também os concorrentes.</p>")),
    cidade("/br/criacao-de-sites-niteroi", "Niterói", "em", "Rio de Janeiro",
           "A Meta Designer cria sites profissionais para empresas de Niterói, São Gonçalo e Maricá: design exclusivo com animações, rápido no celular e pronto para o Google e para o ChatGPT. Estúdio do Rio de Janeiro, com orçamento sem compromisso pelo WhatsApp.",
           "<p>Niterói tem um mercado de serviços forte, com muita clínica, consultório e escritório em Icaraí e no Centro, e uma clientela que compara antes de escolher. Quem procura “dentista em Icaraí” ou “advogado em Niterói” decide pelos primeiros resultados e pela confiança que o site passa.</p>"
           "<p>Um site claro, rápido e com o WhatsApp à vista faz a sua empresa entrar nessa comparação, em vez de perder o cliente para quem aparece do outro lado da ponte.</p>",
           "Icaraí, Centro, Santa Rosa, São Francisco, Região Oceânica, São Gonçalo ou Maricá", ["oralplus", "legatus", "amplify", "conecta"],
           "RJ",
           "<p>Em Niterói atendemos empresas da cidade e também de São Gonçalo, Maricá e Itaboraí. Para a capital, veja a página de <a href=\"/br/criacao-de-sites-rio-de-janeiro\">criação de sites no Rio de Janeiro</a>.</p>" + SETORES
           + formato("Para um profissional que atende em Icaraí ou no Centro, um site de uma página costuma ser suficiente. Quem atende em Niterói e em São Gonçalo, ou tem vários serviços, ganha com páginas separadas, porque cada uma responde a uma busca diferente."),
           [("Vocês atendem São Gonçalo, Maricá e Itaboraí?", "Sim. Atendemos Niterói, São Gonçalo, Maricá, Itaboraí e toda a região, sempre online. A Meta Designer é um estúdio do Rio de Janeiro, e com o atendimento por WhatsApp e videochamada a distância não muda nada no processo."),
            ("Meu cliente é de Niterói, mas o Google mostra empresas do Rio. Dá para mudar isso?", "Dá para melhorar as suas chances. O site passa a dizer com clareza que você atende em Niterói e em quais bairros, e fica ligado ao seu Perfil da Empresa no Google com as mesmas informações. Ninguém pode garantir posição, mas sem esses sinais o Google tende a mostrar quem está do outro lado da ponte."),
            ("Atendo em Icaraí e na Região Oceânica. Preciso de duas páginas?", "Se você tem dois endereços, sim: uma página para cada um, com mapa e horário, dentro do mesmo site. Se atende em um endereço só e recebe clientes das duas regiões, uma página que cite as duas costuma bastar.")],
           descricao="Criação de sites em Niterói, São Gonçalo e Maricá: design exclusivo, rápido no celular e pronto para o Google. Orçamento grátis no WhatsApp.",
           unico=sec("Niterói não é <em>“o Rio do outro lado”</em>",
                     "<p>Quem mora em Niterói procura serviço em Niterói. Se o seu site só diz “RJ”, o Google pode preferir mostrar empresas da capital. A página precisa citar a cidade e os bairros onde você atende, do jeito que o cliente digita.</p>"
                     "<ul class=\"lista-check\">"
                     "<li><strong>Icaraí e Santa Rosa</strong>: muitos consultórios, clínicas, estúdios e comércio de rua. O cliente compara pelo celular; endereço, horário e WhatsApp precisam estar à vista.</li>"
                     "<li><strong>Centro</strong>: escritórios de advocacia e contabilidade e serviços para quem trabalha ou chega pelas barcas. O site precisa passar seriedade e explicar bem cada serviço.</li>"
                     "<li><strong>São Francisco, Charitas e Jurujuba</strong>: serviços de bairro e gastronomia, com cliente que procura pelo nome do lugar.</li>"
                     "<li><strong>Região Oceânica</strong> (Piratininga, Camboinhas, Itaipu): prestadores que atendem em casa e no condomínio, academias e escolas. Vale listar as regiões atendidas.</li>"
                     "</ul>"
                     "<h3>São Gonçalo e Maricá</h3>"
                     "<p>Se você atende também São Gonçalo ou Maricá, vale dizer isso no site com todas as letras. São buscas diferentes, e uma seção ou página para cada cidade ajuda o Google a entender a sua área de atendimento.</p>")),
    dict(
        caminho="/br/sites-para-dentistas", tipo="servico", migalha="Sites para dentistas",
        servico="Criação de sites para dentistas e clínicas odontológicas",
        titulo="Site para Dentistas e Clínicas Odontológicas | Meta Designer",
        descricao="Sites para dentistas e clínicas odontológicas: tratamentos bem explicados, agendamento pelo WhatsApp e textos dentro das regras do CFO.",
        etiqueta="Odontologia", h1="Sites para <em>dentistas</em>",
        resumo="Criamos sites para dentistas e clínicas odontológicas que transmitem confiança, explicam cada tratamento e levam o paciente direto para o agendamento pelo WhatsApp. Prontos para o Google, para o ChatGPT e dentro das regras de publicidade do CFO.",
        corpo=sec("O que um bom site de <em>odontologia</em> precisa ter",
                  "<ul class=\"lista-check\">"
                  "<li><strong>Uma página por tratamento</strong> (implantes, lentes, ortodontia, clareamento), que responde às buscas e às perguntas feitas à IA.</li>"
                  "<li><strong>Agendamento em um toque</strong> pelo WhatsApp, à vista em todas as seções.</li>"
                  "<li><strong>Equipe com CRO</strong>, estrutura da clínica e convênios aceitos.</li>"
                  "<li><strong>Localização e horários</strong> integrados ao Google Maps.</li>"
                  "<li><strong>Textos dentro das regras do CFO</strong>: sem promessa de resultado e com responsável técnico identificado.</li>"
                  "</ul>")
              + sec("Projetos <em>do portfólio</em>", "<p>Primeiro os de odontologia. O Nácar é um projeto conceito.</p>" + projetos(["dentix", "oralplus", "santazita", "nacar", "bica"]))
              + sec("Como <em>funciona</em>", PROCESSO)
              + sec("O que vem <em>incluído</em>", INCLUIDO),
        faq=[
            ("Quanto custa um site para dentista?", "Depende do número de páginas e de tratamentos. Numa conversa grátis pelo WhatsApp passamos o valor exato, sem compromisso."),
            ("O site segue as regras de publicidade do CFO?", "Sim. Os textos não prometem resultados, mostram o responsável técnico com CRO e evitam o que o Código de Ética Odontológica não permite. A revisão final do conteúdo clínico é sempre do dentista."),
            ("Posso mostrar fotos de antes e depois?", "As regras do CFO sobre antes e depois são restritas. Avaliamos o seu caso e sugerimos alternativas, como fotos da clínica, da equipe e explicações dos tratamentos."),
        ] + FAQ_BASE,
        chamada_titulo="Mais pacientes <em>chegando pelo Google</em>.",
        chamada_texto="Conversa grátis pelo WhatsApp, sem compromisso.",
    ),
    dict(
        caminho="/br/sites-para-advogados", tipo="servico", migalha="Sites para advogados",
        servico="Criação de sites para advogados e escritórios de advocacia",
        titulo="Site para Advogado e Escritório de Advocacia | Meta Designer",
        descricao="Sites para advogados e escritórios de advocacia: áreas de atuação bem explicadas, contato pelo WhatsApp e textos dentro das regras da OAB.",
        etiqueta="Advocacia", h1="Sites para <em>advogados</em>",
        resumo="Criamos sites para advogados e escritórios que passam autoridade, explicam cada área de atuação em linguagem clara e facilitam o primeiro contato pelo WhatsApp, respeitando as regras de publicidade da OAB.",
        corpo=sec("Autoridade <em>sem exagero</em>",
                  "<p>Quem procura um advogado está, quase sempre, preocupado. Um site sério, rápido e fácil de entender é o primeiro sinal de que vale a pena conversar com você.</p>"
                  "<ul class=\"lista-check\">"
                  "<li><strong>Uma página por área de atuação</strong> (trabalhista, família, previdenciário, empresarial), escrita para quem não é da área.</li>"
                  "<li><strong>Perfil dos advogados</strong> com número da OAB e formação.</li>"
                  "<li><strong>Artigos e perguntas frequentes</strong>, que respondem às buscas e às perguntas feitas ao ChatGPT.</li>"
                  "<li><strong>Contato discreto</strong> pelo WhatsApp ou formulário.</li>"
                  "<li><strong>Dentro do Provimento 205/2021 da OAB</strong>: publicidade informativa, sem captação indevida nem promessa de resultado.</li>"
                  "</ul>")
              + sec("Projetos <em>do portfólio</em>", projetos(["legatus", "seo", "terraco", "amplify"]))
              + sec("Como <em>funciona</em>", PROCESSO)
              + sec("O que vem <em>incluído</em>", INCLUIDO),
        faq=[
            ("Quanto custa um site para escritório de advocacia?", "Depende do número de páginas e de áreas de atuação. Numa conversa grátis pelo WhatsApp passamos o valor exato, sem compromisso."),
            ("O site respeita as regras da OAB?", "Sim. Seguimos o Provimento 205/2021: conteúdo informativo, sem promessa de resultado, sem menção a valores e sem captação indevida de clientela. A revisão final é sempre do advogado responsável."),
            ("Vale a pena ter um blog jurídico?", "Sim. Artigos que respondem dúvidas comuns são uma das melhores formas de aparecer no Google e de ser citado pelas ferramentas de IA."),
        ] + FAQ_BASE,
        chamada_titulo="Mais consultas <em>a partir do Google</em>.",
        chamada_texto="Conversa grátis pelo WhatsApp, sem compromisso.",
    ),
    dict(
        caminho="/br/sites-para-clinicas-de-estetica", tipo="servico", migalha="Sites para clínicas de estética",
        servico="Criação de sites para clínicas de estética e harmonização",
        titulo="Site para Clínica de Estética e Harmonização | Meta Designer",
        descricao="Sites para clínicas de estética e harmonização facial: visual premium, uma página por procedimento e agendamento pelo WhatsApp.",
        etiqueta="Estética", h1="Sites para <em>clínicas de estética</em>",
        resumo="Criamos sites para clínicas de estética, harmonização facial e biomedicina com visual à altura do seu atendimento: procedimentos bem explicados, galeria do espaço e agendamento direto pelo WhatsApp.",
        corpo=sec("Um site <em>tão cuidado quanto a sua clínica</em>",
                  "<p>Na estética, a primeira impressão decide. O paciente compara o Instagram, o site e as avaliações antes de chamar. Um site com cara de modelo pronto passa a mensagem errada.</p>"
                  "<ul class=\"lista-check\">"
                  "<li><strong>Visual premium com animações</strong>, alinhado à identidade da clínica.</li>"
                  "<li><strong>Uma página por procedimento</strong>, com indicações, cuidados e perguntas frequentes.</li>"
                  "<li><strong>Agendamento pelo WhatsApp</strong> em um toque.</li>"
                  "<li><strong>Integração com o Instagram</strong> e com o Google Maps.</li>"
                  "<li><strong>Responsável técnico identificado</strong> e textos sem promessa de resultado, como pedem os conselhos profissionais.</li>"
                  "</ul>")
              + sec("Sites para <em>harmonização facial</em>",
                    "<p>Quem procura harmonização facial pesquisa muito antes de agendar: quer saber quem faz o procedimento, qual é a formação, como é a avaliação e quais são os cuidados. Um site para harmonização facial precisa responder a isso com calma e sem promessa de resultado.</p>"
                    "<ul class=\"lista-check\">"
                    "<li><strong>Uma página para cada procedimento</strong>, como toxina botulínica, preenchimento e bioestimuladores, com indicações, cuidados e perguntas frequentes.</li>"
                    "<li><strong>Perfil do profissional</strong> com formação, registro no conselho e responsável técnico.</li>"
                    "<li><strong>Avaliação agendada pelo WhatsApp</strong>, com a mensagem já escrita para o paciente só enviar.</li>"
                    "<li><strong>Fotos do espaço e da equipe</strong>, que passam confiança sem depender de antes e depois.</li>"
                    "</ul>")
              + sec("Projetos <em>do portfólio</em>", "<p>A Serena é um projeto conceito.</p>" + projetos(["serena", "nacar", "vita", "oralplus"]))
              + sec("Como <em>funciona</em>", PROCESSO)
              + sec("O que vem <em>incluído</em>", INCLUIDO),
        faq=[
            ("Quanto custa um site para clínica de estética?", "Depende do número de páginas e de procedimentos. Numa conversa grátis pelo WhatsApp passamos o valor exato, sem compromisso."),
            ("Vocês fazem site para profissional de harmonização facial?", "Sim. Fazemos sites para clínicas e para profissionais que atendem sozinhos, com uma página por procedimento, perfil profissional e agendamento da avaliação pelo WhatsApp."),
            ("Já tenho Instagram. Preciso de site?", "Sim. O Instagram não aparece bem no Google nem nas respostas do ChatGPT, e você não controla o algoritmo. O site é o lugar onde o paciente confirma a confiança e agenda."),
            ("O site segue as regras dos conselhos (CFM, CFBM, CFO)?", "Os textos evitam promessa de resultado e identificam o responsável técnico. A revisão final do conteúdo é sempre da clínica."),
        ] + FAQ_BASE,
        chamada_titulo="Mais agendamentos <em>a partir do Google</em>.",
        chamada_texto="Conversa grátis pelo WhatsApp, sem compromisso.",
    ),
]

PRIVACIDADE = """
<h1>Política de Privacidade</h1>
<p class="nota">Última atualização: 19 de novembro de 2026. Versão-base, a ser revisada por um advogado antes da versão definitiva.</p>
<h2>1. Quem é o controlador dos seus dados</h2>
<p>Agência de Publicidade e Marketing Digital Meta Design Ltda. (Meta Designer), CNPJ 38.284.190/0001-99, Rio de Janeiro, RJ. Para qualquer questão sobre dados pessoais, fale com a gente pelo e-mail <a href="mailto:mike.polettiaarte@gmail.com">mike.polettiaarte@gmail.com</a>.</p>
<h2>2. Quais dados coletamos</h2>
<ul><li>Dados que você envia pelo formulário: nome, WhatsApp, ramo da empresa e se já tem site.</li>
<li>Dados que você envia pelo WhatsApp ou por e-mail, quando fala com a gente por esses canais.</li>
<li>Dados de navegação, apenas se você aceitar cookies de estatística ou de marketing (veja o item 7).</li></ul>
<h2>3. Para que usamos os dados</h2>
<ul><li>Responder ao seu pedido de contato e de orçamento.</li>
<li>Preparar e enviar propostas e, se você contratar, prestar o serviço e emitir os documentos fiscais.</li>
<li>Melhorar o site e medir nossos anúncios, com base em estatísticas, se você autorizar.</li></ul>
<h2>4. Bases legais (LGPD)</h2>
<p>Tratamos os dados com base no seu consentimento (formulário e cookies não essenciais), na execução de procedimentos preliminares a um contrato que você pediu (orçamento e proposta) e no cumprimento de obrigação legal ou regulatória (documentos fiscais), conforme o artigo 7º da Lei Geral de Proteção de Dados (Lei nº 13.709/2018).</p>
<h2>5. Com quem compartilhamos</h2>
<p>Não vendemos dados. Usamos fornecedores que tratam dados em nosso nome: o serviço de envio do formulário (FormSubmit ou Web3Forms), o e-mail, o WhatsApp, a hospedagem do site (Cloudflare) e, com o seu consentimento, o Google Analytics, o Google Ads e o Meta Pixel. Alguns desses fornecedores podem tratar dados fora do Brasil, com as garantias previstas nos artigos 33 e seguintes da LGPD.</p>
<h2>6. Por quanto tempo guardamos</h2>
<ul><li>Pedidos de contato que não viram contrato: até 12 meses.</li>
<li>Dados de clientes: durante a relação comercial e pelo prazo exigido pela legislação fiscal.</li></ul>
<h2 id="cookies">7. Cookies</h2>
<p>Usamos cookies e armazenamento local essenciais para o site funcionar e para guardar a sua escolha sobre cookies. Cookies de estatística (Google Analytics) e de marketing (Google Ads e Meta Pixel, do Facebook e do Instagram, para medir se nossos anúncios trazem contatos) só são ativados se você clicar em "Aceitar" ou escolher em "Personalizar".</p>
<p>Com o consentimento de marketing, nosso servidor também envia à Meta os mesmos eventos (visita, contato pelo WhatsApp e envio do formulário), com o endereço IP, o navegador e o identificador do cookie da Meta, para medir os anúncios com precisão. Nosso servidor não envia o seu nome nem o seu número. O Pixel da Meta pode usar a correspondência avançada automática, que envia à Meta, de forma criptografada (hash), dados de contato preenchidos no site para associar o evento a uma conta da Meta.</p>
<p>Você pode mudar a sua escolha a qualquer momento no link "Preferências de cookies", no rodapé da <a href="/br">página inicial</a>.</p>
<h2>8. Seus direitos</h2>
<p>Pelo e-mail acima, você pode pedir a confirmação do tratamento, o acesso, a correção, a anonimização, o bloqueio ou a eliminação dos seus dados, a portabilidade, informações sobre o compartilhamento e a revogação do consentimento, conforme o artigo 18 da LGPD. Você também pode apresentar reclamação à Autoridade Nacional de Proteção de Dados (<a href="https://www.gov.br/anpd" target="_blank" rel="noopener">ANPD</a>).</p>
<h2>9. Segurança</h2>
<p>O site usa conexão criptografada (HTTPS) e adotamos medidas razoáveis para proteger os dados contra acesso não autorizado.</p>
<h2>10. Alterações</h2>
<p>Podemos atualizar esta política. A versão em vigor é sempre a publicada nesta página.</p>
"""

TERMOS = """
<h1>Termos de Uso</h1>
<p class="nota">Última atualização: 19 de novembro de 2026. Versão-base, a ser revisada por um advogado antes da versão definitiva.</p>
<h2>1. Identificação</h2>
<p>Este site pertence à Agência de Publicidade e Marketing Digital Meta Design Ltda. (Meta Designer), CNPJ 38.284.190/0001-99, Rio de Janeiro, RJ. Contato: <a href="mailto:mike.polettiaarte@gmail.com">mike.polettiaarte@gmail.com</a>.</p>
<h2>2. Objeto</h2>
<p>Estes termos regulam o uso do site e o pedido de orçamentos para criação de sites. A contratação de um serviço é sempre formalizada por proposta escrita, com escopo, valor, prazos e condições de pagamento.</p>
<h2>3. Valores e pagamento</h2>
<p>O site não divulga preços: o valor depende do tamanho e da estrutura de cada projeto e é apresentado na proposta. O pagamento é feito em duas partes: 50% na aprovação da proposta, para iniciar o projeto, e 50% após a aprovação da última etapa pelo cliente, antes da publicação final.</p>
<h2>4. Prazos</h2>
<p>Os prazos indicados (por exemplo, 2 a 5 dias úteis para um site de uma página) contam a partir do recebimento de todos os conteúdos e da aprovação da proposta, e podem variar conforme a complexidade do projeto.</p>
<h2>5. Resultados nos buscadores</h2>
<p>Preparamos os sites para competir nas buscas do Google e nos buscadores de IA. Não garantimos posições específicas, porque elas dependem de fatores fora do nosso controle.</p>
<h2>6. Propriedade intelectual</h2>
<p>O conteúdo deste site (textos, imagens, logotipo e código) pertence à Meta Designer ou aos respectivos titulares. As imagens de projetos são exibidas como portfólio. A titularidade dos sites desenvolvidos para clientes é definida na proposta.</p>
<h2>7. Responsabilidade</h2>
<p>Fazemos o possível para manter o site disponível e as informações corretas, mas não garantimos que estejam sempre livres de erros ou interrupções.</p>
<h2>8. Direitos do consumidor e foro</h2>
<p>Se você for consumidor, valem os direitos previstos no Código de Defesa do Consumidor. Em caso de reclamação, fale primeiro com a gente pelo e-mail acima: buscamos sempre uma solução amigável. Fica eleito o foro da comarca do Rio de Janeiro/RJ, ressalvado o foro do domicílio do consumidor.</p>
<h2>9. Alterações</h2>
<p>Podemos atualizar estes termos. A versão em vigor é sempre a publicada nesta página.</p>
"""

P_LEGAL = [
    dict(caminho="/br/privacidade", tipo="legal", migalha="Política de Privacidade", titulo="Política de Privacidade | Meta Designer Brasil",
         descricao="Como a Meta Designer trata os dados pessoais de quem visita o site e pede orçamento no Brasil, conforme a LGPD.", corpo=PRIVACIDADE),
    dict(caminho="/br/termos", tipo="legal", migalha="Termos de Uso", titulo="Termos de Uso | Meta Designer Brasil",
         descricao="Termos de uso do site e condições gerais para orçamentos de criação de sites no Brasil.", corpo=TERMOS),
]


P404 = dict(caminho="/404", tipo="404", migalha="Página não encontrada", titulo="Página não encontrada | Meta Designer",
            descricao="O endereço que você procurou não existe ou mudou de lugar.", robots="noindex, follow",
            corpo='<p class="etiqueta">Erro 404</p><h1>Esta página <em>saiu da rota.</em></h1>'
                  '<p class="resumo">O endereço que você procurou não existe ou mudou de lugar. A meta continua no mesmo lugar.</p>'
                  '<div class="botoes"><a class="btn-wa" href="/">Ir para a página principal</a>'
                  '<a class="btn-borda" href="/pt" hreflang="pt-PT" lang="pt-PT">Portugal</a>'
                  '<a class="btn-borda" href="/en" hreflang="en" lang="en">English</a></div>')


def main():
    import moldura
    for p in P_BR + P_LEGAL:
        destino = SITE / (moldura.caminho(p["caminho"], "br").strip("/") + ".html")
        destino.write_text(pagina(p), encoding="utf-8")
        print("ok", destino.relative_to(SITE))
    (SITE / "404.html").write_text(pt.montar(BR, P404, DOMINIO + "/404", "{}", "", ""), encoding="utf-8")
    print("ok 404.html")


if __name__ == "__main__":
    main()
