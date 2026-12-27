"""Optional, conservative text matches to the pending draft-two readings.

One bounded group at a time. Neither constructs nor writes a revised manuscript.
"""
from dataclasses import dataclass
from itertools import product

from check_bibliography import require
from check_rehearsal import Review, layers
from pdf_layers import compact


def projected(text):
    # The edits here use these characters to mark table cells and line breaks.
    # Literal vertical bars in the untouched surrounding text remain intact.
    return compact(text).replace("｜", "").replace("↵", "")


def alternatives(raw, operations):
    edits = []
    for op in operations:
        a, b = projected(op.old), projected(op.new)
        require(raw.count(a) == 1 if a else op.code.startswith("ROW-"), op.code)
        require(a != b and b, op.code)
        edits.append((raw.index(a), len(a), b, op.code))
    require(all(i + w <= j for (i, w, _, _), (j, *_) in zip(edits, edits[1:])), "overlap")
    choices = {}
    for mask in product((False, True), repeat=len(edits)):
        selected = [edit for edit, use in zip(edits, mask) if use]
        result = raw
        for i, n, new, _ in reversed(selected):
            result = result[:i] + new + result[i+n:]
        require(result not in choices, "indistinguishable local readings")
        choices[result] = tuple(row[3] for row in selected)
    return choices


@dataclass
class Group:
    keys: list
    left: str
    right: str
    choices: dict

    def match(self, text):
        # Multiple candidates, repeated contexts or a changed anchor all need human review.
        found = []
        for phrase, codes in self.choices.items():
            needle = self.left + phrase + self.right
            pos = text.find(needle)
            if pos >= 0:
                if found or text.find(needle, pos+1) >= 0:
                    return None
                found.append(codes)
        return found[0] if found else None


def groups_for(ref):
    spans, trial = layers(Review())
    keys = ref.keys

    def anchor(i, step):
        result = ""
        while 0 <= i < len(keys) and keys[i] not in spans and len(result) < 80:
            result = ref.text[i] + result if step < 0 else result + ref.text[i]
            i += step
        return result[-80:] if step < 0 else result[:80]

    i = 0
    while i < len(keys):
        if keys[i] not in spans:
            i += 1
            continue
        j, parts = i, []
        while j < len(keys) and keys[j] in spans:
            key = keys[j]
            local = alternatives(ref.text[j], spans[key])
            last = next(reversed(local))
            display = compact(trial[key]).replace("│", "").replace("〔空〕", "")
            require(projected(last) == projected(display), (key, "display projection"))
            parts.append(local)
            j += 1
        variants = {}
        for combination in product(*(row.items() for row in parts)):
            text = "".join(pair[0] for pair in combination)
            require(text not in variants, (keys[i:j], "ambiguous boundary"))
            variants[text] = tuple(code for pair in combination for code in pair[1])
        yield Group(keys[i:j], anchor(i-1, -1), anchor(j, 1), variants)
        i = j


def match_readings(ref, text):
    result = dict(original=[], candidates=[], unresolved=[])
    for group in groups_for(ref):
        found = group.match(text)
        if found is None:
            result["unresolved"].append(group.keys)
        elif not found:
            result["original"].append(group.keys)
        else:
            result["candidates"].append(dict(locations=group.keys, codes=found))
    return result
