"""Scenario list for koei-wiki (koei-scenarios/1, spec in koei-wiki docs/scenarios-format.mkdn): one line per scenario,
read by the dataset's module (wiki_datasets.py, kind "scenarios": scenario_rows(game_dir) -> [row]).

The check compares the rows with the persons export of the same dataset: ids unique, the same set of scenario numbers
(a module may list NO_PERSONS, scenarios that have no people, e.g. 三國志VI's 單挑), and the same year.
"""
import json
import os

import click

from wiki_datasets import datasets, module

KINDS = {"史實", "假想", "教學", "單挑", "其他"}
FIELDS = ["dataset", "id", "order", "name", "nameJa", "year", "month", "season", "kind", "group", "description",
          "descriptionJa", "playable", "uncertain", "notes"]


def unnamed(n, year, kind, notes, month=None, uncertain=("kind",), **more):
    """A row of a game whose scenario names were not found: name omitted and marked uncertain."""
    return {"id": n, "year": year, "month": month, "kind": kind, **more, "uncertain": ["name", *uncertain],
            "notes": notes}


def check(rows, persons_path, no_persons=()):
    """(checked, [problem]) against the persons export."""
    bad, checked = [], 0
    ids = [r["id"] for r in rows]
    checked += 1
    if len(set(ids)) != len(ids):
        bad.append(f"duplicate ids: {sorted(i for i in set(ids) if ids.count(i) > 1)}")
    years = {}
    with open(persons_path, encoding="utf-8") as f:
        for line in f:
            for s in json.loads(line).get("scenarios", []):
                years.setdefault(s["scenario"], set()).add(s["year"])
    for r in rows:
        checked += 1
        unknown = set(r) - set(FIELDS)
        if unknown or r.get("kind", "史實") not in KINDS or not isinstance(r.get("year"), int):
            bad.append(f"{r['id']}: bad row {sorted(unknown)} kind {r.get('kind')} year {r.get('year')}")
        if r["id"] in no_persons:
            if r["id"] in years:
                bad.append(f"{r['id']}: listed in NO_PERSONS but the persons export has it")
            continue
        if r["id"] not in years:
            bad.append(f"{r['id']}: not in the persons export")
        elif years[r["id"]] != {r["year"]}:
            bad.append(f"{r['id']}: year {r['year']}, persons {sorted(years[r['id']])}")
    for k in sorted(set(years) - set(ids), key=str):
        checked += 1
        bad.append(f"{k}: in the persons export, not here")
    return checked, bad


@click.command()
@click.argument("dataset", type=click.Choice(datasets("scenarios")))
@click.option("--game-dir", "game_dir", required=True)
@click.option("--out", "out", required=True, help="輸出目錄（寫 <dataset>.jsonl）")
@click.option("--persons", "persons", default=None, help="人物匯出目錄（預設 <out>/../persons）")
def scenarios_export(dataset, game_dir, out, persons):
    """匯出劇本一覽（koei-scenarios/1，給 koei-wiki），並和人物匯出的劇本號、年份對照

    dekoei.py scenarios-export san5pk-pc98 --game-dir ../games/san5pk-pc98 --out ../export/koei-wiki/scenarios
    """
    m = module(dataset, "scenarios")
    rows = []
    for r in m.scenario_rows(game_dir):
        row = {"dataset": dataset, **r}
        rows.append({k: row[k] for k in FIELDS if k in row and row[k] not in (None, [], "") or k == "name" and k in row})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"{dataset}.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    persons_path = os.path.join(persons or os.path.join(out, "..", "persons"), f"{dataset}.jsonl")
    checked, bad = check(rows, persons_path, getattr(m, "NO_PERSONS", ()))
    for b in bad:
        print(b)
    print(f"{dataset}: {len(rows)} scenarios; {checked} checked, {len(bad)} mismatched")
