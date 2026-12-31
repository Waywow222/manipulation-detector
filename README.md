# Manipulation Detector

Open-source toolkit for building resistance to fearmongering and memetic manipulation. It grew out of a prebunking intervention for 18–34 year olds: pause, pick the technique, tap the cue, and keep your attention. Apolitical self-defense. Technique, not politics.

The information-defense frame is fourth-generation warfare (4GW) in the limited sense used by the source post: people are the target of fear and rumor, so recognition practice is a civilian skill. This repo does not take sides in any real conflict.

**Live demo:** [https://waywow222.github.io/manipulation-detector/](https://waywow222.github.io/manipulation-detector/)

Source post: [You're the target](https://x.com/1AMTH3OC3AN222/status/2125485615823114498) — a 20-second short on a clearly labeled fictional headline.

## Quick start

```bash
python3 scripts/validate_bank.py
python3 scripts/manipulation_detector.py stats
python3 scripts/manipulation_detector.py drill --count 5 --seed 1
python3 scripts/prepare_pages.py
python3 -m http.server --directory site 8080
```

Then open `http://127.0.0.1:8080`.

The web demo is static: practice mode, a daily 5-item drill with streak and score in `localStorage`, a technique reference, and this week's examples. No backend. No tracking.

## What is in the box

- `data/bank.json` — fictional example bank with schema in `data/schema.json`
- Held-out split for unseen items and weekly rotation
- `site/` — vanilla HTML/CSS/JS demo
- `scripts/` — CLI, validator, weekly rotation
- `docs/exercises.md` — 12-week, 5-minute-a-day plan
- `docs/scripts/` — 20–25 second video scripts
- `assets/cards/` — SVG cheat sheets
- `assets/overview.html` — printable one-page overview

## Research basis

This toolkit is practice material, not a clinical trial. It draws on inoculation theory and later prebunking work:

- McGuire, W. J. (1961). The effectiveness of supportive and refutational defenses in immunizing and restoring beliefs against persuasion. *Sociometry*, 24(2), 184–197. [https://doi.org/10.2307/2786067](https://doi.org/10.2307/2786067)
- Compton, J. (2013). Inoculation theory. In J. P. Dillard & L. Shen (Eds.), *The SAGE Handbook of Persuasion* (2nd ed., pp. 220–237). Sage.
- van der Linden, S., Maibach, E., Cook, J., Leiserowitz, A., & Lewandowsky, S. (2017). Inoculating against misinformation. *Science*, 358(6367), 1141–1142. [https://doi.org/10.1126/science.aar4533](https://doi.org/10.1126/science.aar4533)
- Roozenbeek, J., & van der Linden, S. (2019). Fake news game confers psychological resistance against online misinformation. *Palgrave Communications* / *Humanities and Social Sciences Communications*, 5, 65. [https://doi.org/10.1057/s41599-019-0279-9](https://doi.org/10.1057/s41599-019-0279-9) (Bad News)
- Basol, M., Roozenbeek, J., Berriche, M., Uenal, F., McClanahan, W. P., & van der Linden, S. (2021). Towards psychological herd immunity: Cross-cultural evidence for two prebunking interventions against COVID-19 misinformation. *Big Data & Society*. [https://doi.org/10.1177/20539517211013868](https://doi.org/10.1177/20539517211013868) (Go Viral!)
- Roozenbeek, J., van der Linden, S., Goldberg, B., Rathje, S., & Lewandowsky, S. (2022). Psychological inoculation improves resilience against misinformation on social media. *Science Advances*, 8(34), eabo6254. [https://doi.org/10.1126/sciadv.abo6254](https://doi.org/10.1126/sciadv.abo6254) (Google Jigsaw prebunking videos: [https://inoculation.science/inoculation-videos/](https://inoculation.science/inoculation-videos/))

Those studies used technique-based, often fictional or nonpartisan examples. This repo follows that pattern.

## Safety and ethics

- Every practice item is fictional. Invented towns, products, and clubs only.
- No real politicians, parties, ethnic or religious groups, or real events.
- Clean items are mixed in so users learn not to over-flag.
- The toolkit does not generate manipulative content aimed at real targets.
- The goal is recognition accuracy on new, unseen examples. Held-out items stay out of ordinary practice until weekly rotation.

## Weekly updates

A GitHub Actions workflow runs Mondays at 14:00 UTC and on `workflow_dispatch`. It moves 7 held-out examples into the live this-week set, updates the changelog, commits, and redeploys Pages. A second run in the same ISO week leaves the bank, this-week set, and changelog unchanged unless `--force` (or the workflow `force` input) is set. No API keys. If the held-out pool cannot fill a batch, the workflow opens an issue asking for more examples.

GitHub Pages must be enabled with **Source: GitHub Actions**.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) and the new-example issue template.

## License

MIT. See [LICENSE](LICENSE).
