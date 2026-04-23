# Video Funnel Runbook (Toybox Mini)

Goal:
- Turn short-form clips into measurable Mini App gameplay via a Telegram bot + TMA.

Core idea:
- Every clip gets a short campaign code (stored as `src`).
- Viewers message the bot with `/start <src>` (or send the bare `<src>`).
- Bot opens the Mini App with `?src=<src>`.
- The Mini App submits scores with `src`, and the backend stores it.

## 1) Create a Campaign Code
Use a predictable scheme:
- `yt_YYYYMMDD_01` for YouTube Shorts
- `tt_YYYYMMDD_01` for TikTok

Write it into the clip brief:
- hook
- payoff
- CTA text (include the code)

## 2) CTA Copy (No Links Needed)
Keep it short:

EN:
- “Open Telegram, search Toybox Mini, send `/start <CODE>`.”

RU:
- “Открой Telegram, найди Toybox Mini, отправь `/start <CODE>`.”

ES:
- “Abre Telegram, busca Toybox Mini y envia `/start <CODE>`.”

## 3) Bot Behavior (Implemented)
Bot accepts:
- `/start <CODE>`
- `<CODE>` as a normal message

And responds with a WebApp button that opens:
- `<TOYBOX_PUBLIC_BASE>?src=<CODE>`

## 4) Mini App Behavior (Implemented)
The Mini App:
- reads `?src=...` from the URL (and Telegram `start_param` if present),
- stores it in `localStorage` (`toybox.src`),
- includes it in every score submission (`src` field).

## 5) Backend Storage (Implemented)
The backend stores `src` in SQLite column `scores.src`.

## 6) Measurement (SQL Examples)
On a server or locally, inspect the SQLite DB:
- path is configured by `TOYBOX_DB_PATH` (default `/data/toybox.sqlite` in docker compose).

Examples:
```sql
-- Top campaigns by unique players (last 7 days)
SELECT src,
       COUNT(*) AS submits,
       COUNT(DISTINCT anon_user_id) AS players,
       MAX(score) AS top_score
  FROM scores
 WHERE ts_utc >= datetime('now','-7 days')
 GROUP BY src
 ORDER BY players DESC
 LIMIT 20;
```

```sql
-- Best score distribution per campaign
SELECT src,
       AVG(score) AS avg_score,
       MAX(score) AS top_score
  FROM scores
 WHERE ts_utc >= datetime('now','-7 days')
 GROUP BY src
 ORDER BY avg_score DESC
 LIMIT 20;
```

## 7) Where To Edit
- Bot: `bot/bot.py`
- Mini App: `miniapp/app.js`
- Backend: `server/server.py`
