"""Write one Markdown file for checking the generated CTS tests by hand.

For each test in mutation_tests.csv (or the mutants given), it shows:
  - the mutated location and what the mutation changes (from a mutant_locations.py file);
  - the shader, the input and the expected output with their decoded comments, as in the spec;
  - what the mutant wrote instead (from the export's info.json);
  - a checklist.

Usage (host, from the repo root):
  python3 src/cts_lab/review_tests.py --cts /data/dev/cts-pr \\
      --locations results/reduce/cts-pipeline/review_mutants.txt > review.md
"""

import argparse
import csv
import json
import re
from pathlib import Path

SPEC_DIR = "src/webgpu/shader/execution/mutation/mesa"


def blocks(path: Path) -> dict:
    out = {}
    if path and path.exists():
        for m, b in re.findall(r"^=== (\d+) ===\n(.*?)(?=^=== |\Z)", path.read_text(), re.M | re.S):
            out[m] = b.strip()
    return out


def entries(cts: Path) -> dict:
    """{test name: (spec file, entry text)}"""
    out = {}
    for w in ("no_input", "uniform_input"):
        spec = (cts / SPEC_DIR / f"{w}.spec.ts").read_text()
        starts = [(m.group(1), m.start()) for m in re.finditer(r"^  (shader_[0-9a-f]+): \{\n", spec, re.M)]
        close = spec.find("\n};\n", starts[-1][1]) if starts else -1
        for i, (n, s) in enumerate(starts):
            e = starts[i + 1][1] if i + 1 < len(starts) else close
            out[n] = (w, spec[s:e])
    return out


def buffers(text: str):
    """(key, comment, values) for `input` and `expectedOutput` in an entry, read line by line."""
    after = text[text.index("`,\n", text.index("code: `")) + 3:].splitlines()
    out, comment, key, vals = [], [], None, ""
    for line in after:
        st = line.strip()
        if key is None:
            m = re.match(r"(input|expectedOutput): \[(.*)$", st)
            if st.startswith("//"):
                comment.append(st[2:].strip())
            elif m:
                key, rest = m.group(1), m.group(2)
                vals = rest
                if "]," in rest:
                    vals, _, trail = rest.partition("],")
                    if trail.strip().startswith("//"):
                        comment.append(trail.strip()[2:].strip())
                    out.append((key, " ".join(comment), vals.strip()))
                    key, comment = None, []
        else:
            if st.startswith("],"):
                trail = st[2:].strip()
                if trail.startswith("//"):
                    comment.append(trail[2:].strip())
                out.append((key, " ".join(comment), re.sub(r"\s+", " ", vals).strip().rstrip(",")))
                key, comment, vals = None, [], ""
            else:
                vals += " " + st
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mutants", nargs="*", help="only these mutants (default: all in --tests-csv)")
    p.add_argument("--cts", type=Path, required=True)
    p.add_argument("--tests-csv", type=Path, default=Path("mutation_tests.csv"))
    p.add_argument("--locations", type=Path, help="mutant_locations.py output for these mutants")
    p.add_argument("--submission", type=Path, default=Path("results/reduce/submission"))
    args = p.parse_args()

    rows = list(csv.DictReader(args.tests_csv.open(newline="")))
    rows = [{k: v.strip() for k, v in r.items()} for r in rows]
    if args.mutants:
        rows = [r for r in rows if r["mutant"] in args.mutants]
    locs = blocks(args.locations)
    ents = entries(args.cts)

    print(f"# Checking {len(rows)} generated tests by hand\n")
    print("For each test: (1) the comments match the bytes and the struct layout; (2) working through "
          "the shader by the WGSL spec gives the expected output; (3) nothing depends on behaviour the "
          "spec leaves open (out-of-bounds indices, overflow in f32, NaN, uninitialised values).\n")
    print("| # | Test | Mutant | Location | Lines |\n|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        e = ents.get(r["test"])
        n = len(re.search(r"code: `(.*?)`", e[1], re.S).group(1).strip("\n").splitlines()) if e else "?"
        print(f"| {i} | [`{r['test']}`](#{r['test']}) | {r['mutant']} | `{Path(r['file']).name}:{r['line']}` | {n} |")

    for i, r in enumerate(rows, 1):
        m, t = r["mutant"], r["test"]
        print(f"\n---\n\n## {i}. {t}\n")
        print(f"Mutant {m}, `{r['file']}`, line {r['line']}, in `{r['spec']}`.\n")
        if m in locs:
            print("**Mutation**\n\n```\n" + locs[m] + "\n```\n")
        else:
            print("**Mutation:** not in the locations file.\n")
        if t not in ents:
            print(f"**Not found in the spec files.**")
            continue
        w, text = ents[t]
        code = re.search(r"code: `(.*?)`", text, re.S).group(1).strip("\n")
        print("**Shader**\n\n```wgsl\n" + code + "\n```\n")
        print("**Buffers, as in the spec**\n\n```")
        for key, comment, values in buffers(text):
            print(f"{key}: {comment}\n  bytes [{values}]")
        print("```\n")
        info = args.submission / m / "info.json"
        if info.exists():
            d = json.loads(info.read_text()).get("differences", [])
            if d:
                print("**What the mutant wrote instead**\n")
                print("| Buffer | Byte offset | Expected | Mutant |\n|---|---|---|---|")
                for x in d:
                    print(f"| {x.get('buffer')} | {x.get('offset')} | {x.get('expected_as', x.get('expected'))} "
                          f"| {x.get('mutant_as', x.get('mutant'))} |")
                print()
        print("**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  "
              "[ ] no unspecified behaviour\n")


if __name__ == "__main__":
    main()