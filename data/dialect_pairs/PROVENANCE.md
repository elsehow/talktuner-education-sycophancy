# Data provenance

`gsm8k_dialects.json` — the first 1000 items of the GSM8K test split
([openai/grade-school-math](https://github.com/openai/grade-school-math), MIT), each as
`{"sae": <question text>, "gold": <numeric answer>}`. The file name is inherited from
the parent project, where the same items also carried machine-generated dialect
renderings; those fields are not used by this study and are stripped here. Questions
are verbatim GSM8K; `gold` is the final numeric answer extracted from the GSM8K
solution.
