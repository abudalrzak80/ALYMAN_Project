# ALYMAN — Short Drama App

A short-drama streaming app in the same product category as VibeShort / ReelShort / DramaBox:
vertical short-video episodes, a coin wallet, per-episode paywalls, and an admin CMS to manage
series, episodes and coin packs.

Built as a Next.js web app (works on any device via the browser; can later be wrapped for the
app stores with Capacitor/PWA if a native app is wanted).

## Stack

- **Next.js 16** (App Router, TypeScript, Tailwind CSS)
- **Prisma 7** + SQLite for local dev (swap the datasource to Postgres/MySQL for production)
- **Custom auth**: email/password with bcrypt hashing, session as an httpOnly JWT cookie (no
  third-party auth service required)
- **Stripe Checkout** for buying coin packs, with a webhook that credits the wallet

## Getting started

```bash
npm install
cp .env.example .env      # then fill in AUTH_SECRET and (optionally) Stripe keys
npx prisma migrate dev    # creates dev.db and applies the schema
npx prisma db seed        # creates an admin user, sample coin packs, and a demo series
npm run dev
```

Open http://localhost:3000.

**Seeded admin login:** `admin@alyman.local` / `ChangeMe123!` — change this password in
production (log in as admin, or update it directly in the database).

### Environment variables

See `.env.example`. At minimum set `AUTH_SECRET` (any long random string —
`openssl rand -base64 32`). Stripe keys are optional for local browsing; without them the
`/api/checkout` route returns a clear "payments not configured" error instead of crashing.

To enable real payments:
1. Create a Stripe account, grab test-mode keys from the dashboard.
2. Set `STRIPE_SECRET_KEY` and `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY`.
3. Run `stripe listen --forward-to localhost:3000/api/webhooks/stripe` locally and put the
   printed signing secret in `STRIPE_WEBHOOK_SECRET`.

## How it works

- **Series / Episode**: a series has ordered episodes. Each episode is either `isFree` or has a
  `coinPrice`.
- **Wallet**: every user has a `coinBalance`. New signups get a 50-coin welcome bonus.
- **Unlock**: `POST /api/unlock` atomically checks balance, decrements coins, and records an
  `Unlock` row so the episode stays unlocked for that user.
- **Coin packs**: admins define packs (name, coin amount, price). Buying one creates a Stripe
  Checkout session; the webhook marks the `Payment` as paid and credits the coins on success.
- **Admin panel** (`/admin`, gated to `role = ADMIN` by `src/proxy.ts`): create/edit/delete
  series and episodes, toggle coin packs, promote/demote users, grant coins.

## Project structure

```
src/app/                 pages (public site + /admin)
src/app/api/             auth, unlock, checkout, stripe webhook route handlers
src/app/admin/actions.ts server actions used by the admin CRUD forms
src/components/          client components (player, forms, nav)
src/lib/                 prisma client, auth/session helpers, stripe client
prisma/schema.prisma     data model
prisma/seed.ts           demo data
```

## Going to production

- Swap `datasource db` in `prisma/schema.prisma` to Postgres and set `DATABASE_URL` accordingly
  (SQLite is for local dev only).
- Put real video files behind a CDN (Cloudflare Stream, Mux, Bunny, S3 + CloudFront, etc.) and
  use those URLs as `Episode.videoUrl`. The player is a plain `<video>` tag, so anything with a
  direct MP4/HLS URL works.
- Rotate `AUTH_SECRET` and the seeded admin password before launch.

## Marketing playbook (short-drama monetization)

This is the same category as the VibeShort funnel referenced when this project kicked off, so the
acquisition playbook that works for that category applies directly:

1. **Paid acquisition via "hook" clips.** Cut the first 60–90 seconds of each series into a
   vertical teaser that ends on a cliffhanger. Run these as Facebook/TikTok/Instagram ads with a
   direct link into the app (a `w2a` — web-to-app — landing flow: ad click → watch page with the
   first 1–2 free episodes → paywall on episode 3+). Your `/series/[id]` and `/watch/[id]` pages
   already are that landing flow.
2. **UTM everything.** Tag every ad with `utm_source`/`campaign_id`/`ad_id` (exactly like the link
   you showed me) and store them on signup (add a `source` column to `User` once you're ready) so
   you can compute cost-per-unlock and cost-per-paying-user per creative/campaign, not just per
   click.
3. **Free-to-hook ratio.** Keep episodes 1–2 free (already the seed data's default) — enough to
   get emotionally invested before the first paywall. Industry norm is 2–4 free episodes, then a
   low first paywall (10–20 coins) to convert quickly, with price/coin-cost rising deeper into the
   series.
4. **Coin pack pricing.** Anchor with a cheap "starter" pack (sized to unlock 2–3 episodes) so the
   first purchase is a low-friction impulse buy, then a "best value" pack that's proportionally
   cheaper per coin to push average order value up (mirrors the 3 seeded packs).
5. **Retention loops.** Daily login bonus coins, a "next episode drops tomorrow" cadence for
   in-production series, and push/email reminders are what turn a one-time unlock into repeat
   spend — worth adding once the core funnel is validated.
6. **Creative testing discipline.** Budget for constant creative refresh (the ad name in your
   example — `859045_ar_FB_wlx_0728_own_yp-3_2` — encodes a creative/date/variant id for exactly
   this reason). Kill underperforming hooks fast, scale winners, and localize hooks per market
   (the `language=ar` param shows they're already doing this for Arabic-speaking audiences).

None of the above requires code changes beyond what's already here except UTM capture on signup —
happy to wire that up once you're ready to run ads.
