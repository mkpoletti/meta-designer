/* Meta Designer · dois popups com imagem na lateral (sem bibliotecas; o CSS vem daqui, só quando é preciso).
   1) Portfólio: projetos sem site publicado abrem um convite para o portfólio completo no Behance.
   2) Saída: quando a pessoa vai sair (rato para fora da janela no computador; subida rápida no celular),
      convite para a oferta, com a mensagem "Quero saber mais da oferta" no WhatsApp. Uma vez por visita. */
(() => {
  const lang = (document.documentElement.lang || 'pt-BR').toLowerCase();
  const L = lang.startsWith('en') ? 'en' : lang === 'pt-pt' ? 'pt' : 'br';
  const T = {
    br: {
      pfTag: 'Portfólio', pfTit: 'Gostou deste projeto? <em>Tem muito mais.</em>',
      pfTxt: 'Este e outros sites que criamos estão no nosso portfólio completo, com os detalhes de cada projeto. Dê uma olhada e surpreenda-se.',
      pfBtn: 'Ver portfólio completo', pfZap: 'Quero um site assim', pfMsg: n => `Olá! Vi o projeto ${n} no site e quero um site assim.`,
      exTag: 'Espere um pouco', exTit: 'Não vá embora antes de se surpreender com <em>a oferta que temos para você.</em>',
      exTxt: 'É rápido: chame a gente no WhatsApp e descubra a condição especial para quem chegou pelo site.',
      exBtn: 'Quero saber da oferta', exMsg: 'Olá! Quero saber mais da oferta.', exNao: 'Agora não', fechar: 'Fechar',
      exAlt: 'Site da Protel no celular, criado pela Meta Designer'
    },
    pt: {
      pfTag: 'Portfólio', pfTit: 'Gostaste deste projeto? <em>Há muito mais.</em>',
      pfTxt: 'Este e outros sites que criámos estão no nosso portfólio completo, com os detalhes de cada projeto. Espreita e surpreende-te.',
      pfBtn: 'Ver portfólio completo', pfZap: 'Quero um site assim', pfMsg: n => `Olá! Vi o projeto ${n} no site e quero um site assim.`,
      exTag: 'Espera um pouco', exTit: 'Não vás embora antes de te surpreenderes com <em>a oferta que temos para ti.</em>',
      exTxt: 'É rápido: fala connosco no WhatsApp e descobre a condição especial para quem chegou pelo site.',
      exBtn: 'Quero saber da oferta', exMsg: 'Olá! Quero saber mais da oferta.', exNao: 'Agora não', fechar: 'Fechar',
      exAlt: 'Site da Protel no telemóvel, criado pela Meta Designer'
    },
    en: {
      pfTag: 'Portfolio', pfTit: 'Like this project? <em>There’s much more.</em>',
      pfTxt: 'This and other websites we’ve built are in our full portfolio, with the details of each project. Take a look and be surprised.',
      pfBtn: 'See the full portfolio', pfZap: 'I want a site like this', pfMsg: n => `Hi! I saw the ${n} project on your site and I want a website like it.`,
      exTag: 'Wait a second', exTit: 'Don’t leave before you see <em>the offer we have for you.</em>',
      exTxt: 'It’s quick: message us on WhatsApp and find out the special deal for visitors who came through the website.',
      exBtn: 'Tell me about the offer', exMsg: 'Hi! I want to know more about the offer.', exNao: 'Not now', fechar: 'Close',
      exAlt: 'Protel website on a phone, built by Meta Designer'
    }
  }[L];
  const BEHANCE = 'https://www.behance.net/metadesigner1';
  const zapBase = () => { const a = document.querySelector('a[href*="wa.me/"]'); return a ? a.href.split('?')[0] : 'https://wa.me/5521966289500'; };
  const zap = msg => zapBase() + '?text=' + encodeURIComponent(msg);
  const seta = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>';
  const icZap = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3Z"/><path d="M9 8.5c0 3.6 2.9 6.5 6.5 6.5l1-1.6-2-1-1 .9a4.5 4.5 0 0 1-2.3-2.3l.9-1-1-2z"/></svg>';

  let estilo = false;
  const css = () => {
    if (estilo) return; estilo = true;
    const s = document.createElement('style');
    s.textContent = `
.mdp{position:fixed;inset:0;z-index:200;display:grid;place-items:center;padding:20px;background:rgba(5,7,12,.62);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;transition:opacity .35s}
.mdp.on{opacity:1}
.mdp-caixa{position:relative;display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);width:min(860px,100%);max-height:calc(100vh - 40px);overflow:auto;border-radius:28px;background:#0d0f14;color:#fff;border:1px solid rgba(255,255,255,.1);box-shadow:0 40px 100px -30px rgba(0,0,0,.8),0 0 80px -30px rgba(13,98,255,.6);transform:translateY(24px) scale(.97);transition:transform .5s cubic-bezier(.2,.9,.25,1)}
.mdp.on .mdp-caixa{transform:none}
.mdp-img{position:relative;min-height:420px;background:#11151d}
.mdp-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.mdp-img::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 60%,#0d0f14)}
.mdp-txt{padding:48px 44px 40px;display:flex;flex-direction:column;justify-content:center}
.mdp-tag{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;padding:7px 12px;border-radius:99px;border:1px solid rgba(255,255,255,.16);font:500 12px/1 var(--f-titulo,system-ui);color:rgba(255,255,255,.75);letter-spacing:.02em}
.mdp-tag::before{content:"";width:6px;height:6px;border-radius:50%;background:#0cce6b;box-shadow:0 0 10px #0cce6b}
.mdp h2{margin:18px 0 14px;font:600 clamp(26px,3.2vw,36px)/1.08 var(--f-titulo,system-ui);letter-spacing:-.03em}
.mdp h2 em{font-family:"Instrument Serif",Georgia,serif;font-style:italic;font-weight:400;font-size:1.08em;color:#7db8ff;letter-spacing:-.01em}
.mdp p{margin:0 0 26px;color:rgba(255,255,255,.72);font-size:16px;line-height:1.55}
.mdp-botoes{display:flex;flex-wrap:wrap;gap:10px}
.mdp-b{display:inline-flex;align-items:center;justify-content:center;gap:10px;height:52px;padding:0 22px;border-radius:99px;font:600 15px/1 var(--f-titulo,system-ui);text-decoration:none;cursor:pointer;border:0;transition:background .3s,transform .3s}
.mdp-b svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.mdp-b1{background:#0D62FF;color:#fff;box-shadow:0 12px 30px -10px rgba(13,98,255,.9)}
.mdp-b1:hover{background:#2a76ff;transform:translateY(-2px)}
.mdp-b2{background:rgba(255,255,255,.07);color:#fff;border:1px solid rgba(255,255,255,.18)}
.mdp-b2:hover{background:rgba(255,255,255,.14)}
.mdp-nao{margin-top:16px;align-self:flex-start;background:none;border:0;padding:4px 0;color:rgba(255,255,255,.5);font:500 13px/1 var(--f-texto,system-ui);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.mdp-x{position:absolute;top:14px;right:14px;z-index:2;width:40px;height:40px;border-radius:50%;border:1px solid rgba(255,255,255,.16);background:rgba(13,15,20,.7);color:#fff;font:400 22px/1 system-ui;cursor:pointer}
.mdp-x:hover{background:rgba(255,255,255,.12)}
.pf-item[data-mdp],.coluna img[data-mdp]{cursor:pointer}
@media (max-width:700px){.mdp{align-items:end;padding:12px}.mdp-caixa{grid-template-columns:1fr;border-radius:24px}.mdp-img{min-height:0;height:190px}.mdp-img::after{background:linear-gradient(180deg,transparent 50%,#0d0f14)}.mdp-txt{padding:22px 22px 26px}.mdp h2{margin-top:14px}.mdp-b{flex:1 1 100%}}
@media (prefers-reduced-motion:reduce){.mdp,.mdp-caixa{transition:none}}`;
    document.head.appendChild(s);
  };

  let aberto = null, antes = null;
  const fechar = () => {
    if (!aberto) return;
    const m = aberto; aberto = null;
    m.classList.remove('on'); setTimeout(() => m.remove(), 350);
    document.removeEventListener('keydown', tecla);
    if (antes && antes.focus) antes.focus();
  };
  const tecla = e => { if (e.key === 'Escape') fechar(); };
  const abrir = (img, alt, tag, tit, txt, botoes, nao) => {
    if (aberto) return;
    css(); antes = document.activeElement;
    const m = document.createElement('div');
    m.className = 'mdp';
    m.setAttribute('data-lenis-prevent', '');
    m.innerHTML = `<div class="mdp-caixa" role="dialog" aria-modal="true" aria-labelledby="mdp-t">
  <button class="mdp-x" type="button" aria-label="${T.fechar}">×</button>
  <div class="mdp-img"><img src="${img}" alt="${alt}"></div>
  <div class="mdp-txt"><span class="mdp-tag">${tag}</span><h2 id="mdp-t">${tit}</h2><p>${txt}</p><div class="mdp-botoes">${botoes}</div>${nao ? `<button class="mdp-nao" type="button">${nao}</button>` : ''}</div>
</div>`;
    document.body.appendChild(m);
    m.addEventListener('click', e => { if (e.target === m || e.target.closest('.mdp-x,.mdp-nao') || e.target.closest('a')) fechar(); });
    document.addEventListener('keydown', tecla);
    requestAnimationFrame(() => requestAnimationFrame(() => m.classList.add('on')));
    setTimeout(() => { const b = m.querySelector('.mdp-b1'); if (b) b.focus({ preventScroll: true }); }, 60);
    aberto = m;
  };

  /* ---------- 1) Portfólio: projetos sem link ---------- */
  const nomeDe = el => {
    const n = el.querySelector && el.querySelector('.pf-n');
    if (n) return n.childNodes[n.childNodes.length - 1].textContent.trim() || n.textContent.replace(/^\d+/, '').trim();
    const alt = (el.getAttribute && el.getAttribute('alt')) || '';
    return alt.replace(/^(Site|Projeto|Project)\s+/i, '').replace(/\s+(criado|by|website).*$/i, '').trim();
  };
  const alvo = el => {
    const item = el.closest('.pf-item');
    if (item) return item.querySelector('.pf-link') ? null : item;
    const img = el.closest('.coluna img');
    if (img && !img.closest('a')) return img;
    return null;
  };
  const marcar = () => {
    document.querySelectorAll('.pf-item').forEach(i => {
      if (i.querySelector('.pf-link') || i.dataset.mdp) return;
      i.dataset.mdp = '1';
      const j = i.querySelector('.pf-jan'); // o item continua a ser <li>; quem faz de botão é a janela da imagem
      if (j) { j.tabIndex = 0; j.setAttribute('role', 'button'); j.setAttribute('aria-label', T.pfBtn + ': ' + nomeDe(i)); }
    });
    document.querySelectorAll('.coluna img').forEach(i => { if (!i.closest('a')) i.dataset.mdp = '1'; });
    if (document.querySelector('[data-mdp]')) css();
  };
  const portfolio = t => {
    const img = t.tagName === 'IMG' ? t : t.querySelector('img');
    const src = img ? (img.currentSrc || img.src).replace(/-640\.webp/, '.webp') : '';
    const nome = nomeDe(t);
    abrir(src, img ? img.alt : '', T.pfTag, T.pfTit, T.pfTxt,
      `<a class="mdp-b mdp-b1" href="${BEHANCE}" target="_blank" rel="noopener">${T.pfBtn}${seta}</a>` +
      `<a class="mdp-b mdp-b2" href="${zap(T.pfMsg(nome))}" target="_blank" rel="noopener">${icZap}${T.pfZap}</a>`);
  };
  document.addEventListener('click', e => { const t = alvo(e.target); if (t) { e.preventDefault(); portfolio(t); } });
  document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('pf-jan')) { const t = alvo(e.target); if (t) { e.preventDefault(); portfolio(t); } } });
  marcar(); setTimeout(marcar, 3000); addEventListener('load', marcar);

  /* ---------- 2) Saída ---------- */
  const CHAVE = 'md-saida';
  const jaViu = () => { try { return sessionStorage.getItem(CHAVE); } catch { return '1'; } };
  const inicio = Date.now();
  const saida = () => {
    if (aberto || jaViu() || Date.now() - inicio < 6000) return;
    try { sessionStorage.setItem(CHAVE, '1'); } catch {}
    abrir('/assets/br/popup-oferta.webp', T.exAlt, T.exTag, T.exTit, T.exTxt,
      `<a class="mdp-b mdp-b1" href="${zap(T.exMsg)}" target="_blank" rel="noopener">${icZap}${T.exBtn}</a>`, T.exNao);
  };
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.addEventListener('mouseout', e => { if (!e.relatedTarget && e.clientY <= 0) saida(); });
  } else {
    // celular: leu pelo menos 35% da página e voltou a subir depressa (gesto de quem vai sair ou voltar atrás)
    let maxY = 0, y0 = scrollY, t0 = Date.now();
    addEventListener('scroll', () => {
      const y = scrollY, t = Date.now(), alt = document.documentElement.scrollHeight - innerHeight;
      maxY = Math.max(maxY, y);
      if (t - t0 > 250) { y0 = y; t0 = t; return; }
      if (alt > 0 && maxY / alt > .35 && y0 - y > 140) saida();
    }, { passive: true });
  }
})();
