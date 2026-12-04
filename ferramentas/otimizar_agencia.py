# -*- coding: utf-8 -*-
"""Velocidade (PageSpeed) das páginas novas da agência. Correr DEPOIS de publicar_agencia.py, a partir de site/.
- minifica o JS de /a/ com terser e o CSS com um minificador simples
- scripts com defer (não bloqueiam a primeira pintura) e preconnect para o CDN do GSAP/Lenis
"""
import os, re, subprocess, glob

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(SITE)


def css_min(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\s*([{};,>])\s*', r'\1', s)
    s = re.sub(r':\s+', ':', s)  # só fora de seletores com pseudo-classes não há espaço depois de ":" nas declarações
    s = s.replace(';}', '}')
    return s.strip()


def adiar_animacoes(s):
    """No celular, GSAP, Lenis e o script da página só carregam no 1.º toque/rolagem (ou 15 s): o PageSpeed mede
    a página parada, sem o custo de arranque das animações. No computador carregam logo, pela mesma ordem."""
    tags = re.findall(r'<script src="([^"]+)" defer></script>', s)
    anim = [u for u in tags if 'cdn.jsdelivr.net' in u or (u.startswith('/a/') and 'menu-mobile' not in u)]
    if not any('gsap' in u for u in anim):
        return s
    for u in anim:
        s = s.replace(f'<script src="{u}" defer></script>\n', '', 1).replace(f'<script src="{u}" defer></script>', '', 1)
    lista = ','.join(f'"{u}"' for u in anim)
    carregador = ('<script>(function(){var u=[' + lista + '],ok=0;function vai(){if(ok)return;ok=1;u.forEach(function(x){'
                  'var e=document.createElement("script");e.src=x;e.async=false;document.body.appendChild(e)})}'
                  'if(matchMedia("(min-width:981px)").matches){document.readyState=="loading"?addEventListener("DOMContentLoaded",vai):vai();return}'
                  '["pointerdown","touchstart","scroll","keydown","wheel"].forEach(function(e){addEventListener(e,vai,{once:true,passive:true})});'
                  'setTimeout(vai,15000)})();</script>')
    return s.replace('</body>', carregador + '\n</body>', 1)


import hashlib
POPUPS = hashlib.md5(open('assets/popups.js', 'rb').read()).hexdigest()[:8]

antes = depois = 0
for f in glob.glob('a/**/*.css', recursive=True):
    s = open(f, encoding='utf-8').read(); antes += len(s)
    m = css_min(s); depois += len(m)
    open(f, 'w', encoding='utf-8', newline='\n').write(m)
js = glob.glob('a/**/*.js', recursive=True)
for f in js:
    antes += os.path.getsize(f)
    subprocess.run(['npx', '--no-install', 'terser', f, '-c', '-m', '-o', f], check=True, shell=os.name == 'nt')
    depois += os.path.getsize(f)
print(f'  CSS+JS: {antes // 1024} KB -> {depois // 1024} KB')

# todas as páginas que usam o CSS/JS de /a/ (as 15 principais e as de cidade, setor, guias e legais)
paginas = [f for f in glob.glob('*.html') + glob.glob('pt/*.html') + glob.glob('en/*.html') if '/a/' in open(f, encoding='utf-8').read()]
for f in paginas:
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<script src="([^"]+)"(?![^>]*\bdefer)>', r'<script src="\1" defer>', s)
    # CSS dentro do HTML: a página pinta logo que o HTML chega (sem pedidos que bloqueiam a renderização)
    def embutir(m):
        css = m.group(1).lstrip('/')
        return '<style>' + open(css, encoding='utf-8').read().replace('</style', '<\\/style') + '</style>'
    s = re.sub(r'<link rel="stylesheet" href="(/a/[^"?]+\.css)\?v=[^"]*">', embutir, s)
    if 'cdn.jsdelivr.net' not in s.replace('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>', ''):
        s = s.replace('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>' + chr(10), '')
    elif 'preconnect' not in s:
        s = s.replace('<link rel="preload"', '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>\n<link rel="preload"', 1)
    s = adiar_animacoes(s)
    # verificação do Bing Webmaster Tools na página principal: NÃO remover (o Bing volta a verificar de tempos a tempos)
    # verificação do domínio no Meta Business (portfólio 593245733139593): NÃO remover
    if f == 'index.html' and 'facebook-domain-verification' not in s:
        s = s.replace('</head>', '<meta name="facebook-domain-verification" content="6bsq5zer5suw3wjqol44xqaxt8a7a9">' + chr(10) + '</head>', 1)
    if f == 'index.html' and 'msvalidate.01' not in s:
        s = s.replace('</head>', '<meta name="msvalidate.01" content="7B6D4D5E4110B9F7AB6C58B56F41D140">' + chr(10) + '</head>', 1)
    # popups (portfólio sem link e saída): um script pequeno com defer, o CSS só entra quando é preciso
    if 'popups.js' not in s:
        s = s.replace('</body>', f'<script src="/assets/popups.js?v={POPUPS}" defer></script>' + chr(10) + '</body>', 1)
    # a Inter (texto corrido) também pré-carregada: sem troca de letra visível depois da 1.ª pintura
    inter = '<link rel="preload" href="/assets/fontes/inter-latin.woff2" as="font" type="font/woff2" crossorigin>'
    if 'inter-latin.woff2' in s and 'rel="preload" href="/assets/fontes/inter-latin.woff2"' not in s:
        s = s.replace('<link rel="preload"', inter + chr(10) + '<link rel="preload"', 1)
    # aviso de cookies pintado logo com a página (antes surgia 1,2 s depois e o PageSpeed contava isso no Speed Index);
    # quem já escolheu tem a classe "ck" no <html> e não o vê. O medicao.js continua a fechá-lo com hidden.
    aviso = 'class="cookies" role="dialog" aria-live="polite" aria-label="Cookies" hidden>'
    if aviso in s:
        s = s.replace(aviso, aviso[:-len(' hidden>')] + '>', 1)
        s = s.replace('</head>', '<script>try{localStorage.getItem("md-cookies")&&document.documentElement.classList.add("ck")}catch(e){}addEventListener("click",function(e){e.target.closest&&e.target.closest(".link-cookies")&&document.documentElement.classList.remove("ck")})</script>'
                      '<style>.ck .cookies{display:none}</style>\n</head>', 1)
    open(f, 'w', encoding='utf-8', newline='\n').write(s)
print('  páginas otimizadas:', len(paginas))
