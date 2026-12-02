// Upload reminders: emails members who haven't pressed Submit, 2 days and 1 day
// before a call unlocks (calendar days, Italy time). Run by .github/workflows/remind.yml.
//
// Env: SUPABASE_URL, SUPABASE_SERVICE_KEY, SMTP_USER, SMTP_PASS, SITE_URL
//      MODE = auto (default) → real run
//             test           → only the admin(s) get the email, for the next open call
// The repo is public, so Action logs are public too: never print emails or names here.
import nodemailer from 'nodemailer';

const { SUPABASE_URL, SUPABASE_SERVICE_KEY: KEY, SMTP_USER, SMTP_PASS } = process.env;
const SITE = (process.env.SITE_URL || 'https://jumpi00.github.io/mabusy-ex-students-life/').replace(/\/?$/, '/');
const MODE = process.env.MODE === 'test' ? 'test' : 'auto';
const TZ = 'Europe/Rome';
// Images: on the site by default; PREVIEW_ASSETS points them at local drafts.
const ASSETS = process.env.PREVIEW_ASSETS || `${SITE}email/`;
if (!process.env.PREVIEW) for (const [k, v] of Object.entries({ SUPABASE_URL, SUPABASE_SERVICE_KEY: KEY, SMTP_USER, SMTP_PASS }))
  if (!v) { console.error(`Missing secret ${k}`); process.exit(1); }

const headers = { apikey: KEY, ...(KEY?.startsWith('eyJ') ? { Authorization: `Bearer ${KEY}` } : {}) };
async function db(path) {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/${path}`, { headers });
  if (!r.ok) throw new Error(`Supabase ${r.status}: ${await r.text()}`);
  return r.json();
}

// Whole days between today and the unlock day, both in Italy time.
const dayKey = d => new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(d);
const daysUntil = iso => Math.round((Date.parse(dayKey(new Date(iso))) - Date.parse(dayKey(new Date()))) / 864e5);
const when = iso => new Intl.DateTimeFormat('en-GB', { timeZone: TZ, weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date(iso));
const pad = n => String(n).padStart(3, '0');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function email({ name, isAdmin, call, days, draft }) {
  const cn = `Call_${pad(call.number)}`;
  const link = `${SITE}#/call/${call.number}`;
  const subject = days === 1
    ? `🚨 LAST DAY: Giampi has his finger on the Unfriend button (${cn})`
    : `🚨 Upload alarm: ${cn} unlocks in 2 days and you're missing`;
  const lead = days === 1
    ? `${esc(cn)} unlocks <span style="color:#e10600;font-weight:700;text-transform:uppercase;white-space:nowrap;">→&nbsp;TOMORROW&nbsp;←</span>.`
    : `${esc(cn)} unlocks in <span style="color:#e10600;font-weight:700;text-transform:uppercase;white-space:nowrap;">→&nbsp;2&nbsp;DAYS&nbsp;←</span>.`;
  const state = draft
    ? 'Your contribution is still a <b>draft</b>. One press on <b>Submit</b> and you’re safe.'
    : 'You haven’t uploaded <b>anything</b>. Not even the self-portrait. Bold.';
  const threat = isAdmin
    ? 'Yes Giampi, this applies to you too. You’ll have to unfriend yourself.'
    : 'Do it, otherwise Giampi is going to unfriend you.';
  const font = "font-family:'Geist Mono',Menlo,Consolas,'Courier New',monospace;";
  const RED = '#e10600';
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light only">
<link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  /* Phones: the card uses the whole width so the button fits on one line. */
  @media only screen and (max-width: 600px) {
    .outer { padding: 0 !important; }
    .card { border-width: 3px !important; }
    .inner { padding: 22px 14px 0 !important; }
    .cta { font-size: 16px !important; padding: 16px 8px !important; }
  }
</style></head>
<body style="margin:0;padding:0;background:#ffffff;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;"><tr><td class="outer" style="padding:28px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" class="card" style="max-width:560px;margin:0 auto;${font}color:#000000;border:4px solid ${RED};">
  <tr><td style="padding:0;"><a href="${link}" target="_blank"><img src="${ASSETS}alarm-${days}.gif" width="560" alt="UPLOAD ALARM: ${days === 1 ? 'last day' : '2 days left'}." style="display:block;width:100%;max-width:560px;height:auto;border:0;"></a></td></tr>
  <tr><td class="inner" style="padding:28px 24px 0;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr><td style="font-size:13px;color:#767676;padding-bottom:14px;">MABusy[ex]Students_life · [${days === 1 ? 'Last call' : 'Reminder'}]</td></tr>
      <tr><td style="font-size:28px;line-height:1.25;padding-bottom:8px;">Hi ${esc(name)}, ${lead}</td></tr>
      <tr><td style="font-size:14px;color:#767676;padding-bottom:22px;">${esc(when(call.reveal_at))} · Italy time</td></tr>
      <tr><td style="font-size:16px;line-height:1.5;padding-bottom:22px;">${state}</td></tr>
      <tr><td style="background:${RED};color:#ffffff;font-size:20px;line-height:1.35;padding:18px 20px;font-weight:500;">⚠ ${threat}</td></tr>
      <tr><td style="padding:24px 0;"><img src="${ASSETS}remind.gif" width="508" alt="Giampi's friends list: everyone has uploaded except you, and the cursor is hovering on Unfriend." style="display:block;width:100%;max-width:508px;height:auto;border:1px solid #000000;"></td></tr>
      <tr><td style="padding-bottom:28px;"><a href="${link}" target="_blank" class="cta" style="display:block;text-align:center;white-space:nowrap;${font}font-size:19px;color:#ffffff;background:#000000;text-decoration:none;border:2px solid #000000;padding:18px 20px;">Add my contribution now →</a></td></tr>
      <tr><td style="border-top:1px solid #000000;padding:14px 0 22px;font-size:13px;line-height:1.6;color:#767676;">
        Already done in the meantime? Then ignore this, Giampi still loves you.<br>
        Uploads close when the call unlocks.
      </td></tr>
    </table>
  </td></tr>
</table></td></tr></table></body></html>`;
  const text = `Hi ${name}, ${cn} unlocks ${days === 1 ? 'tomorrow' : 'in 2 days'}, ${when(call.reveal_at)} (Italy time).\n\n`
    + `${draft ? 'Your contribution is still a draft: press Submit.' : "You haven't uploaded anything yet."}\n${threat.replace(/<[^>]+>/g, '')}\n\nAdd it here: ${link}\n`;
  return { subject, html, text };
}

if (process.env.PREVIEW) {   // local preview only: writes sample emails, sends nothing
  const { writeFileSync } = await import('node:fs');
  const call = { number: 1, reveal_at: '2026-12-05T16:00:00Z' };
  for (const [days, draft] of [[2, false], [1, true]])
    writeFileSync(`${process.env.PREVIEW}/remind-${days}.html`, email({ name: 'Carla', isAdmin: false, call, days, draft }).html);
  console.log('Preview written'); process.exit(0);
}

const mailer = nodemailer.createTransport({ host: 'smtp.gmail.com', port: 465, secure: true, auth: { user: SMTP_USER, pass: SMTP_PASS } });

const now = new Date().toISOString();
const [calls, members] = await Promise.all([
  db(`calls?select=id,number,title,reveal_at,is_open&is_open=eq.true&reveal_at=gt.${encodeURIComponent(now)}&order=reveal_at`),
  db('members?select=email,name,is_admin'),
]);

let targets = calls.map(c => ({ call: c, days: daysUntil(c.reveal_at) })).filter(t => t.days === 1 || t.days === 2);
if (MODE === 'test') {
  if (!calls.length) { console.log('Test: no open call with a future unlock, nothing to send.'); process.exit(0); }
  const d = daysUntil(calls[0].reveal_at);
  targets = [{ call: calls[0], days: d === 1 ? 1 : 2 }];
}
if (!targets.length) { console.log('No call unlocks in 1 or 2 days: nothing to send.'); process.exit(0); }

let sent = 0, failed = 0;
for (const { call, days } of targets) {
  const subs = await db(`submissions?select=author_email,submitted_at&call_id=eq.${call.id}`);
  const byEmail = new Map(subs.map(s => [String(s.author_email).toLowerCase(), s]));
  let pending = members.filter(m => !byEmail.get(m.email.toLowerCase())?.submitted_at);
  if (MODE === 'test') pending = members.filter(m => m.is_admin);
  console.log(`Call_${pad(call.number)}: unlocks in ${days} day(s), ${pending.length} reminder(s) to send${MODE === 'test' ? ' (test: admin only)' : ''}.`);
  for (const m of pending) {
    const draft = !!byEmail.get(m.email.toLowerCase());
    const { subject, html, text } = email({ name: m.name, isAdmin: m.is_admin, call, days, draft });
    try {
      await mailer.sendMail({
        from: `"MABusy[ex]Students_life" <${SMTP_USER}>`, to: m.email,
        subject: MODE === 'test' ? `[TEST] ${subject}` : subject, html, text,
      });
      sent++;
    } catch (e) {
      failed++;
      console.error(`One email failed: ${e.message}`);
    }
  }
}
console.log(`Done: ${sent} sent, ${failed} failed.`);
if (failed) process.exit(1);
