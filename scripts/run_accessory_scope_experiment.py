"""Compare existing scope guidance with a clarification for baby and pet accessories."""

from pathlib import Path

from run_scope_experiment import PROMPTS, ScopeProtocol, main


CURRENT = PROMPTS["scope_only"]
CLARIFICATION = (
    "For an item designed specifically to attach to, replace a part on, protect, "
    "or carry an out-of-scope product, assign out_of_scope when that dedicated "
    "use is clear. A cover made only for a pacifier and a tool designed only "
    "to groom a pet are out_of_scope even when they resemble household or "
    "personal-care goods. An item designed for general human use or general "
    "household use remains eligible when it is child-sized, marketed for a "
    "nursery, or decorated with an animal theme. A nursery laundry hamper "
    "with general storage uses can be Home. A baby soap used for human "
    "personal care can be Beauty. Apply unresolved only when the text does "
    "not establish the product or its intended use well enough to decide scope."
)
PROTOCOL = ScopeProtocol(
    name="uamas-accessory-scope-v1",
    in_scope={
        "Beauty": {"Baby_Products": (41,)},
        "Clothing": {"Baby_Products": (9, 11), "Clothing_Shoes_and_Jewelry": (39,)},
        "Home": {"Baby_Products": (10, 21, 25, 33, 36, 39, 43), "Home_and_Kitchen": (26,)},
    },
    out_of_scope={
        "Baby_Products": (16, 28, 34, 37, 46, 55),
        "Pet_Supplies": (4, 5, 16, 20, 38, 43),
    },
    prompts={"scope_only": CURRENT, "accessory_scope": f"{CURRENT}\n\n{CLARIFICATION}"},
    group_size=12,
    prior_packets=(
        Path("artifacts/taxonomy-rubric-v1"),
        Path("artifacts/taxonomy-scope-v1"),
    ),
)


if __name__ == "__main__":
    main(PROTOCOL)
