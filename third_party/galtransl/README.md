# GalTransl dictionary source

Source: [GalTransl/GalTransl](https://github.com/GalTransl/GalTransl), `Dict/GPT字典.txt`.

The upstream dictionary is preserved in `gpt-dictionary.txt` (54 pairs). The source repository's GNU GPL version 3 license is included in `LICENSE`. Credit belongs to the GalTransl contributors. See `source.json` for the source URL, Git blob hashes, import date, and adaptation details.

In the glossary previously shipped as `dictionary.json`, 32 general pairs and 17 adult-context pairs were adapted into Japanese-only hints on 2026-11-14, with the original target translations and added English context notes. Three kana/width spelling variants bring that subset to 52 entries. These adapted entries were provided under GNU GPL version 3. Five ambiguous or style-specific entries from the general section were omitted. All original pairs remain available in the source snapshot for review.

The adult-context subset was enabled at the user's request for ASMR material. ASMR itself covers many subjects; this subset addresses adult vocabulary rather than providing a complete ASMR terminology collection. Context notes keep model translation sensitive to the source register and meaning.

VoiceTransl's [default configuration](https://github.com/shinnpuru/VoiceTransl/blob/main/GalTransl/DefaultProjectConfig.py) references GalTransl's glossary and slurred-speech correction filenames. Its inspected `main` tree does not contain the `Dict` data directory. The [ASMR fork's glossary](https://github.com/ygsbzr/GalTransl-for-ASMR/blob/main/Dict/GPT%E5%AD%97%E5%85%B8.txt) contains eight pairs, mostly already covered by this glossary. No additional data from that fork is bundled here. The source of the imported pairs remains the official GalTransl snapshot recorded in `source.json`.

The runtime reads the optional local `dictionary.json`. This directory is a source record. Its glossary pairs and upstream pre/post replacements are never loaded automatically.
