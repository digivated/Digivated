# Digivated traffic audit and outreach plan
November 28, 2026

| Priority | Evidence and action | How to measure |
| --- | --- | --- |
| Campaign attribution | GA4 received the landing page URL with its full query string removed, including UTMs. The update preserves validated source, medium, campaign and placement tags. Campaign tracking in owner Analytics builds links and reports tagged sessions. | Open one tagged link from a trusted test visit. Check GA4 Realtime and then the campaign report after processing. Earlier sessions cannot be relabeled. |
| Clear answers for search and AI | The About page gave launch rules one sentence. It now explains the badge, free Monday launches, board ranking and news scope in the HTML, with links to the relevant pages. The public site guide was updated as well. | Inspect the published page and request indexing in Search Console. Test the three questions below and record which URLs are cited. |
| Technical search baseline | Home, About, Discover, New Launch and News each returned HTTP 200 with a description, one H1, a self-referencing canonical and parseable JSON-LD. Robots.txt pointed to the sitemap, which listed 509 distinct URLs including the sampled routes. | In Search Console, compare the last 28 days with the previous 28. Review queries and landing pages and inspect the selected canonicals for the homepage, directory and launch form. |

Evidence: [Home](https://digivated.com/), [About](https://digivated.com/about), [Directory](https://digivated.com/discover), [Launch](https://digivated.com/new-launch), [News](https://digivated.com/news), [robots.txt](https://digivated.com/robots.txt), [sitemap](https://digivated.com/sitemap.xml), [site guide](https://digivated.com/llms.txt).

The audit sampled public HTML. Search Console indexing, rankings, backlinks, field performance and citations in AI answers were outside the observed data. The changes improve answer clarity. Inclusion in search or AI answers still needs to be measured.

## First campaign

Start with referrals that already have a signal. Digivated recorded 1,715 GA4 sessions for Oct 29–Nov 27, including 77 from invstr.app. Use the campaign label `weekly_launches` and distinct sources and placements. Use the campaign report for sessions and the source drill-down for tracked actions. Track project opens, website visits and successful submissions. Keep links within Digivated untagged. As a secondary discovery channel, review Digivated’s eligibility for [Uneed’s product submission](https://www.uneed.best/submit-a-tool) and check for an existing listing before submitting.

| Placement | Tagged destination |
| --- | --- |
| Invstr editorial mention | [Product directory](https://digivated.com/discover?utm_source=invstr&utm_medium=referral&utm_campaign=weekly_launches&utm_content=editorial_mention) |
| Monday recap on X | [Launch board](https://digivated.com/?utm_source=x&utm_medium=social&utm_campaign=weekly_launches&utm_content=monday_recap) |
| Maker newsletter | [Launch instructions](https://digivated.com/new-launch?utm_source=maker_newsletter&utm_medium=email&utm_campaign=weekly_launches&utm_content=launch_guide) |

Replace `maker_newsletter` with the publication slug before sharing. Use the [outreach tracker](./outreach-tracker.csv) to record each placement, link and result.

## Outreach drafts

**Invstr editorial pitch**

Subject — An indie tool pick for Invstr readers

Hi [name],

I run Digivated, a launch board for independent software. Would an occasional pick of tools relevant to your readers fit anywhere on Invstr? I can send a single example with the maker’s name, a direct product link and a sentence about who it helps.

If it fits, we could start with one placement and see whether readers use it before planning anything recurring.

Langston

**Maker newsletter pitch**

Subject — A free Monday launch resource for [publication]

Hi [name],

Your piece on [specific topic] made me think your readers might find Digivated useful when they’re ready to share a product. Makers can submit a project, add a verified badge to their site and launch free on Monday. Readers can browse launches and give feedback.

If that fits a future resource roundup, here’s the launch guide: [tagged link]. I’m happy to send a short description for your preferred format.

Langston

**Owned post**

Three projects worth a look this week: [product and specific use], [product and specific use], and [product and specific use]. Browse the rest of this week’s launches on Digivated: [tagged link].

## Weekly routine

- **Monday:** Publish a recap on [Digivated’s X account](https://x.com/digivatedx) with three verified products, one concrete use for each and one tagged link.
- **Tuesday or Wednesday:** Personalize two pitches to publications already covering the topic. Use Product Hunt for a real launch or substantial update that fits its [launch guide](https://www.producthunt.com/launch). The directory pitch is outside the [Show HN guidelines](https://news.ycombinator.com/showhn.html), which exclude lists.
- **Friday:** Review the last 7 complete days and the 28-day comparison. Keep a record of sessions and tracked actions by source. Prioritize placements that repeatedly produce project opens, visits or submissions.
- **Monthly:** Compare Search Console query and landing-page performance. Recheck “What is Digivated?”, “How do I launch free on Digivated?” and “How is Digivated ranked?” across the same search and answer surfaces. Record dates, answers and cited URLs.
