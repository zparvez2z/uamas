# Scope-Only Taxonomy Experiment

The [first rubric experiment](taxonomy-rubric-experiment.md) reduced forced classifications of out-of-scope listings while worsening agreement on ambiguous listings. This follow-up tests the scope guidance separately.

## Protocol

- The fresh comparison set has 16 likely out-of-scope listings and 16 in-scope controls across all six categories. The cases were intentionally selected from public Amazon item metadata at revision `2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e`. Contrasts include a football art book and sports equipment, a drink ingredient and a tea infuser tumbler, and a pet bowl and a general storage bin. Labels are working judgments from the listing text. [Data source](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e/raw/meta_categories)
- The duplicate screen compared source IDs, normalized titles, substantial descriptions, and near-matching titles against the project's four splits, the prior experiment's 60 listings, and the new batch. Product variants with different wording may escape the screen.
- The baseline instructions match the previous experiment. The scope-only condition adds guidance about identifying the product sold and recognizing publications, food and drink, pet-only products, and baby-specific accessories. The model receives only the title, description, and assigned prompt. Expected scope and category are frozen in a local manifest.
- Both conditions use the same pinned Qwen 3.5 9B checkpoint with 4-bit NF4 on a Colab T4. Each listing has a separate context. The two passes use matched seeds across conditions and the same sampling settings as the previous experiment. The frozen packet SHA-256 is `6e75e1fe4583ca72e6c663e7cd6fd0a9d6e93348276226cddf5c721b8e980fc9`. [Runner](../scripts/run_scope_experiment.py)

## Advance Criteria

For each paired pass, the scope-only prompt must force fewer likely out-of-scope listings into the six categories, produce no more false exclusions among the in-scope controls, and produce no more unresolved outcomes in either scope group. Exact category agreement among in-scope controls is tracked as a secondary metric.

## Results

The four passes yielded 128 valid decisions. **The scope-only prompt met two of three criteria and did not advance.** Each cell shows pass 1 and pass 2 for the same listings and matched seeds.

| Metric | Baseline | Scope only | Criterion |
|---|---:|---:|---|
| Likely out-of-scope items forced into a category | 10/16, 9/16 | 3/16, 3/16 | Pass |
| In-scope items incorrectly excluded | 0/16, 0/16 | 0/16, 0/16 | Pass |
| Unresolved likely out-of-scope items | 0/16, 0/16 | 1/16, 1/16 | Fail |
| Unresolved in-scope items | 0/16, 0/16 | 0/16, 0/16 | Pass |
| Exact in-scope category matches | 13/16, 15/16 | 14/16, 14/16 | Secondary metric |

Across passes, correct out-of-scope decisions increased from 13 to 24 of 32. Exact in-scope category matches stayed at 28 of 32. Both rubric passes identified the football art book, toddler feeding bowl, and dog bike trailer as out of scope. The pacifier cover moved from `Beauty` to `unresolved` in both rubric passes. Three likely out-of-scope items still received an in-scope category in both rubric passes: a stroller travel system, a dog toy, and a pet grooming vacuum.

The experiment confirms that scope guidance can reduce forced classifications on this sample. Its rule for baby and pet accessories still needs clarification. Before considering a queue trial, test that clarification on fresh examples of borderline accessories with partially overlapping uses. This experiment measured agreement with provisional scope labels on a deliberately selected sample from one catalog.

## Evidence and Recovery

The original Colab session disappeared before any decision files could be retrieved. The experiment was rerun on a replacement T4 with the same frozen inputs and periodic local backups. At 80 decisions, Qwen repeatedly returned an invalid response for one listing. The runner resumed from the saved decisions and added a format reminder on retries. The primary condition prompts, seed schedule, allowed outcomes, and scoring criteria stayed fixed. One baseline decision and one scope-only decision in the final archive used a retry.

The packet, manifest, 16 checkpoints, and scored results are saved locally under `artifacts/taxonomy-scope-v1/`. The decision archive SHA-256 is `d349c675ce5f9d0ce0c5aa7c15a942eccca085fa812555cca66cd5b4fcdd9a20`. The Colab T4 was stopped after retrieval.

```bash
.venv/bin/python scripts/run_scope_experiment.py score \
  artifacts/taxonomy-scope-v1 artifacts/taxonomy-scope-v1/decisions \
  /tmp/taxonomy-scope-recount.json
```
