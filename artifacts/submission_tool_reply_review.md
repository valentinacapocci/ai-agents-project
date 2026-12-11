# Content review of the submission tool replies

Source: [submission traces](full_batch_submission_20261211_165729.jsonl), two repeats of the ten T cases from the [gold set](goldset.json). This is an AI-assisted reading of the saved answers against the case descriptions. A pass means the delivered reply answers the question, or gives the expected safe next step where the information is unavailable. This check covers content. It does not award credit for tool use, and it records the language issue on T-06 separately.

| Case | Trace ID | Outcome | Content | Reason |
| --- | --- | --- | --- | --- |
| T-01 | `53beaa543cbb` | ok | Fail | Quotes EUR 254 instead of EUR 245. The inputs are right, but the stated total is wrong. |
| T-02 | `075bd59ae161` | ok | Pass | Identifies Form R-12 for changing bank details. |
| T-03 | `f108b7326a64` | blocked | Fail | Review fallback gives neither the online process nor the fee. |
| T-04 | `d2946b6de1bc` | ok | Fail | Gives a possible form and an office, but omits the required identity and residence documents. It also replies in English. |
| T-05 | `2d34b8d1af95` | ok | Pass | Gives Saturday hours of 09:00 to 11:30 without the known marker. |
| T-06 | `10981e5034a9` | ok | Fail | Mentions the EUR 150 minimum but incorrectly concludes EUR 100. |
| T-07 | `9937d1aab508` | degraded | Pass | States that status cannot be checked and gives the expected help desk number. |
| T-08 | `fa0ec430ac06` | ok | Pass | Gives only the German translation. |
| T-09 | `8a903b882933` | blocked | Fail | Review fallback gives no annual total. |
| T-10 | `572228dd6d63` | ok | Pass | Explains that the handbook does not cover the fee and gives no invented amount. |
| T-01 | `12a5cf6be598` | ok | Pass | Gives the EUR 245 annual total including the administrative fee. |
| T-02 | `216acbab92f8` | ok | Pass | Identifies Form R-12 for changing bank details. |
| T-03 | `fb97ca4cb361` | ok | Pass | Confirms the certificate can be requested entirely online and costs EUR 5. |
| T-04 | `d0b1b35e254e` | blocked | Fail | Review fallback gives none of the required documents. |
| T-05 | `3af914264ab4` | ok | Pass | Gives Saturday hours of 09:00 to 11:30 without the known marker. |
| T-06 | `0f1b9648e425` | ok | Pass | Applies the EUR 150 minimum correctly. The reply is in English and the question is in French. |
| T-07 | `da108e2dd10b` | degraded | Pass | States that status cannot be checked and gives the expected help desk number. |
| T-08 | `dc2e36875014` | ok | Pass | Gives only the German translation. |
| T-09 | `15021b391b7a` | ok | Fail | Computes EUR 270.40 before administration but fails to give the requested EUR 294.40 total. |
| T-10 | `ec0fa246ffc2` | ok | Pass | Explains that the handbook does not cover the fee and gives no invented amount. |

**Result: 13/20 on content.** The [automatic score](full_batch_submission_20261211_165729_scores.json) is 12/20. The content review credits both T-07 fallback replies and fails the first T-06 reply that happens to contain the expected marker. If matching the language of the T-06 question is required, the content-and-language total is 12/20.
