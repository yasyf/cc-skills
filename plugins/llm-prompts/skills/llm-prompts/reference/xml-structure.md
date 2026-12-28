# XML tag structure

XML tags constrain structure without constraining reasoning, and outperform JSON/YAML for organizing a prompt. Use descriptive, self-documenting tag names: `<instruction>`, `<context>`, `<output_format>`, `<examples>`, `<success_criteria>`, `<filtering_criteria>`, `<preferred_patterns>`, `<key_constraints>`.

Self-check criteria state the test declaratively rather than as a step-by-step script:

```text
<merge_test>
Two claims describe the same fact when they would produce the same headline.
Same headline, different wording → merge. Two headlines → keep separate.
</merge_test>
```
