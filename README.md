# priorart-gate

![CI](https://github.com/izaakdias/priorart-gate/actions/workflows/ci.yml/badge.svg)

Says how each prior-art search result can be used, per patent office, before anyone spends time reading it.

```bash
python gate.py                  # summary
python gate.py US11379593B2     # one patent, line by line
```

## Why

A similarity search ranks by text, not by law. The usual fix is to keep only documents published before the priority date. That hides documents **filed earlier but published later**, which can still be cited, and the answer depends on the office:

| Filed earlier, published later | EPO | US |
|---|---|---|
| EP document | novelty only | not on its own |
| WO document | novelty only, if it entered the European phase | novelty and obviousness, if it designates the US |
| US document | not on its own | novelty and obviousness |

## Result

25 US patents drawn at random, with the 401 "similar documents" that Google Patents lists for them.

- 119 were published before the priority date.
- **41 more can be cited in at least one office, and a "published before" filter hides them.** They affect 17 of the 25 patents.
- For those 41, the answer differs between the EPO and the US.
- 51 share the patent's family or its priority date, so they need a double-patenting check rather than a novelty one.
- 2 had no date and go to a person.

"Similar documents" is not a prior-art search, so these numbers show the size of the date problem, not how good any search product is.

## Design decisions

- **One answer per office.** A single "usable" label would be wrong in one of the two places for 41 documents.
- **Rules as a table with one test per case.** An attorney can review the cases in `test_gate.py` without reading the rest.
- **Missing data goes to a person.** `check` is a result, not an error.
- **Dates first, text later.** Dates are cheap and certain, so they should run before any model reads a document.

## Limits

Triage, not legal advice; no patent attorney has reviewed the rules yet. It ignores grace periods, whether a priority claim is valid, common ownership and US law before 16 March 2013. A Chinese document may have a US or EP equivalent that can be cited, and this does not look for it.

Rules used: EPC Art. 54(3) and 56; 35 USC 102(a)(2) and 103.

## Development

Python 3.11 or later, no runtime dependencies.

```bash
pip install pytest ruff
pytest
```
