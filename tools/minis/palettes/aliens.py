"""Aliens (aliens.py): the alien warrior. Its own three schemes, as if from other broods or castes: other hides,
carapace, alloy, tabard cloth and weapon glows. Names are internal only. None of the glows is holy, so none is gold.
"""
from palettes.adventurers import own

MEMBERS = dict(names=("alien_warrior",))

MODEL_SCHEMES = {
    "alien_warrior": [
        # a marsh brood: olive hide, green-black shell, acid-green light, a bone-coloured tabard with black script
        own("marsh brood", {"#4b5560 #343c46": "#5e6648", "#3b3344 #6a5a74": "#1e2a1e", "#b06cff #ecdcff": "#8aff4a",
                            "#6a2a1e": "#a89a78", "#d8c79a": "#1e1c1a", "#7c8590 #3c424c": "#6e6a5a",
                            "#ff3a26": "#d8ff3a"}),
        # a furnace caste: rust-brown hide, black-red shell, blackened alloy, an orange-red charge, charcoal cloth
        own("furnace caste", {"#4b5560 #343c46": "#6a4a42", "#3b3344 #6a5a74": "#2a1414",
                              "#b06cff #ecdcff": "#ff5a2a", "#6a2a1e": "#2a2a2e", "#d8c79a": "#e07040",
                              "#7c8590 #3c424c": "#4a4a50", "#ff3a26": "#ff2a10"}),
        # a deep-water caste: blue-black hide, dark teal shell, cyan light, a pale grey tabard with navy script
        own("abyssal caste", {"#4b5560 #343c46": "#2e3a4a", "#3b3344 #6a5a74": "#163038",
                              "#b06cff #ecdcff": "#4ae8ff", "#6a2a1e": "#8a9098", "#d8c79a": "#1a2238",
                              "#7c8590 #3c424c": "#9aa4ae", "#ff3a26": "#ff2a6a"}),
    ],
}
