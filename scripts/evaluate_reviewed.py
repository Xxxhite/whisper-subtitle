"""Compare task snapshots against explicitly selected human-reviewed cues."""
import argparse
import json
from pathlib import Path
import re
import unicodedata


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize(text):
    # Compare spelling independently of space, punctuation and digit width.
    return "".join(char for char in unicodedata.normalize("NFKC", text)
                   if not char.isspace() and not unicodedata.category(char).startswith("P"))


def stage_rows(task, stage):
    if stage == "raw":
        if "raw_segments" not in task:
            raise ValueError("Raw ASR was not captured in this task. Select an explicit pre-review snapshot with stage 'asr'.")
        return task["raw_segments"]
    if stage == "asr":
        return task["segments"]
    rows = []
    for row in task["segments"]:
        fragment = row.get("translation_fragment", {})
        if row.get("audio_review", {}).get("status") == "omitted" or fragment.get("mode") == "omit":
            continue
        start, end = row.get("reviewed_speech_span") or (row["start"], row["end"])
        rows.append({**row, "text": row.get("translation_text", row["text"]),
                     "start": fragment.get("start", start), "end": fragment.get("end", end)})
    return sorted(rows + task.get("reviewed_gaps", []), key=lambda row: (row["start"], row["end"]))


def evaluate(cue, rows, stage):
    kind = cue.get("kind", "text")
    speech_span = cue.get("speech_span")
    if kind in {"gap", "speech", "no_speech"}:
        span = [cue["start"], cue["end"]]
        if kind != "no_speech":
            speech_span = span
    else:
        span = speech_span or cue.get("match_span")
    if span:
        start, end = span
        matched = [row for row in rows if row["text"]
                   and min(end, row["end"]) - max(start, row["start"]) >= .02]
    else:
        matched = [row for row in rows if row["text"] and row["id"] == cue["id"]]
    result = {"kind": kind, "span": span, "matched_by": "time" if span else "id",
              "candidates": [{key: row[key] for key in ("id", "start", "end", "text", "zh") if key in row}
                             for row in matched]}
    if kind == "no_speech":
        result["candidate_in_no_speech"] = bool(matched)
    if "source" in cue:
        text = "".join(row["text"] for row in matched)
        result["source_exact"] = normalize(text) == normalize(cue["source"])
        result["required_terms"] = {term: normalize(term) in normalize(text) for term in cue.get("required_terms", [])}
        if "numbers" in cue:
            result["digit_sequence"] = re.findall(r"[0-9]+", unicodedata.normalize("NFKC", text))
            result["digit_sequence_matches"] = result["digit_sequence"] == [str(number) for number in cue["numbers"]]
    if "zh" in cue and stage == "prepared":
        result["reviewed_translation_exact"] = normalize("".join(row.get("zh", "") for row in matched)) == normalize(cue["zh"])
    if speech_span and matched:
        result["start_delta_seconds"] = round(matched[0]["start"] - speech_span[0], 3)
        result["end_delta_seconds"] = round(matched[-1]["end"] - speech_span[1], 3)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, help="JSON array of human-reviewed cues, from the same audio timeline")
    parser.add_argument("tasks", type=Path, nargs="+", help="task JSON snapshots to compare, in order")
    parser.add_argument("--stage", choices=("raw", "asr", "prepared"), default="prepared")
    args = parser.parse_args()
    cues = read_json(args.review)
    if not isinstance(cues, list) or not cues:
        parser.error("The human reference must be a non-empty JSON array.")
    results = []
    file_hash = args.review.stem if re.fullmatch(r"[0-9a-f]{64}", args.review.stem) else None
    for path in args.tasks:
        task = read_json(path)
        if file_hash is not None and task.get("file_hash") != file_hash:
            parser.error("Task snapshots must describe the same source media.")
        file_hash = task["file_hash"]
        try:
            rows = stage_rows(task, args.stage)
        except ValueError as exc:
            parser.error(str(exc))
        results.append({"task": str(path), "stage": args.stage,
                        "cues": [evaluate(cue, rows, args.stage) for cue in cues]})
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
