---
layout: post
title: I can't read arXiv with my coffee anymore
date: 2026-12-03 00:00:00+0100
description: A short note on the growing volume of fluid dynamics papers on arXiv.
tags: arxiv publishing peer-review
categories: thoughts
related_posts: false
---

Throughout my PhD I had a little ritual: make a coffee, open the [physics.flu-dyn](https://arxiv.org/list/physics.flu-dyn/new) listing on arXiv and see what the community was up to. I'd open one or two papers and skim them. It felt a bit like Christmas morning (a *lot* less exciting, but you get the idea).

These days I just can't do it anymore. So I pulled the weekly number of flu-dyn submissions from the arXiv API since November 2023:

{% include figure.liquid loading="eager" path="assets/img/blog/arxiv-flu-dyn-weekly.png" title="Weekly physics.flu-dyn submissions on arXiv" class="img-fluid rounded" caption="New submissions per week in physics.flu-dyn. Dark: primary category; light: cross-listed. Line: 8-week moving average." %}

In 2024 it was about 53 papers a week. The last three months averaged 92, up 42% on a year ago, with a record 111 in November.

But honestly it's not just the volume. It's the noise. So many papers feel like they don't need to exist: the same idea on a new dataset, "a novel framework" that isn't really either, titles that are mostly buzzwords. I don't even feel like reading the titles anymore, and that's a shame, because the good stuff is still in there. It's just buried.

I don't want to be too gloomy about it. arXiv is still great and the field is full of people doing careful work. But I do wonder where this ends. Do we stop browsing altogether and rely on recommendations and people we trust? How does peer review survive when referees are already stretched thin? Does the flood finally push us to count good papers instead of many papers? I don't know. Let's see where this goes. Meanwhile, I miss my coffee ritual.

---

*Data and scripts: [weekly counts](/assets/data/arxiv-flu-dyn/arxiv_flu_dyn_weekly.csv), [fetch](/assets/data/arxiv-flu-dyn/fetch.py), [plot](/assets/data/arxiv-flu-dyn/plot.py).*
