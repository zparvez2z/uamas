# Frozen Taxonomy Boundary Experiment

The [accessory experiment](taxonomy-accessory-scope-experiment.md) flagged a pack of craft flowers as unresolved. Its provisional reference treated the flowers as Clothing. The [frozen taxonomy](../docs/catalog-taxonomy-v1.md) treats standalone craft materials, components, and kits as outside scope and ready-to-use products by their function.

## Protocol

- The sample has 12 in-scope listings and 12 out-of-scope listings. It includes finished headbands and household organizers, standalone craft supplies, and dedicated baby or pet accessories. References were assigned from listing text before inference. The focused sample is drawn from [pinned public catalog metadata](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/2b6d039ed471f2ba5fd2acb718bf33b0a7e5598e/raw/meta_categories).
- The duplicate screen compared source IDs, normalized titles, substantial descriptions, and near-matching titles within the sample, against the four project splits, and against the 116 listings in the three earlier experiments. Product variants with different wording may escape detection.
- The control uses the previous accessory prompt. The treatment adds the craft-component and finished-product boundary from the specification. Both conditions use the same pinned Qwen 3.5 9B checkpoint with 4-bit NF4 on a Colab T4, with two independently seeded passes and matched seeds across conditions. Each decision uses fresh context and only the title, description, and assigned prompt.
- Advancement requires strictly fewer out-of-scope items forced into a category in each paired pass. False exclusions and unresolved outcomes must not increase in either pass. Unresolved outcomes are checked separately within each scope group. Exact category matches on in-scope controls are a secondary metric.
- The blind packet was frozen at SHA-256 `93b2a199a44bd3cea0f3285f6b2f50cc5139aad0013d90c4d381977ca0171b25`. References and criteria were stored separately. [Runner](../scripts/run_taxonomy_boundary_experiment.py)

## Results

The revised prompt passed all three advancement criteria across 96 decisions. Entries show pass 1 and pass 2 for the same listings and matched seeds.

| Metric | Accessory prompt | Frozen boundary |
|---|---:|---:|
| Out-of-scope listings forced into a category | 3/12, 3/12 | 0/12, 0/12 |
| In-scope listings falsely excluded | 2/12, 2/12 | 2/12, 2/12 |
| Unresolved out-of-scope listings | 2/12, 0/12 | 0/12, 0/12 |
| Unresolved in-scope listings | 0/12, 0/12 | 0/12, 0/12 |
| Exact in-scope category matches | 9/12, 9/12 | 10/12, 9/12 |

Both revised passes correctly excluded ruffle yarn, a DIY iron-on patch, and fabric fuse tape. A soap-making kit and costume sewing patterns went from unresolved in one pass to out of scope in both. The insulated food jar and swaddle blanket were falsely excluded in every pass. The false-exclusion gate measured change from the prior prompt, so those persistent errors are compatible with a pass.

This result supports a review-queue shadow trial that records proposed decisions alongside the existing workflow. In-scope false exclusions remain an important outcome to check before using the prompt to change routing. The sample was drawn for boundary testing and the reference labels are based on listing text.

## Reproduction

The initial Colab launch missed the shared script directory on its import path. The corrected launch completed all four passes with zero format retries. All 12 checkpoints were downloaded before stopping the T4. The archive SHA-256 is `cf23d8d19685b4467cb587b2e6eff0b94395e08645bb1c5561e5abdf387b9991`.

```bash
.venv/bin/python scripts/run_taxonomy_boundary_experiment.py score \
  artifacts/taxonomy-boundary-v1 artifacts/taxonomy-boundary-v1/decisions \
  /tmp/taxonomy-boundary-recount.json
```
