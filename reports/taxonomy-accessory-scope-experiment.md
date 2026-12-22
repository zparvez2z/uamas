# Baby and Pet Accessory Scope Experiment

On 2026-12-22, we tested a focused clarification to the [scope-only prompt](taxonomy-scope-experiment.md). The clarification covers products dedicated to an out-of-scope use, such as a pet harness, and general-purpose goods marketed to the same audience, such as a nursery storage hamper.

## Protocol

- The curated sample contains 12 dedicated baby or pet products and 12 in-scope lookalikes. The references were assigned from listing text before inference. The sample targets the accessory boundary and does not estimate the error rate of a live catalog. [Pinned public metadata](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e/raw/meta_categories)
- The duplicate screen used source IDs, normalized titles, exact substantial descriptions, and near-matching titles against all four project splits, the 92 listings from the two previous experiments, and the new batch. It can miss product variants with different wording.
- The control uses the prior scope-only prompt. The treatment adds the accessory clarification. The same pinned Qwen 3.5 9B checkpoint, NF4 configuration, sampling settings, and matched seeds ran on a Colab T4. Each decision used a fresh context. The blind packet contained title and description while the expected labels and scoring criteria stayed in a separate local manifest. Its SHA-256 is `9227d07b19e3e382263818b8972304517716ab0339a1f2fedf19ad36a05be20a`. [Runner](../scripts/run_accessory_scope_experiment.py)
- In each paired pass, the treatment must force strictly fewer out-of-scope items into the taxonomy, cause no additional false exclusions, and cause no additional unresolved decisions in either scope group. Exact category matches on the in-scope controls are a secondary metric.

## Results

The four passes yielded 96 valid decisions. **The clarification met two of three criteria and did not advance to a queue trial.** Values are paired by seed, with pass 1 followed by pass 2.

| Metric | Current scope prompt | Accessory clarification | Criterion |
|---|---:|---:|---|
| Out-of-scope items forced into a category | 1/12, 1/12 | 0/12, 0/12 | Pass |
| In-scope items incorrectly excluded | 1/12, 1/12 | 0/12, 0/12 | Pass |
| Unresolved out-of-scope items | 0/12, 0/12 | 0/12, 0/12 | Pass |
| Unresolved in-scope items | 0/12, 0/12 | 1/12, 0/12 | Fail |
| Exact in-scope category matches | 9/12, 9/12 | 10/12, 10/12 | Secondary |

- Both revised passes correctly excluded a breastmilk cooler designed to carry feeding supplies. The current prompt assigned it `Shoes` in both passes.
- Both revised passes classified baby soap as `Beauty` after the current prompt excluded it. Baby soap appears as an example in the clarification, so this case shows the model followed that example and offers limited evidence about other personal-care products.
- The new unresolved result came from a listing for craft flowers sold as headband supplies. Its `Clothing` reference is provisional and depends on whether the taxonomy includes craft components intended for clothing accessories. The current prompt classified it as `Beauty` in both passes.
- Both prompts assigned the same incorrect categories (`Shoes`, then `Sports`) to a children's water bottle. The scope change left that category error in place.

The revised prompt resolved the dedicated-use cases in this sample. Its effect on in-scope ambiguity still needs assessment. A repeat should define whether standalone craft components are in scope before labeling new controls. The results reflect two sampling passes of one model and a deliberately selected set with provisional references.

## Local Evidence

The packet, manifest, 12 decision checkpoints, and scored results are saved under `artifacts/taxonomy-accessory-scope-v1/`. The decision archive SHA-256 is `3398a29512597890f15d8967325ba94fdadde7e32d4d3ab0d2c37a5b7a0f61d2`. Two current-prompt decisions used a format retry. The revised condition ran first because the blind packet stores keys in alphabetical order. The T4 was stopped after retrieving the checkpoints.

```bash
.venv/bin/python scripts/run_accessory_scope_experiment.py score \
  artifacts/taxonomy-accessory-scope-v1 artifacts/taxonomy-accessory-scope-v1/decisions \
  /tmp/taxonomy-accessory-scope-recount.json
```
