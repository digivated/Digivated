# Digivated

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo/svg/digivated_horizontal_white.svg">
  <img src="docs/logo/svg/digivated_horizontal_black.svg" alt="Digivated wordmark" width="280">
</picture>

Digivated is a home for independent projects and the people building them. Visitors can discover projects and AI tools, give feedback, explore rankings, and read sourced news. Creators can submit projects, maintain a profile, post updates, and message one another. The public site is [digivated.com](https://digivated.com).

## Project structure

| Path | Purpose |
| --- | --- |
| `src/pages`, `src/components`, `src/styles`, `src/scripts` | Astro pages and browser UI |
| `api`, `server` | Vercel functions and server-side logic |
| `src/data` | Public content and navigation definitions |
| `supabase` | Database migrations and Edge Functions |
| `tests` | API, policy, and browser checks |
| `docs` | Feature and operations guides, including dated historical notes in `docs/archive` |
| `qa`, `monitoring` | Scheduled visual QA and production monitoring |
| `scripts` | One-off owner and maintenance scripts |

The site is built as static Astro pages with Vercel functions for account, project, membership, news, and administrative flows. Upstash Redis stores site content and activity. Supabase supports account identity and media storage. Stripe Checkout handles the one-time Starter and Pro plans ([setup](docs/stripe-setup.md)). Access checks happen on the server.

## Local development

Use Node.js 24.

```sh
npm ci
npm run dev
```

The Astro dev server serves the pages; Vercel functions need the Vercel runtime or a dedicated test fixture. Do not put production secrets in browser code or commit `.env` files.

```sh
npm run build
npm test
npm run check:syntax
```

`npm run verify:content` is an additional private-content check that requires the ignored owner key. It is not part of ordinary local setup.

## Operations

- [Admin dashboard](docs/DIGIVATED-ADMIN.md): submissions, publishing, and owner workflows.
- [News](docs/NEWS.md): source rules, automatic publication, corrections, and member access.
- [Email setup](docs/account-email-setup.md): senders, keys, fallback and key rotation.
- [Monitoring](docs/monitoring.md): deployment and error monitoring.
- [Latest operations audit](docs/operations-audit-2026-11-09.md): verified platform state and follow-up findings.
- [Stripe payments](docs/stripe-setup.md): checkout, webhook, environment variables and go-live checklist.

`main` is connected to the Digivated Vercel project. Check the build and production URL after changes. Preserve the existing Stripe, Redis, and Supabase configuration when editing deployment settings. Historical launch notes are retained in `docs/archive` and other dated documents for reference; they are not current setup instructions.
