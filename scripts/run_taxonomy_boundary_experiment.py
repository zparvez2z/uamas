"""Compare accessory guidance with the frozen craft-component boundary."""

from pathlib import Path

from run_accessory_scope_experiment import PROTOCOL as ACCESSORY
from run_scope_experiment import ScopeProtocol, main


CURRENT = ACCESSORY.prompts["accessory_scope"]
CRAFT_BOUNDARY = (
    "Materials, components, patterns, embellishments, and kits sold primarily "
    "to make or decorate a product are out_of_scope. A finished item ready "
    "for its intended use remains eligible for its own category. For example, "
    "loose flowers marketed as DIY headband supplies are out_of_scope, and a "
    "finished headband ready to wear is Clothing. General household storage "
    "remains eligible for Home when marketed to crafters. Use unresolved "
    "when the listing does not establish whether the offer is for supplies "
    "or a finished product."
)
PROTOCOL = ScopeProtocol(
    name="uamas-taxonomy-boundary-v1",
    in_scope={
        "Clothing": {"Clothing_Shoes_and_Jewelry": (11, 29, 47, 96)},
        "Home": {
            "Arts_Crafts_and_Sewing": (2, 61),
            "Baby_Products": (42, 70),
            "Home_and_Kitchen": (6, 12, 18, 31),
        },
    },
    out_of_scope={
        "Arts_Crafts_and_Sewing": (6, 8, 12, 15, 17, 19, 51, 59),
        "Baby_Products": (40, 66),
        "Pet_Supplies": (13, 27),
    },
    prompts={
        "accessory_scope": CURRENT,
        "frozen_boundary": f"{CURRENT}\n\n{CRAFT_BOUNDARY}",
    },
    group_size=12,
    prior_packets=(
        *ACCESSORY.prior_packets,
        Path("artifacts/taxonomy-accessory-scope-v1"),
    ),
)


if __name__ == "__main__":
    main(PROTOCOL)
