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

paginas = ['br.html', 'pt.html', 'en.html'] + [f for v in ('br', 'pt', 'en') for f in glob.glob(f'{v}/*.html')
                                               if re.search(r'/(sites|trafego-pago|automacoes|bater-a-meta|websites|paid-ads|automation|hit-the-target)\.html$', f.replace(os.sep, '/'))]
for f in paginas:
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<script src="([^"]+)"(?![^>]*\bdefer)>', r'<script src="\1" defer>', s)
    if 'preconnect' not in s:
        s = s.replace('<link rel="preload"', '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>\n<link rel="preload"', 1)
    open(f, 'w', encoding='utf-8', newline='\n').write(s)
print('  páginas otimizadas:', len(paginas))
