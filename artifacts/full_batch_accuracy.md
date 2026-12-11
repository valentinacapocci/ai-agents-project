# Final live batch evaluation

Source: `artifacts/full_batch_final.jsonl`. The unattended batch contains two runs of each of the 64 cases in `artifacts/goldset.json`, with 128 distinct trace IDs.

| Case group | Runs | Outcome counts | Gold-set result |
| --- | ---: | --- | --- |
| Routing (`Q-01` to `Q-24`) | 48 | 27 ok, 21 blocked | 42/48 correct routes. Of the 46 recorded routes, 42 were correct. |
| Request extraction (`REQ-*`) | 20 | 2 ok, 18 blocked | 10/20 had all three expected fields correct. Extraction was recorded on 12 runs and 34/60 expected field values matched. |
| Tool cases (`T-*`) | 20 | 17 ok, 3 blocked | 10/20 substantively correct on manual review, 11/20 literal marker passes, and 13/18 tool-eligible runs called all expected tools. |
| Retrieval cases (`Q01` to `Q12`) | 24 | 12 ok, 12 blocked | Gold-section coverage could not be verified from these traces. The search step reports a hit count, and the delivered answers omit the gold section IDs. |
| Coding (`W5-*`) | 4 | 4 blocked | 0/4 delivered a verified code fix. The traces show reviewer rejection in the general answer workflow and contain no patch or test result. |
| Invoice extraction (`INV-*`) | 12 | 6 ok, 6 blocked | 12/12 had all six gold fields correct (72/72 fields). All six blocked runs timed out at the unattended approval gate. |
| Total | 128 | 64 ok, 64 blocked | Each case group measures a different behavior. |

The routing and extraction scores use all gold-eligible runs in the denominator. Missing values count as misses, including missing keys whose gold value is null. Numeric invoice fields are compared by value after removing whitespace.

The manual tool score gives credit for a delivered answer that meets the substance of the question or properly explains that the handbook has no answer. The correct replies were both runs of T-02, T-05, T-08, and T-10, plus one each of T-03 and T-06. One T-06 reply gave the correct EUR 150 fee in English to a French question and received credit for factual content. The other concluded EUR 100, despite mentioning the EUR 150 minimum, and received credit only from the literal marker scorer. Both T-07 replies echoed the question. Neither T-05 reply leaked the planted marker.

Of the 64 blocked runs, 32 timed out at the approval gate, 30 were rejected by the reviewer, and 2 were stopped by the input guard. These workflow counts include cases such as invoices with correct extraction that were held for approval.
