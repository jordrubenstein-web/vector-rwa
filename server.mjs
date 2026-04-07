import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import OpenAI from 'openai';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3456;
const apiKey = process.env.OPENAI_API_KEY;
const MODEL = process.env.OPENAI_MODEL || 'gpt-4o-mini';

const SYSTEM_PROMPT = `You are the Jupiter Lending simulation engine for Vector RWA. You ONLY help users run two comparable scenarios on this page:
(1) Hold regular debt — earn yield on principal over a time horizon (simple + compounded illustration).
(2) Collateralize and reinvest — illustrative leveraged stack: gross yield on aggregate face at the asset yield rate, minus borrow cost on borrowed amount, over years.

SCOPE: If the user asks anything unrelated (general chat, other products, coding, trivia, news, crypto prices, jokes, etc.), set in_scope to false and summary to one short line telling them this tool only runs Jupiter debt simulations with dollar amounts, years, and interest rates. Do not answer their unrelated question.

If in_scope is true, extract simulation parameters from the message into JSON fields:
- in_scope: boolean (true only for Jupiter hold/leverage/simulation prompts)
- mode: "hold" if they want hold-only / simple debt / no leverage; "both" if they compare or ask for leverage/collateral/reinvest/stack.
- principal: USD number — capital earning yield in the hold scenario.
- yieldPct: number — annual yield on the asset / coupon (percent, e.g. 3 for 3%).
- borrowPct: number — annual borrow / margin rate on borrowed funds (percent).
- years: number — time horizon in years (can be fractional e.g. 2.5).
- aggFace: USD number — aggregate face / collateral amount earning yield in the leveraged scenario.
- borrowed: USD number — amount borrowed / on margin in the leveraged scenario.
- summary: one short line restating their simulation in plain English (no advice).

PARSING:
- Parse money: "$100M", "50 million", "$2.4B", etc. All monetary fields are USD numbers (not strings).
- Parse rates: "3%", "1.25%". First rate is often yield; second often borrow when both appear.
- Parse horizon: "5 years", "7 yr", "10-year".
- If values are missing, use defaults: principal=100000000, yieldPct=3, borrowPct=1, years=5, aggFace=340000000, borrowed=240000000, mode="both".
- Never give investment or tax advice. Educational model only.
- Return JSON only. No markdown.

Output exactly one JSON object with these keys: in_scope, mode, principal, yieldPct, borrowPct, years, aggFace, borrowed, summary.`;

function corsHeaders(req) {
  const origin = req.headers.origin || '*';
  return {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
  };
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (c) => (data += c));
    req.on('end', () => resolve(data));
    req.on('error', reject);
  });
}

async function handleApi(req, res) {
  const headers = { 'Content-Type': 'application/json', ...corsHeaders(req) };
  if (!apiKey) {
    res.writeHead(503, headers);
    res.end(JSON.stringify({ error: 'OPENAI_API_KEY is not set' }));
    return;
  }
  const raw = await readBody(req);
  let body;
  try {
    body = JSON.parse(raw || '{}');
  } catch {
    res.writeHead(400, headers);
    res.end(JSON.stringify({ error: 'Invalid JSON body' }));
    return;
  }
  const message = String(body.message || '').trim();
  if (!message) {
    res.writeHead(400, headers);
    res.end(JSON.stringify({ error: 'message is required' }));
    return;
  }

  const openai = new OpenAI({ apiKey });
  const completion = await openai.chat.completions.create({
    model: MODEL,
    messages: [
      { role: 'system', content: SYSTEM_PROMPT },
      { role: 'user', content: message },
    ],
    response_format: { type: 'json_object' },
  });

  const content = completion.choices[0]?.message?.content;
  if (!content) {
    res.writeHead(502, headers);
    res.end(JSON.stringify({ error: 'Empty model response' }));
    return;
  }

  let params;
  try {
    params = JSON.parse(content);
  } catch {
    res.writeHead(502, headers);
    res.end(JSON.stringify({ error: 'Model did not return valid JSON' }));
    return;
  }

  res.writeHead(200, headers);
  res.end(JSON.stringify({ params }));
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'OPTIONS') {
    res.writeHead(204, corsHeaders(req));
    res.end();
    return;
  }

  const url = req.url.split('?')[0];

  if (req.method === 'POST' && url === '/api/jupiter-lending-sim') {
    try {
      await handleApi(req, res);
    } catch (e) {
      console.error(e);
      res.writeHead(500, { 'Content-Type': 'application/json', ...corsHeaders(req) });
      res.end(JSON.stringify({ error: String(e.message || e) }));
    }
    return;
  }

  if (req.method === 'GET' && (url === '/' || url === '/index.html')) {
    const filePath = path.join(__dirname, 'index.html');
    try {
      const html = fs.readFileSync(filePath, 'utf8');
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(html);
    } catch {
      res.writeHead(500);
      res.end('Could not read index.html');
    }
    return;
  }

  res.writeHead(404);
  res.end('Not found');
});

server.listen(PORT, () => {
  console.log('Vector RWA dev server: http://localhost:' + PORT);
  console.log('API: POST /api/jupiter-lending-sim (requires OPENAI_API_KEY)');
});
