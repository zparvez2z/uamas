# Taxonomy Rubric Experiment

Run date: 2026-12-05. The experiment follows the [Qwen campaign audit](qwen35-campaign-audit.md) and compares the six category names alone with explicit guidance for accessories, primary product function, and items outside the category scope.

## Protocol

- The sample contains 30 accessory or crossover listings, 20 clear controls across the six categories, and 10 likely out-of-scope listings. Cases were deliberately selected from bounded text-only reads of public Amazon item metadata at revision `2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e`. The selection is suited to testing these cases. It does not estimate their frequency in a live catalog. [Dataset source](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e/raw/meta_categories)
- The duplicate screen compared source IDs, normalized titles, exact substantial descriptions, and near-matching titles against the 27,108 records in the project's four splits and within the sample. Cross-catalog product variants with dissimilar wording may escape this screen.
- The frozen packet exposed only product titles, descriptions, and assigned instructions to the model. The six category names and the `out_of_scope` and `unresolved` outcomes were available in both conditions. Expected control labels and sample groups stayed in a local manifest. The blind packet's SHA-256 is `bfedace840b0586a717e6a73e91459152489100bf10fea6264ee66dd0cd6f153`.
- Both conditions used Qwen 3.5 9B at revision `c202236235762e1c871ad0ccb60c8ee5ba337b9a`, quantized to 4-bit NF4 on a Colab T4. Each listing had its own context. The two passes used different seeds, matched across conditions, with temperature 0.4 and top-p 0.9. This measures within-model repeatability on the sampled cases.
- Progress was saved in batches. After an invalid JSON response interrupted the run, the runner resumed from saved decisions, accepted line breaks within otherwise valid JSON strings, and allowed bounded retries for malformed output. The packet and scoring rules stayed fixed. [Experiment runner](../scripts/run_taxonomy_experiment.py)

## Advance Criteria

The rubric advances when all four checks pass.

1. Agreement on a substantive outcome increases by at least 3 of 30 boundary cases. Two unresolved outcomes do not count as agreement.
2. The number of boundary cases flagged unresolved in either pass stays level or decreases.
3. Each rubric pass matches at least 18 of 20 predeclared control labels.
4. The number of likely out-of-scope items assigned one of the six categories stays level or decreases in each pass.

## Results

All 240 decisions were scored. **The rubric met three of four criteria. Its boundary agreement fell short of the advance criterion.**

| Metric | Baseline | Rubric | Criterion |
|---|---:|---:|---|
| Substantive agreement on boundary cases | 29/30 | 27/30 | Fail |
| Boundary cases unresolved in either pass | 0/30 | 0/30 | Pass |
| Clear controls matching expected label, passes 1 and 2 | 19/20, 19/20 | 20/20, 20/20 | Pass |
| Likely out-of-scope items forced into a category, passes 1 and 2 | 4/10, 5/10 | 1/10, 0/10 | Pass |

With baseline agreement already at 29/30, the largest possible gain on this sample was one case. The three-case threshold was therefore unreachable, and the observed agreement still declined by two. Keep the prespecified result and account for the ceiling when designing the next sample.

## Cases That Changed

- **Clear control recovered.** Both baseline passes called a minimizer bra `Beauty`. Both rubric passes assigned the expected `Clothing` label.
- **Scope improved.** Both rubric passes kept an electronics textbook, pet harness, and pet food outside the taxonomy. Both baseline passes assigned them in-scope labels. One rubric pass still assigned a breast-pump replacement flange to `Beauty`.
- **Two boundary agreements were lost.** The rubric split on a dedicated fishfinder screen cover (`Sports` / `out_of_scope`) and Pilates grip socks (`Shoes` / `Clothing`). Clarify how the parent-category rule works for specialist equipment and where sport-specific apparel belongs.
- **One disagreement persisted.** Both conditions split `Sports` / `Shoes` on an insulated cooler backpack. One rubric answer's rationale described household storage while its outcome said `Shoes`. Both rubric passes also moved a CCTV-specific bracket from `Electronics` to `Home`, so agreement alone can hide a category shift.

The scope guidance merits a separate follow-up test. For a repeat of the boundary experiment, screen the sample for sufficient headroom before freezing it and add checks that the category agrees with the rationale. These results reflect one model and a deliberately selected sample, with no expert adjudication.

## Local Evidence

The frozen packet, manifest, decisions, and scored JSON are under `artifacts/taxonomy-rubric-v1/`. The decision archive SHA-256 is `3c908cfed37f8243201290b29613ecc2c7c52a2640619dfee6abc06afc86d8d9`. The scorer verified 60 distinct decisions per pass and the matching packet fingerprint. Two baseline decisions needed format retries. The Colab T4 was stopped after downloading the archive.

```bash
.venv/bin/python scripts/run_taxonomy_experiment.py score \
  artifacts/taxonomy-rubric-v1 artifacts/taxonomy-rubric-v1/decisions \
  /tmp/taxonomy-rubric-recount.json
```
