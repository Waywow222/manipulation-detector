# Contributing

Thanks for helping keep the practice bank fresh. This project stays apolitical and technique-based.

## Ground rules
- Every example must be **fictional** and labeled as such in spirit: invented towns, products, and clubs only.
- Do not use real politicians, parties, ethnic or religious groups, or real events.
- Do not submit content meant to manipulate a real target.
- Include clean items too. Users need practice not over-flagging.
- Cue strings must appear exactly in the item text.

## New example template

Copy this into a pull request or an issue:

```json
{
  "text": "Fictional headline or post about an invented town or product",
  "format": "headline",
  "techniques": ["fearmongering"],
  "cues": ["exact substring from text"],
  "explanation": "Why this is the technique, in plain language.",
  "difficulty": "easy",
  "fictional": true,
  "split": "held_out"
}
```

Allowed `format`: `headline`, `post`  
Allowed `techniques`: `fearmongering`, `scapegoating`, `false_dichotomy`, `decontextualization`, `astroturfing`, `ad_hominem`, `clean`  
Allowed `difficulty`: `easy`, `medium`, `hard`  
Allowed `split`: `live`, `held_out` (new items should usually start as `held_out`)

Clean items use `"techniques": ["clean"]` and `"cues": []`.

## Checks
```bash
python3 scripts/validate_bank.py
python3 -m unittest discover -s tests -v
```

## Code of practice
Technique, not politics. Recognition accuracy on unseen items is the goal.
