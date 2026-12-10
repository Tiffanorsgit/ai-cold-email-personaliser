# AI Cold Email Personaliser

Reads each prospect's company website, writes a **personal first line** for the cold email with an LLM, pushes the leads into **Instantly**, and runs a clean **A/B test**: personalised first line vs a generic template, with a significance test on reply rates.

```
leads.csv / Apollo ─► 50/50 stable split (hash of email)
   A ─► scrape homepage + about page ─► LLM first line ─► quality check ─► Instantly campaign A ({{personalization}})
   B ─────────────────────────────────────────────────────────────────► Instantly campaign B (generic opener)
Instantly analytics ─► reply rate A vs B ─► two-proportion z-test
```

## Quality rules for the first line

- 12–25 words, about something real on the site (a product, launch, market, number)
- no flattery ("love", "amazing", "impressive"), no question, no pitch, no exclamation marks
- if the site has nothing specific, the model returns `SKIP` and the lead goes to the generic group, so group A only contains truly personalised emails

## Setup

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # LLM key (Gemini/OpenAI/Groq), Instantly key, two campaign ids
```

Create two Instantly campaigns with identical copy. In campaign A start email 1 with `{{personalization}}`; in campaign B use a generic opener.

## Use

```bash
python -m personaliser personalise samples/leads.csv    # writes output/personalised.csv to review
python -m personaliser push output/personalised.csv     # adds A and B leads to their campaigns
python -m personaliser compare                          # reads Instantly analytics
python -m personaliser compare --a 400 28 --b 400 13    # or enter sent/replies yourself
```

Review `output/personalised.csv` before pushing; every line should read like a human wrote it after looking at the site.

Leads can come from any CSV with `email, first_name, company, website` columns, e.g. the export of the [outbound automation pipeline](https://github.com/Tiffanorsgit/outbound-automation-pipeline).

## Tests

```bash
pytest
```
