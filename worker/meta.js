// Cloudflare Worker: POST /api/meta  (o resto do site é servido como ficheiros estáticos)
// Envia eventos para a API de Conversões da Meta (servidor → Meta), em paralelo com o Pixel do browser.
// A Meta junta os dois pelo event_id, por isso o mesmo evento não é contado duas vezes.
//
// Variáveis no painel da Cloudflare (Workers & Pages → meta-designer → Settings → Variables and Secrets):
//   META_CAPI_TOKEN   (Secret, obrigatório) token da API de Conversões, gerado no Gerenciador de Eventos
//   META_PIXEL_ID     (opcional) por defeito 1163218391923665
//   META_TEST_CODE    (opcional) código "Testar eventos" do Gerenciador de Eventos; apagar depois de testar
//   META_API_VERSION  (opcional) por defeito v24.0
//
// O token nunca vai para o browser nem para o GitHub: vive só nas variáveis da Cloudflare.

const EVENTOS = new Set(["PageView", "Lead", "Contact"]);
const ORIGENS = ["https://metadesigner.site", "https://www.metadesigner.site"];

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/api/meta/estado") {
      // Diagnóstico: diz só se as variáveis existem (nunca mostra os valores)
      return Response.json({ token: !!env.META_CAPI_TOKEN, modoTeste: !!env.META_TEST_CODE }, { headers: { "Cache-Control": "no-store" } });
    }
    if (pathname === "/api/meta") {
      if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
      return eventoMeta(request, env);
    }
    if (pathname === "/" || pathname === "/index.html") return raiz(request, env);
    const destino = MUDOU[pathname.replace(/\/$/, "")] || (pathname.startsWith("/br/") ? pathname.slice(3).replace(/\/$/, "") : null);
    if (destino) return Response.redirect(new URL(request.url).origin + destino + new URL(request.url).search, 301);
    return env.ASSETS.fetch(request);
  },
};

// Endereços antigos (até 04/12/2026): o Brasil saiu de /br para a raiz e as páginas antigas de Portugal foram para /pt/...
const PT_ANTIGAS = ["criacao-de-sites-lisboa", "criacao-de-sites-porto", "criacao-de-sites-braga", "criacao-de-sites-coimbra",
  "criacao-de-sites-algarve", "criacao-de-sites-madeira", "sites-para-clinicas-dentarias", "sites-para-clinicas",
  "sites-para-imobiliarias", "sites-para-restaurantes", "sites-para-alojamento-local", "quanto-custa-um-site", "aparecer-no-chatgpt"];
const MUDOU = Object.fromEntries([["/br", "/"], ["/br1", "/"], ["/pt1", "/pt"], ...PT_ANTIGAS.map((p) => ["/" + p, "/pt/" + p])]);

// Raiz = versão do Brasil (principal). Quem chega de fora vai para a sua versão:
// escolha feita no seletor de idioma (cookie md_lang) > país (Cloudflare) > idioma do navegador.
// Robôs (Google, Bing, PageSpeed, pré-visualizações) e pedidos sem Accept-Language ficam sempre na versão do Brasil.
const ROBO = /bot|crawl|spider|slurp|lighthouse|pagespeed|headless|preview|facebookexternalhit|whatsapp|telegram|linkedin/i;
async function raiz(request, env) {
  const url = new URL(request.url);
  const al = (request.headers.get("Accept-Language") || "").toLowerCase();
  const cookie = (request.headers.get("Cookie") || "").match(/(?:^|;\s*)md_lang=(br|pt|en)/);
  let v = cookie && cookie[1];
  if (!v && al && !ROBO.test(request.headers.get("User-Agent") || "")) {
    const pais = (request.cf && request.cf.country) || request.headers.get("CF-IPCountry") || "";
    if (pais === "BR") v = "br";
    else if (["PT", "AO", "MZ", "CV", "GW", "ST", "TL"].includes(pais)) v = "pt";
    else v = /^pt-br|,\s*pt-br/.test(al) ? "br" : /^pt|,\s*pt/.test(al) ? "pt" : "en";
  }
  if (v === "pt" || v === "en") {
    return new Response(null, {
      status: 302,
      headers: { Location: `${url.origin}/${v}${url.search}`, Vary: "Cookie, Accept-Language", "Cache-Control": "private, no-store" },
    });
  }
  const r = await env.ASSETS.fetch(new Request(url.origin + "/", request));
  const resp = new Response(r.body, r);
  resp.headers.set("Vary", "Cookie, Accept-Language");
  return resp;
}

async function eventoMeta(request, env) {
  const token = env.META_CAPI_TOKEN;
  if (!token) return new Response(null, { status: 204 }); // ainda não configurado: não faz nada

  // Só aceita pedidos vindos do próprio site
  const origem = request.headers.get("Origin") || "";
  const referer = request.headers.get("Referer") || "";
  if (!ORIGENS.includes(origem) && !ORIGENS.some((o) => referer.startsWith(o + "/"))) return new Response(null, { status: 403 });

  let corpo;
  try {
    corpo = await request.json();
  } catch {
    return new Response(null, { status: 400 });
  }

  const { event_name, event_id, event_source_url, fbp, fbc } = corpo || {};
  if (!EVENTOS.has(event_name) || typeof event_id !== "string" || event_id.length > 64) {
    return new Response(null, { status: 400 });
  }
  const url = typeof event_source_url === "string" && ORIGENS.some((o) => event_source_url.startsWith(o)) ? event_source_url : ORIGENS[0] + "/";

  const user_data = {
    client_ip_address: request.headers.get("CF-Connecting-IP") || undefined,
    client_user_agent: request.headers.get("User-Agent") || undefined,
  };
  if (typeof fbp === "string" && /^fb\.\d\.\d+\.\d+$/.test(fbp)) user_data.fbp = fbp;
  if (typeof fbc === "string" && /^fb\.\d\.\d+\.[\w-]+$/.test(fbc)) user_data.fbc = fbc;

  const payload = {
    data: [{
      event_name,
      event_id,
      event_time: Math.floor(Date.now() / 1000),
      action_source: "website",
      event_source_url: url,
      user_data,
    }],
  };
  if (env.META_TEST_CODE) payload.test_event_code = env.META_TEST_CODE;

  const pixel = env.META_PIXEL_ID || "1163218391923665";
  const versao = env.META_API_VERSION || "v24.0";
  const r = await fetch(`https://graph.facebook.com/${versao}/${pixel}/events?access_token=${encodeURIComponent(token)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!r.ok) console.warn("Meta CAPI", r.status, await r.text());
  return new Response(null, { status: r.ok ? 204 : 502 });
}
