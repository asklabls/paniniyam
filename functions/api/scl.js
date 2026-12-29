/**
 * Cloudflare Pages Function: CORS proxy for Samsaadhanii SCL API
 * Routes: /api/scl?tool=sandhi_splitter&word=...&encoding=Unicode&outencoding=D&mode=word
 *         /api/scl?tool=morph&morfword=...&encoding=Unicode&outencoding=D
 */

const SCL_BASE = 'https://samsaadhanii.org/cgi-bin/scl';

const TOOL_PATHS = {
  sandhi_splitter: '/MT/prog/sandhi_splitter/sandhi_splitter.cgi',
  morph: '/MT/prog/morph/morph.cgi',
  sandhi_join: '/sandhi/sandhi.cgi',
  noun_gen: '/skt_gen/noun/noun_gen.cgi',
  verb_gen: '/skt_gen/verb/verb_gen.cgi',
};

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const tool = url.searchParams.get('tool');

  if (!tool || !TOOL_PATHS[tool]) {
    return new Response(JSON.stringify({ error: 'Invalid tool. Use: ' + Object.keys(TOOL_PATHS).join(', ') }), {
      status: 400,
      headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
    });
  }

  // Forward all query params (except 'tool') as POST body
  const params = new URLSearchParams();
  for (const [k, v] of url.searchParams) {
    if (k !== 'tool') params.set(k, v);
  }

  try {
    const res = await fetch(SCL_BASE + TOOL_PATHS[tool], {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: params.toString(),
    });
    const html = await res.text();
    return new Response(html, {
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Access-Control-Allow-Origin': '*',
        'Cache-Control': 'public, max-age=86400',
      },
    });
  } catch (e) {
    return new Response(JSON.stringify({ error: 'SCL server error: ' + e.message }), {
      status: 502,
      headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
    });
  }
}
