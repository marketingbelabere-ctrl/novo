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
- JWT auth with cookies + brute-force lockout + change password + **forgot/reset password (via email)**
- Admin dashboard: totals + top-5 leaderboard + **manual Irroba sync button**
- Berezete dashboard: 3 KPI cards + coupon card + 30-day area chart + quick actions
- Orders list with server-side search and status filter
- Coupon page with copy/share via Web Share API
- Payments history + admin registration (auto notification + email)
- Campaigns cards + admin CRUD
- Marketing materials: tabs by category + Object Storage upload
- Ranking podium + full leaderboard
- Notifications drawer + admin broadcaster
- Profile: edit avatar/IG/PIX/phone + change password
- Admin reports (last 6 months)
- **Real Irroba integration**: token cached (25 min), 30-min sync loop, per-order detail fetch to capture `coupon_code`, webhook handler `/api/irroba/webhook` (fetches detail then upserts), status mapping (order_status_id → PT-BR labels), manual `/api/irroba/sync` (admin-only).
- PWA: manifest + service worker

## Test Coverage
- Backend: 37/37 passing (auth + password reset + RBAC + dashboards + orders + campaigns + materials + payments + ranking + notifications + reports + Irroba real API + webhook edge cases)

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
