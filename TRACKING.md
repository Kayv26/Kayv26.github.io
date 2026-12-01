# Measurement plan: kayv26.github.io

**Stack:** Google Tag Manager (`GTM-KHSZX7PT`) → GA4 (`G-H8C0XNE3HJ`) → Looker Studio
**Status:** live since 1 Dec 2026. Events were verified in GTM and in GA4 Realtime.

## 1. Business questions
The site has one job: get a recruiter from *landing* to *looking at my work* to *contacting me*. Tracking is designed
to answer these questions:

1. **Where do visitors come from?** (LinkedIn, GitHub, direct or search, and which of these convert)
2. **Which projects get attention?** Clicks by project and by link type (code, memo, dashboard)
3. **How far do people read?** Scroll depth, and whether visitors reach the projects section
4. **What do they filter for?** This hints at what recruiters care about (A/B testing? ML?)
5. **Do they convert?** Resume downloads and contact clicks, the two outcomes that matter

## 2. Funnel
`page_view` → `scroll_depth ≥ 50%` → `project_click` → `resume_download` / `contact_click`

## 3. Events
| Event | Fires when | Parameters | GA4 key event |
|---|---|---|---|
| `page_view` | every page load (Google tag) | page_location, page_title | |
| `scroll_depth` | 25 / 50 / 75 / 90% of the page scrolled | `percent_scrolled` | |
| `project_click` | a link on a project card is clicked | `project_name`, `link_type`, `link_url` | |
| `project_filter` | a project filter chip is used | `filter_name`, `results_shown` | |
| `resume_download` | the resume PDF link is clicked | `link_url`, `page_path` | ✅ |
| `contact_click` | email, LinkedIn or GitHub contact button is clicked | `contact_method`, `link_url` | ✅ |
| `click` (automatic) | any outbound link (GA4 enhanced measurement) | link_url, link_domain, outbound | |

## 4. How it's implemented in GTM
**Tracking hooks in the HTML:** links carry `data-track`, `data-project`, `data-link-type` and `data-method`
attributes, so tracking doesn't depend on link text or CSS classes that might change. The filter pushes a custom
`dataLayer` event:

```js
dataLayer.push({ event: 'project_filter', filter_name: 'experimentation', results_shown: 1 });
```

| Type | Name | Configuration |
|---|---|---|
| **Variable** | Const - GA4 Measurement ID | Constant `G-H8C0XNE3HJ`, used by every tag, so the ID lives in one place |
| **Variable** | attr - data-project / data-link-type / data-method | Auto-Event Variable → Element Attribute, default `(not set)` |
| **Variable** | DLV - filter_name / results_shown | Data Layer Variable (version 2) |
| **Variable** | built-ins | Click Element, Click URL, Click Text, Page Path, Scroll Depth Threshold/Units/Direction |
| **Trigger** | Link - project click | Just Links, *some link clicks*: Click Element matches CSS selector `[data-track="project_click"]` |
| **Trigger** | Link - resume download | Just Links: `[data-track="resume_download"]` |
| **Trigger** | Link - contact click | Just Links: `[data-track="contact_click"]` |
| **Trigger** | CE - project_filter | Custom Event, event name equals `project_filter` |
| **Trigger** | Scroll - 25/50/75/90% | Scroll Depth, vertical, percentages, fires on window load |
| **Tag** | GA4 - Google tag (config) | Google tag on All Pages |
| **Tag** | GA4 event - … (5 tags) | GA4 Event tag per event above, with parameters mapped from the variables |

The whole container is version-controlled as code: [`gtm/build_container.py`](gtm/build_container.py) generates
[`gtm/GTM-KHSZX7PT_container.json`](gtm/GTM-KHSZX7PT_container.json), which is imported through *Admin → Import
Container → Merge*.

**Design choices**
- **CSS-selector triggers on `data-*` attributes, not Click Text.** Rewording a button doesn't break tracking.
- **Auto-event variables have a `(not set)` default**, so a missing attribute shows up in reports instead of disappearing.
- **The custom dataLayer event is used for the filter**, because it isn't a link click: the page code knows the state
  (how many projects are shown) and GTM doesn't.
- **Scroll depth runs alongside GA4's built-in 90% scroll event**, because 90% alone can't show where readers stop.

## 5. GA4 configuration
- **Custom dimensions (event scope):** Project name (`project_name`), Link type (`link_type`), Contact method
  (`contact_method`), Filter name (`filter_name`). Percent scrolled uses GA4's built-in dimension.
- **Key events:** `resume_download`, `contact_click`.
- **Enhanced measurement:** on (page views, scrolls, outbound clicks, file downloads).
- **To do:** define internal traffic (my own IP) and set the filter to *Active*, so my visits don't skew the data.

## 6. QA log
| Date | Check | Result |
|---|---|---|
| 1 Dec 2026 | Network: `g/collect` hits with `tid=G-H8C0XNE3HJ` | ✅ page_view, scroll_depth (25%) |
| 1 Dec 2026 | GA4 Realtime → events | ✅ page_view, scroll_depth, project_click, project_filter, click |

## 7. Looker Studio dashboard (planned)
Data source: the GA4 property. One page, answering section 1:
scorecards (users, engaged sessions, resume downloads, contact clicks) · line of users by day · table of sessions and
key events by source · bar of project clicks by project name · scroll-depth funnel · filter usage.
