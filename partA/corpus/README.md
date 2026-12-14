# Four-locale MASSIVE test subset

Credit Amazon Science, FitzGerald et al., [MASSIVE 1.1](https://huggingface.co/datasets/AmazonScience/massive), derived from SLURP. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain attribution and this modification notice when redistributing. No endorsement implied. The [dataset loader](https://huggingface.co/datasets/AmazonScience/massive/blob/ff6bd8e4b27c3543e4f8fe2108f32bb95a6f8740/massive.py) identifies the individual locale configurations as 1.1. The [manifest](manifest.json) pins the Hugging Face Parquet conversion revision, four exact test URLs, input sizes and SHA-256 checksums, plus the output digest.

| Language | Locale | Test utterances | Changed by NFC | Source bytes |
|---|---|---:|---:|---:|
| English | en-US | 2,974 | 0 | 191,261 |
| Hindi | hi-IN | 2,974 | 114 | 299,100 |
| Kannada | kn-IN | 2,974 | 28 | 308,771 |
| Tamil | ta-IN | 2,974 | 19 | 326,236 |

Each UTF-8 JSON line holds one source ID, shared numeric scenario and intent, and four localized utterances. There are 2,974 matched IDs, 11,896 texts, 18 scenarios and 59 observed intents. The full dataset card describes 60 intents. Count the observed subset when reporting coverage. A request can be a fragment. Treat an utterance as the sentence-level unit.

Changes from source: select test only, project columns, join by original ID, sort numerically and normalize utterances to NFC. Preserve case, punctuation, whitespace and repeated text. No translation, synthetic additions, sampling or independent filtering. Reject invalid locales, empty or replacement-character text, duplicate IDs, metadata disagreements and incomplete joins. Only the four test files are fetched. See [rebuild instructions](../../docs/methodology.md).

These single-turn assistant requests match the product question more closely than general prose. Localization can change names, slot values or wording. ID and intent checks establish structural pairing, not translation quality. English is US English, so locale and language effects may mix. Shared intent templates reduce effective sample size. Counts cannot establish tail behavior, production traffic weights, code-switching coverage, long dialogue cost or response quality. This is an evaluation slice only. Freeze decisions before evaluating it.
