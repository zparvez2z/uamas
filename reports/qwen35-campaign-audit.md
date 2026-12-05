# Qwen 3.5 Review Campaign Audit

Audited on 2026-12-05 from the saved SQLite campaign `cmp_adca837f21fc1e25`. The campaign contains 120 listings, 20 per mapped reference category. All decisions were AI-assisted and zero qualified as training evidence. The dataset labels are mapped references and remain unverified by an independent reviewer. [Original campaign report](qwen35-campaign-ai-review.json)

## What the classifier and reviewer returned

| Published classifier set size | Policy-triggered (93) | Auto-accepted controls (27) | Total |
|---|---:|---:|---:|
| 0 (abstained) | 89 | 0 | 89 |
| 1 | 0 | 5 | 5 |
| 2 | 0 | 13 | 13 |
| 3 | 4 | 9 | 13 |

| Agreement with mapped reference | Policy-triggered | Auto-accepted controls | All |
|---|---:|---:|---:|
| AI label among listings it classified | 71/90 | 23/27 | 94/117 (80.3%) |
| Classifier first candidate on listings both classified | 2/4 | 24/27 | 26/31 (83.9%) |
| AI label on those same listings | 3/4 | 23/27 | 26/31 (83.9%) |
| Reference included in the published classifier set on those listings | 4/4 | 27/27 | 31/31 |

Both matched the reference on 23 of the 31 shared listings. Each matched on three listings where the other differed, and both differed on two. The AI reviewer supplied a category on 117/120 listings. The classifier published at least one candidate on 31/120, including five singleton sets. The 112 recorded corrections include supplying a category after abstention or resolving a multi-label set.

## Why listings went to review

The semantic critic's stored input contains the classifier candidates before abstention. All 89 empty published sets came from oversized candidate sets: 35 had four labels, 45 had five, and nine had six. The other four policy-triggered items had three published labels and failed the confidence check. Of the 89 abstentions, 82 had a nonempty description. The 27 controls include 22 multi-label sets that passed the workflow policy. [Set policy](../reliable_genai/scoring.py) [Candidate trace](../reliable_genai/catalog_quality_graph.py) [Catalog policy](../reliable_genai/agents/catalog.py)

The pre-policy sets contained the mapped reference for 118/120 listings. Their first candidates matched on 73/120. The campaign used the embedding classifier in `TRAINED` mode with a missing artifact, a recorded `alpha=0.1`, and the same calibrated cumulative threshold for all 120 listings. Any replay should record and hold the classifier artifact and runtime fixed when comparing variants. The campaign's balanced sample gives equal weight to all six labels, so its abstention rate estimates this campaign's load.

## Case inspection

Reviewed all 23 AI/reference disagreements and three rejections. Tags below are provisional judgments from listing text. Each case received one primary tag. The original source category path was absent from the stored normalized rows, which prevents attribution of suspicious labels to an upstream label or to the ingestion mapper. Existing review notes generally name the chosen category and offer little case-specific evidence. [Normalization and mapping](../scripts/ingest_real_products.py)

| Primary tag | Count | Representative cases |
|---|---:|---|
| Category boundary unresolved | 15 | Shoe storage boxes and boot trays were `Shoes` in the reference and `Home` in AI review. Riding gloves were `Clothing` versus `Sports`. An Apple Watch strap was `Clothing` versus `Electronics`. |
| Reference label appears inconsistent with the listing | 6 | A chair mat and classroom carpet were mapped to `Beauty`. Restaurant booth seating and garden stools were mapped to `Shoes`. |
| Identifiable product with no clear label in the six-category scope | 3 | Ranch dressing was mapped to `Clothing` and assigned `Home` by AI. A pushchair raincover was mapped to `Sports` and assigned `Home`. The AI rejected a clearly identifiable book mapped to `Sports`. |
| Insufficient listing text | 2 | The AI rejected the model number `Metra 95-3016G` and the generic title `lily fashion new product 10239`. Both lacked descriptions. |

The 23 disagreements split into 19 policy-triggered cases and four controls. All three rejections came from the policy-triggered group. Seven listings had empty descriptions, and four of those still yielded an AI category that agreed with the reference. An empty-description rule by itself would miss most abstentions and would also flag some listings with usable titles.

For comparison, spot-checked three AI/reference agreements per group, selected by sorting the SHA-256 of `audit-v1:<campaign item id>`. The policy group included a baby grooming kit, ski boots, and a wardrobe. The control group included a DSLR body, a maternity top, and a replacement speaker battery. The ski boots and baby kit still illustrate potentially ambiguous category boundaries, even though the recorded labels agree.

## Next experiment

**Test explicit category rules on a fresh blind sample.** Define the primary product being sold, when an accessory inherits its parent product's category, and when a listing should be recorded as out of scope or unresolved. Keep the 120 audited listings as examples for developing the rules. Freeze both rule sets and the sampling plan before scoring a fresh, deduplicated batch outside the project's existing splits.

Use 60 listings across the six categories and likely out-of-scope items, with 30 accessory or crossover cases, 20 clear controls, and 10 likely out-of-scope cases. Give two independent review runs the same visible listing text under the current category names and the new rubric. Use separate contexts and hide source labels, model outputs, and other review decisions until outputs are frozen. An AI-only run measures consistency and supplies hypotheses for later human adjudication.

Advance the rubric if agreement on a substantive outcome improves by at least 3 of 30 boundary cases, the count of unresolved boundary cases does not increase, at least 18 of 20 clear controls retain the predeclared expected label in each review run, and the number of likely out-of-scope cases forced into a category does not increase. Report counts for both conditions and retain unresolved disagreements for adjudication. This experiment evaluates review guidance. Production routing and classifier thresholds can be evaluated separately against reference-set coverage and queue load.

### Case index

Campaign item IDs for the primary tags, listed as eight-character prefixes after `cmi_`.

- Category boundary (15) — `009650c7`, `09b3bfe8`, `44f370ff`, `4e89e501`, `57570bf8`, `673f63e9`, `740d707b`, `86482f01`, `8808dfa7`, `b3813fc4`, `bbc9253a`, `bd11f27f`, `c301f06e`, `ed77db78`, `f8211f44`.
- Reference inconsistency (6) — `24d0292a`, `584eab65`, `63a573e8`, `771e848d`, `9d97bd90`, `ff8953b9`.
- Taxonomy scope (3) — `432774d2`, `7f479531`, `d16e0525`.
- Insufficient text (2) — `a76f19b2`, `ea45ef6f`.
