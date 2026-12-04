/* Meta Designer — cookies (LGPD/RGPD), GA4 com Consent Mode v2 AVANÇADO, Meta Pixel + API de Conversões.
   Consent Mode avançado: a tag do Google carrega sempre, mas começa com tudo "denied". Sem consentimento
   só envia sinais anónimos sem cookies (o Google Ads modela as conversões de quem recusou); quando a pessoa
   aceita passa a "granted". Para o PageSpeed, o gtag.js só é pedido no 1.º toque/rolagem/tecla (ou 8 s);
   até lá os eventos ficam na fila do dataLayer e não se perdem.
   O Pixel da Meta continua a carregar SÓ com consentimento de marketing (a Meta não tem modo sem cookies).
   Eventos levam pais = BR ou PT (atributo data-pais no <html>; sem ele, BR). Chave de consentimento: md-cookies. */
(() => {
  const S = window.SITE || {};
  const PAIS = document.documentElement.dataset.pais || "BR";
  S.pais = PAIS;
  const $ = (s, r = document) => r.querySelector(s);
  const ban = $(".cookies");
  const lerConsent = () => { try { return JSON.parse(localStorage.getItem("md-cookies") || "null"); } catch { return null; } };
  const gravar = (v) => { try { localStorage.setItem("md-cookies", JSON.stringify(v)); } catch {} };
  const ADS = S.googleAds || {};
  let pixelCarregado = false;
  const consentimento = (c) => ({
    analytics_storage: c && c.estatistica ? "granted" : "denied",
    ad_storage: c && c.marketing ? "granted" : "denied",
    ad_user_data: c && c.marketing ? "granted" : "denied",
    ad_personalization: c && c.marketing ? "granted" : "denied",
  });

  /* ---------- Google: Consent Mode v2 avançado ---------- */
  const IDS = [S.analytics, ADS.id].filter(Boolean);
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { dataLayer.push(arguments); };
  const c0 = lerConsent();
  gtag("consent", "default", Object.assign(consentimento(c0), { wait_for_update: 500 }));
  gtag("set", "ads_data_redaction", true);   // sem consentimento de anúncios, não envia identificadores de clique
  gtag("set", "url_passthrough", true);       // mantém o gclid/wbraid nos links internos (atribuição sem cookies)
  gtag("js", new Date());
  IDS.forEach((id) => gtag("config", id));
  let gtagPedido = false;
  const pedirGtag = () => {
    if (gtagPedido || !IDS.length) return;
    gtagPedido = true;
    const s = document.createElement("script");
    s.async = true; s.src = `https://www.googletagmanager.com/gtag/js?id=${IDS[0]}`;
    document.head.appendChild(s);
  };
  ["pointerdown", "touchstart", "scroll", "keydown", "wheel", "mousemove"].forEach((e) => addEventListener(e, pedirGtag, { once: true, passive: true }));
  setTimeout(pedirGtag, 8000);

  /* ---------- Meta: Pixel + API de Conversões (só com consentimento de marketing) ---------- */
  const lerCookie = (n) => (document.cookie.match(new RegExp("(?:^|; )" + n + "=([^;]*)")) || [])[1];
  const fbclid = new URLSearchParams(location.search).get("fbclid");
  const fbcDoClique = fbclid ? `fb.1.${Date.now()}.${fbclid}` : undefined;
  const metaEvento = (nome, dados = {}) => {
    if (!pixelCarregado || !window.fbq) return;
    const id = (crypto.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`);
    fbq("track", nome, dados, { eventID: id });
    if (!/^(www\.)?metadesigner\.site$/.test(location.hostname)) return;
    setTimeout(() => {
      const corpo = JSON.stringify({ event_name: nome, event_id: id, event_source_url: location.href, fbp: lerCookie("_fbp"), fbc: lerCookie("_fbc") || fbcDoClique });
      try {
        if (!navigator.sendBeacon?.("/api/meta", new Blob([corpo], { type: "application/json" })))
          fetch("/api/meta", { method: "POST", headers: { "Content-Type": "application/json" }, body: corpo, keepalive: true }).catch(() => {});
      } catch {}
    }, nome === "PageView" ? 1500 : 0);
  };
  const carregarPixel = (c) => {
    if (!S.metaPixel) return;
    if (!c?.marketing) { if (pixelCarregado) fbq("consent", "revoke"); return; }
    if (pixelCarregado) { fbq("consent", "grant"); return; }
    pixelCarregado = true;
    /* eslint-disable */
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");
    /* eslint-enable */
    fbq("init", S.metaPixel);
    metaEvento("PageView");
  };
  const aplicar = (c) => {
    gtag("consent", "update", consentimento(c));
    if (c && (c.estatistica || c.marketing)) pedirGtag();
    carregarPixel(c);
  };

  /* ---------- Conversões: clique no WhatsApp e formulário ---------- */
  window.mdConversao = (tipo) => {
    const c = lerConsent() || {};
    if (c.marketing) metaEvento(tipo === "formulario" ? "Lead" : "Contact", { content_name: tipo, content_category: PAIS });
    pedirGtag();
    // o evento GA4 vai sempre: sem consentimento sai como sinal anónimo (Consent Mode) e o Ads modela a conversão
    if (S.analytics) {
      const nome = S.eventosGA4?.[tipo] || (tipo === "formulario" ? "generate_lead" : "contacto_whatsapp");
      gtag("event", nome, { metodo: tipo, pagina: location.pathname, pais: PAIS, transport_type: "beacon" });
    }
    const rotulo = ADS.conversoes?.[tipo];
    if (ADS.id && rotulo) gtag("event", "conversion", { send_to: `${ADS.id}/${rotulo}`, transport_type: "beacon" });
  };
  document.addEventListener("click", (e) => { if (e.target.closest('a[href*="wa.me/"]')) window.mdConversao("whatsapp"); });

  /* ---------- Aviso de cookies ---------- */
  if (c0) aplicar(c0); else if (ban) setTimeout(() => (ban.hidden = false), 1200);
  if (ban) ban.addEventListener("click", (e) => {
    const b = e.target.closest("[data-cookies]");
    if (!b) return;
    const op = $(".cookies-opcoes");
    let escolha;
    if (b.dataset.cookies === "personalizar") {
      if (op.hidden) { op.hidden = false; b.textContent = /^en/.test(document.documentElement.lang) ? "Save choices" : document.documentElement.lang === "pt-PT" ? "Guardar escolhas" : "Salvar escolhas"; return; }
      escolha = { estatistica: op.querySelector('[name="estatistica"]').checked, marketing: op.querySelector('[name="marketing"]').checked };
    } else {
      const sim = b.dataset.cookies === "aceitar";
      escolha = { estatistica: sim, marketing: sim };
    }
    gravar(escolha);
    aplicar(escolha);
    ban.hidden = true;
  });
  const lk = $(".link-cookies"); if (lk && ban) lk.addEventListener("click", () => { ban.hidden = false; });
})();
