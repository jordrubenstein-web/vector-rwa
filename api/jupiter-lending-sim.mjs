import OpenAI from 'openai';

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

export default async function handler(req, res) {
  Object.entries(corsHeaders(req)).forEach(([k, v]) => res.setHeader(k, v));

  if (req.method === 'OPTIONS') {
    res.status(204).end();
    return;
  }

  if (req.method !== 'POST') {
    res.status(405).json({ error: 'Method not allowed' });
    return;
  }

  const apiKey = process.env.OPENAI_API_KEY;
  const MODEL = process.env.OPENAI_MODEL || 'gpt-4o-mini';

  if (!apiKey) {
    res.status(503).json({ error: 'OPENAI_API_KEY is not set' });
    return;
  }

  const raw = await readBody(req);
  let body;
  try {
    body = JSON.parse(raw || '{}');
  } catch {
    res.status(400).json({ error: 'Invalid JSON body' });
    return;
  }
  if (!body || typeof body !== 'object') body = {};

  const message = String(body.message || '').trim();
  if (!message) {
    res.status(400).json({ error: 'message is required' });
    return;
  }

  try {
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
      res.status(502).json({ error: 'Empty model response' });
      return;
    }

    let params;
    try {
      params = JSON.parse(content);
    } catch {
      res.status(502).json({ error: 'Model did not return valid JSON' });
      return;
    }

    res.status(200).json({ params });
  } catch (e) {
    console.error(e);
    res.status(500).json({ error: String(e.message || e) });
  }
}
