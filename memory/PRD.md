# Portal Berezetes — PRD

## Original Problem Statement
Web app "Portal Berezetes" for Bela Berê Cosméticos — internal platform for influencer partners (Berezetes). Two roles: Berezete and Administrator. Berezete sees her own dashboard (commissions + sales month), orders (search + filters), her coupon (copy/share), payment history, active campaigns, marketing materials by category (video/photo/story/logo/banner/caption/pdf), monthly ranking with badges, notification center, profile (photo, IG, PIX, phone, coupon, commission %, password). Administrator manages everything. Integration with Irroba API (webhooks + 30-min sync). Installable PWA. Soft-lavender + pastel-yellow palette, Nubank/Notion inspired.

## User Choices
- Auth: JWT custom (email + password)
- Irroba credentials: to be provided later — stubbed with mock data
- Object Storage: Emergent-managed (enabled)
- Notifications: In-app + Resend email
- Seed data: yes — 1 admin + 3 sample berezetes

## Architecture
- **Backend**: FastAPI (Python 3.11) + Motor (MongoDB async)
- **Frontend**: React 19 + React Router v7 + TanStack Query + Recharts + Shadcn/UI (Radix) + Tailwind (Outfit + Manrope fonts)
- **Auth**: httpOnly cookies (access 12h + refresh 30d) with bcrypt password hashing, 5-strikes brute-force lockout (15 min)
- **Storage**: Emergent Object Storage (PUT/GET via proxy)
- **Email**: Emergent-managed Resend (`X-Email-Key`)
- **PWA**: manifest.json + service-worker.js (network-first, cache static assets)

## User Personas
1. **Administrator (marketing team)** — full control of everything, needs charts and CRUD.
2. **Berezete (influencer)** — mobile-first, wants to see her stats, copy/share coupon, browse materials, check ranking.

## Implemented (2026-02)
- JWT auth with cookies + brute-force lockout + change password
- Admin dashboard: totals + top-5 leaderboard
- Berezete dashboard: 3 KPI cards + coupon card + 30-day area chart + quick actions
- Orders list with server-side search (order#, customer, coupon) and status filter
- Coupon page: large dashed card + copy/share via Web Share API
- Payments history + admin form to register payment (auto-triggers notification + email)
- Campaigns: cards with banner + admin CRUD dialog
- Marketing materials: tabs by category, direct-URL or upload via Emergent Object Storage, caption copy button
- Ranking: podium (gold/silver/bronze) + full leaderboard
- Notifications: drawer with bell + admin broadcaster (all or single, with optional email)
- Profile: edit avatar/instagram/pix/phone + change password
- Admin reports: monthly bar chart + line chart (last 6 months)
- Irroba webhook endpoint `/api/irroba/webhook` (functional) + 30-min sync loop (activates when IRROBA_API_URL/TOKEN set)
- PWA: manifest.json, theme color #C8B6FF, service worker with offline cache

## Test Coverage
- Backend: 28/28 passing (auth, RBAC, dashboards, orders, campaigns, materials, payments, ranking, notifications, profile, reports, Irroba webhook)

## P0 / P1 / P2 Backlog
- **P0** — Provide real Irroba API credentials → activate sync loop (env vars already prepared)
- **P0** — Add IRROBA_WEBHOOK_SECRET to authenticate incoming webhooks
- **P1** — Password reset via email (endpoint stub + email template)
- **P1** — Split server.py into per-resource routers (auth/orders/campaigns/materials/etc.)
- **P1** — Video category seed sample + native PDF viewer for the materials page
- **P2** — Pagination on notifications and orders (currently limited 100/200)
- **P2** — CSV export of orders + payments reports
- **P2** — Push notifications (PWA push API) once install rate justifies it
- **P2** — 2FA for admin

## Next Tasks
1. Collect Irroba credentials → set IRROBA_API_URL / IRROBA_API_TOKEN / IRROBA_STORE_ID and restart backend.
2. Add real logo asset for the PWA icon (currently a rendered SVG "B").
3. Point Irroba webhook to `https://portal-cosmetica.preview.emergentagent.com/api/irroba/webhook`.
