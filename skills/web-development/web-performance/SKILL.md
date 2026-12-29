---
name: web-performance
description: "Improves loading speed and responsiveness of websites - Core Web Vitals (LCP, INP, CLS), images, fonts, JavaScript, caching and server time. Use when a page loads slowly, PageSpeed or Lighthouse scores are low, or the layout jumps."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Web performance

## Measure
Real users first (CrUX, Search Console, own measurement), then the lab: Lighthouse or WebPageTest on mobile settings, three to five runs, median. Good at the 75th percentile: **LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1**.

Write down the LCP element and the waterfall before changing anything.

## LCP
Split it: server answer → resource discovered → downloaded → rendered.
- Server above 800 ms: cache the page, fix queries, use a CDN.
- The main image stands in the HTML, not in CSS or JavaScript; `fetchpriority="high"`, **not** `loading="lazy"`.
- AVIF or WebP in the right size with `srcset`.
- No render-blocking third-party scripts; critical CSS small; preconnect only for one or two hosts.

## INP
Long tasks over 50 ms: ship less JavaScript, split by route, divide work (`scheduler.yield()`), move calculations to a worker, avoid reading layout after writing it. Show feedback before the heavy work.

## CLS
Size for images, video, ads and embeds; reserve space for banners; font with `size-adjust` or a good fallback; no insertion above visible content; animate `transform`, not `top` or `height`.

## Fonts and scripts
One or two WOFF2 files, subset, `font-display: swap`. Each third-party script needs an owner and a reason; load it after interaction or consent.

## Cache
Files with a hash in the name: `Cache-Control: public, max-age=31536000, immutable`. HTML: `no-cache` or short with revalidation. Personal pages: `private, no-store`. Compress with Brotli or gzip, HTTP/2 or 3.

## Finish
Same measurement again, one change at a time. Keep a budget in CI (JavaScript size, LCP). Report before and after with device and network. A score of 100 is not the goal; fast for real users is.
