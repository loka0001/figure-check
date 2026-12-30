# figure-check

Check that every figure in an AI-written report can be found in its sources, in English and Arabic.

A model can write a report that reads well and holds a number that nobody can trace. This tool takes the report and its sources, and sorts each figure into one of three groups:

- **found**: a source has it, or a more exact version of it. "57.9 million" matches "57,912,000", but not the other way round.
- **calculated**: two figures in one source give it, such as a 20% rise. The tool says which two, so that a person can confirm it.
- **not found**: no source supports it.

## Example

The demo holds a made-up report with 11 figures, three made-up sources in two languages, and three planted mistakes. It finds all three.

```
$ uv run python -m examples.demo
found      57.9 million  accounts.txt
calculated 20%           change from 48,260,000 to 57,912,000
found      ١٫٨ مليار     ministry_ar.txt
not found  ٤٣٪
not found  34.1 million
not found  87%
...
3 of 11 figures have no source.
```

```python
from figure_check import check

for finding in check(report_text, {"survey.txt": survey_text}):
    print(finding.status, finding.figure.text, finding.how or finding.sources)
```

## Limits

- It checks figures, not meaning. A real figure used for the wrong thing still counts as found.
- It reads digits, not numbers written as words, and it doesn't convert currencies or units.
- A calculated match can be a coincidence, so someone should confirm it.
- Plain years are skipped in the report.

It has no dependencies and calls no model. Built with AI assistance. MIT licence.
