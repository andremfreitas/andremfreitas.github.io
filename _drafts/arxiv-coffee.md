---
layout: post
title: I can't read arXiv with my coffee anymore
date: 2026-12-03 00:00:00+0100
description: A short rant-ish note on the weekly volume of fluid dynamics papers on arXiv, and where all this might be going.
tags: arxiv publishing peer-review
categories: thoughts
related_posts: false
---

Throughout my PhD I had a little ritual. Every morning I'd make a coffee, open the [physics.flu-dyn](https://arxiv.org/list/physics.flu-dyn/new) listing on arXiv and just... scroll. See what the community was up to. Who's doing what with turbulence this week, which group put out another paper on drops, someone doing something weird with a rotating tank. Most days I'd open one or two submissions and skim them, and sometimes one of those ended up shaping how I thought about my own work.

It felt a bit like Christmas morning. OK, a *lot* less exciting than Christmas morning, but you get the idea. There was always a small chance of something good waiting in there.

These days I just can't do it anymore.

## The numbers

I was curious whether this was just me getting old and grumpy, so I pulled every paper listed in physics.flu-dyn (submitted there first, or cross-listed from somewhere else) from the arXiv API, week by week, starting at the beginning of November 2023.

{% include figure.liquid loading="eager" path="assets/img/blog/arxiv-flu-dyn-weekly.png" title="Weekly physics.flu-dyn submissions on arXiv" class="img-fluid rounded" caption="New submissions per week in physics.flu-dyn, November 2023 to November 2026. Dark: papers filed under fluid dynamics first; light: cross-listed from other categories. Line: 8-week moving average." %}

A few things stand out:

- In 2024 the category got roughly **53 new papers a week**. In 2025 it was about 59. So far in 2026 it's about 75.
- The last three months have averaged **92 papers a week**, about **42% more** than the same stretch a year ago. Since September it's basically been going straight up, with a record week of 111 in November.
- You can see Christmas every year as a little dip. Even fluid dynamicists take holidays, apparently.

Is 100 papers a week a lot? For a big field maybe not. But it's the difference between a listing you can scroll with one coffee and one that needs a whole pot.

## It's not (only) the volume

Honestly, the volume alone I could probably deal with. Skim faster, filter by keywords, follow a few people, whatever.

What kills it for me is the noise. A growing chunk of the listing feels like it doesn't really need to exist: papers that are the same idea with a different dataset, "a novel framework for X" that turns out to be not very novel and not much of a framework, titles that are mostly buzzwords. I'm not going to pretend I can tell exactly where they come from (cheaper writing tools, publish-or-perish pressure, more people in the field, probably all of the above), but the result is the same: I don't even feel like reading the *titles* anymore. And that's sad, because the good stuff is still in there. It's just buried.

To be fair, I've been at the shallow end of this pool myself at times. Everyone has. But it feels like the balance has shifted.

## So where does this end?

I genuinely don't know, and I don't want this to read like an "everything is ruined" post. arXiv is still one of the best things to happen to science, and fluid dynamics is a lovely field full of people doing careful work. But I do wonder about a few things:

- **Will we just stop browsing?** Maybe the "open the listing and see what's new" habit is simply dead, and discovery moves entirely to recommendation tools, group chats, conferences and people you trust. That works, but it also makes it much harder for a random good paper from an unknown group to get noticed.
- **What happens to peer review?** If preprints keep growing at this rate, journals and referees get flooded too. Reviewers are already stretched thin. Something has to give: more automated screening, paid reviewing, smaller and more curated venues, overlay journals on top of arXiv... I can see versions of all of these, and none of them is obviously great.
- **Do incentives change?** As long as careers are counted in number of papers, we'll get more papers. Maybe the flood is exactly what finally pushes funders and hiring committees to look at a few good papers instead of many okay ones. Or maybe not!

I don't have a conclusion, really. Mostly I miss my coffee ritual. Let's see where this ends up. In the meantime, if you have a good way of keeping up with the field that doesn't involve reading 100 titles a week, please tell me.

---

*Data and scripts: [weekly counts](/assets/data/arxiv-flu-dyn/arxiv_flu_dyn_weekly.csv), [fetch script](/assets/data/arxiv-flu-dyn/fetch.py), [plot script](/assets/data/arxiv-flu-dyn/plot.py). Counts are by first-submission date, in Monday-to-Sunday weeks.*
