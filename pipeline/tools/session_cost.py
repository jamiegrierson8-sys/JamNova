#!/usr/bin/env python3
"""What a Claude Code production run cost, measured from its own session records.

Reads Claude Code transcripts (`~/.claude/projects/<project>/<session>.jsonl` and the
`<session>/subagents/*.jsonl` beside it) and reports, for a time window:

- tokens by kind (uncached input, cache writes 5m/1h, cache reads, output) and model,
  and what they cost at list price (PRICES below; edit when prices change);
- the context each request carried (median, 90th percentile, largest), main thread and
  sub-agents apart, and how much of all input was a re-read of cached context;
- tool calls by tool, and the size of what each tool returned (the cost of verbose output);
- files read more than once, and repeated shell commands (repeated exploration);
- sub-agents: how many, their briefs' length, their first context, their cost;
- wall-clock: first to last record, and active time (gaps under 5 minutes).

Streaming writes one usage record per content block with the same `requestId`; each
request is counted once. Every figure is measured from the records except the dollars,
which are list prices applied to measured tokens.

    python3 pipeline/tools/session_cost.py SESSION.jsonl [...] [--since ISO] [--until ISO]
        [--json OUT.json] [--turns N]

`--turns N` lists the N most expensive user turns (what was asked, what it cost).
Standard library only.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import statistics
import sys

# $ per million tokens: input, output, cache read. Cache writes: 1.25x input (5 minutes),
# 2x input (1 hour). Source: Anthropic list prices as of 2026-11 (claude-api skill).
PRICES = {
    "claude-fable-5-2": (8.0, 40.0, 0.20),
    "claude-mythos-5-2": (8.0, 40.0, 0.20),
    "claude-fable-5-1": (10.0, 50.0, 0.25),
    "claude-opus-5-5": (4.0, 20.0, 0.20),
    "claude-opus-5": (5.0, 25.0, 0.50),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
}


def price(model: str):
    for k, v in PRICES.items():
        if model and model.startswith(k):
            return v
    return None


def files_for(paths):
    out = []
    for p in paths:
        out.append(("main", p))
        sub = os.path.join(os.path.splitext(p)[0], "subagents")
        for s in sorted(glob.glob(os.path.join(sub, "*.jsonl"))):
            out.append(("sub:" + os.path.basename(s)[:-6], s))
    return out


def text_len(content) -> tuple[int, int]:
    """Characters of text and number of images in a tool_result/message content."""
    if isinstance(content, str):
        return len(content), 0
    chars = imgs = 0
    if isinstance(content, list):
        for b in content:
            if not isinstance(b, dict):
                continue
            t = b.get("type")
            if t == "text":
                chars += len(b.get("text", ""))
            elif t == "image":
                imgs += 1
            elif t == "tool_result":
                c, i = text_len(b.get("content"))
                chars += c
                imgs += i
    return chars, imgs


def pct(xs, q):
    if not xs:
        return 0
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def analyse(paths, since=None, until=None, turns=0):
    req = {}  # requestId -> (thread, model, usage, ts)
    tool_calls = collections.Counter()
    tool_calls_sub = collections.Counter()
    tool_names = {}  # tool_use_id -> name
    results_seen = set()
    result_chars = collections.Counter()
    result_imgs = collections.Counter()
    result_n = collections.Counter()
    reads = collections.Counter()
    bash = collections.Counter()
    sub_brief = {}
    times = []
    user_turns = []  # (ts, text)
    for thread, path in files_for(paths):
        first_prompt = None
        with open(path, errors="replace") as fh:
            for line in fh:
                if '"timestamp"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                ts = o.get("timestamp", "")
                if (since and ts < since) or (until and ts > until):
                    continue
                typ = o.get("type")
                msg = o.get("message") or {}
                if typ == "assistant":
                    times.append(ts)
                    rid = o.get("requestId") or o.get("uuid")
                    if msg.get("usage"):
                        req[(thread, rid)] = (thread, msg.get("model", ""), msg["usage"], ts)
                    for b in msg.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            if b.get("id") in tool_names:      # the same block written again by streaming
                                continue
                            name = b.get("name", "?")
                            tool_names[b.get("id")] = name
                            (tool_calls if thread == "main" else tool_calls_sub)[name] += 1
                            inp = b.get("input") or {}
                            if name == "Read":
                                reads[inp.get("file_path", "?")] += 1
                            elif name == "Bash":
                                bash[(inp.get("command") or "")[:90]] += 1
                elif typ == "user":
                    c = msg.get("content")
                    if isinstance(c, list):
                        for b in c:
                            if isinstance(b, dict) and b.get("type") == "tool_result":
                                if b.get("tool_use_id") in results_seen:     # a fork's copy of its parent's history
                                    continue
                                results_seen.add(b.get("tool_use_id"))
                                name = tool_names.get(b.get("tool_use_id"), "?")
                                ch, im = text_len(b.get("content"))
                                result_chars[name] += ch
                                result_imgs[name] += im
                                result_n[name] += 1
                    if thread != "main" and first_prompt is None:
                        first_prompt = text_len(c)[0]
                    if thread == "main" and not o.get("isSidechain"):
                        t = c if isinstance(c, str) else " ".join(
                            x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
                        if t and not t.lstrip().startswith("<") and "tool_result" not in str(c)[:40]:
                            user_turns.append((ts, t))
        if thread != "main":
            sub_brief[thread] = first_prompt or 0

    by_model = collections.defaultdict(lambda: collections.Counter())
    ctx = {"main": [], "sub": []}
    per_thread_cost = collections.Counter()
    per_thread_first = {}
    kind_by_class = {"main": collections.Counter(), "sub": collections.Counter()}
    rewrites = {"main": [0, 0.0], "sub": [0, 0.0]}
    req_sorted = sorted(req.values(), key=lambda r: r[3])
    cost_events = []
    for thread, model, u, ts in req_sorted:
        cc = u.get("cache_creation") or {}
        w1h = cc.get("ephemeral_1h_input_tokens", 0) or 0
        w5m = cc.get("ephemeral_5m_input_tokens", 0) or 0
        if not cc:
            w5m = u.get("cache_creation_input_tokens", 0) or 0
        d = by_model[model]
        d["requests"] += 1
        d["input"] += u.get("input_tokens", 0) or 0
        d["write_5m"] += w5m
        d["write_1h"] += w1h
        d["read"] += u.get("cache_read_input_tokens", 0) or 0
        d["output"] += u.get("output_tokens", 0) or 0
        total_in = (u.get("input_tokens", 0) or 0) + w5m + w1h + (u.get("cache_read_input_tokens", 0) or 0)
        ctx["main" if thread == "main" else "sub"].append(total_in)
        per_thread_first.setdefault(thread, total_in)
        p = price(model)
        if p:
            c = ((u.get("input_tokens", 0) or 0) * p[0] + w5m * p[0] * 1.25 + w1h * p[0] * 2
                 + (u.get("cache_read_input_tokens", 0) or 0) * p[2] + (u.get("output_tokens", 0) or 0) * p[1]) / 1e6
            per_thread_cost[thread] += c
            cost_events.append((ts, c))
            cls = "main" if thread == "main" else "sub"
            if w5m + w1h >= 50_000:  # a context written again whole: first request, expired cache, compaction
                rewrites[cls][0] += 1
                rewrites[cls][1] += (w5m * 1.25 + w1h * 2) * p[0] / 1e6
            for k, v in (("input", (u.get("input_tokens", 0) or 0) * p[0]), ("write_5m", w5m * p[0] * 1.25),
                         ("write_1h", w1h * p[0] * 2), ("read", (u.get("cache_read_input_tokens", 0) or 0) * p[2]),
                         ("output", (u.get("output_tokens", 0) or 0) * p[1])):
                kind_by_class[cls][k] += v / 1e6

    def cost_of(model, d):
        p = price(model)
        if not p:
            return None
        return {
            "input": d["input"] * p[0] / 1e6,
            "write_5m": d["write_5m"] * p[0] * 1.25 / 1e6,
            "write_1h": d["write_1h"] * p[0] * 2 / 1e6,
            "read": d["read"] * p[2] / 1e6,
            "output": d["output"] * p[1] / 1e6,
        }

    models = {}
    total = collections.Counter()
    for m, d in by_model.items():
        c = cost_of(m, d) or {}
        models[m] = {"tokens": dict(d), "cost": {k: round(v, 2) for k, v in c.items()},
                     "cost_total": round(sum(c.values()), 2)}
        for k, v in c.items():
            total[k] += v

    times.sort()
    active = 0.0
    from datetime import datetime

    def t(x):
        return datetime.fromisoformat(x.replace("Z", "+00:00"))

    for a, b in zip(times, times[1:]):
        g = (t(b) - t(a)).total_seconds()
        if g < 300:
            active += g

    subs = [k for k in per_thread_cost if k != "main"]
    report = {
        "files": [p for _, p in files_for(paths)][:3] + (["…"] if len(files_for(paths)) > 3 else []),
        "window": [times[0] if times else None, times[-1] if times else None],
        "wall_clock_h": round((t(times[-1]) - t(times[0])).total_seconds() / 3600, 2) if times else 0,
        "active_h": round(active / 3600, 2),
        "requests": len(req),
        "models": models,
        "cost_total": round(sum(total.values()), 2),
        "cost_by_kind": {k: round(v, 2) for k, v in total.items()},
        "cost_main": round(per_thread_cost.get("main", 0), 2),
        "cost_subagents": round(sum(per_thread_cost[k] for k in subs), 2),
        "cost_by_kind_and_thread": {c: {k: round(v, 2) for k, v in d.items()} for c, d in kind_by_class.items()},
        "large_cache_writes": {c: {"requests": v[0], "cost": round(v[1], 2)} for c, v in rewrites.items()},
        "context": {
            k: {"n": len(v), "median": int(statistics.median(v)) if v else 0, "p90": pct(v, 0.9),
                "max": max(v) if v else 0, "sum": sum(v)} for k, v in ctx.items()},
        "subagents": {
            "count": len(subs),
            "brief_chars_median": int(statistics.median([sub_brief.get(k, 0) for k in subs])) if subs else 0,
            "first_context_median": int(statistics.median([per_thread_first[k] for k in subs])) if subs else 0,
            "cost_median": round(statistics.median([per_thread_cost[k] for k in subs]), 2) if subs else 0,
        },
        "tool_calls_main": dict(tool_calls.most_common()),
        "tool_calls_sub": dict(tool_calls_sub.most_common()),
        "tool_results": {
            k: {"calls": result_n[k], "chars": result_chars[k], "images": result_imgs[k],
                "chars_per_call": result_chars[k] // max(1, result_n[k])}
            for k, _ in result_chars.most_common()},
        "reads_repeated": {
            "files_read": len(reads), "reads": sum(reads.values()),
            "rereads": sum(v - 1 for v in reads.values() if v > 1),
            "top": reads.most_common(15)},
        "bash_repeated": [(k, v) for k, v in bash.most_common(15) if v > 1],
    }
    if turns and user_turns:
        bounds = user_turns + [("9999", "")]
        tc = []
        for (ts, txt), (nxt, _) in zip(bounds, bounds[1:]):
            c = sum(cc for t_, cc in cost_events if ts <= t_ < nxt)
            tc.append((round(c, 2), ts, txt[:120].replace("\n", " ")))
        report["turns"] = sorted(tc, reverse=True)[:turns]
    return report


def show(r):
    out = []
    w = out.append
    w(f"window {r['window'][0]} .. {r['window'][1]}  wall {r['wall_clock_h']} h, active {r['active_h']} h")
    w(f"requests {r['requests']}   cost ${r['cost_total']}  (main ${r['cost_main']}, sub-agents ${r['cost_subagents']})")
    w("cost by kind: " + ", ".join(f"{k} ${v}" for k, v in sorted(r['cost_by_kind'].items(), key=lambda x: -x[1])))
    for c, d in r["cost_by_kind_and_thread"].items():
        w(f"  {c}: " + ", ".join(f"{k} ${v}" for k, v in sorted(d.items(), key=lambda x: -x[1])))
    for m, d in r["models"].items():
        tk = d["tokens"]
        w(f"  {m or '?'}: {tk.get('requests', 0)} req, in {tk.get('input', 0):,} w5m {tk.get('write_5m', 0):,} "
          f"w1h {tk.get('write_1h', 0):,} read {tk.get('read', 0):,} out {tk.get('output', 0):,}  ${d['cost_total']}")
    w("large cache writes (>=50k tokens at once): " + ", ".join(
        f"{c} {v['requests']} (${v['cost']})" for c, v in r["large_cache_writes"].items()))
    for k, c in r["context"].items():
        w(f"context {k}: n {c['n']}, median {c['median']:,}, p90 {c['p90']:,}, max {c['max']:,}")
    s = r["subagents"]
    w(f"sub-agents {s['count']}: brief median {s['brief_chars_median']:,} chars, first context median "
      f"{s['first_context_median']:,} tok, cost median ${s['cost_median']}")
    w("tool calls (main): " + ", ".join(f"{k} {v}" for k, v in list(r['tool_calls_main'].items())[:12]))
    w("tool calls (sub):  " + ", ".join(f"{k} {v}" for k, v in list(r['tool_calls_sub'].items())[:12]))
    w("tool output: " + ", ".join(f"{k} {v['chars']//1000}k chars/{v['calls']} ({v['chars_per_call']}/call, {v['images']} img)"
                                   for k, v in list(r['tool_results'].items())[:10]))
    rr = r["reads_repeated"]
    w(f"reads: {rr['reads']} of {rr['files_read']} files, {rr['rereads']} re-reads; most: "
      + ", ".join(f"{os.path.basename(k)}×{v}" for k, v in rr["top"][:8]))
    if r.get("turns"):
        w("most expensive turns:")
        for c, ts, txt in r["turns"]:
            w(f"  ${c:>7}  {ts[:16]}  {txt}")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sessions", nargs="+")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--json")
    ap.add_argument("--turns", type=int, default=0)
    a = ap.parse_args(argv)
    r = analyse(a.sessions, a.since, a.until, a.turns)
    print(show(r))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(r, fh, indent=1, default=str)


if __name__ == "__main__":
    sys.exit(main())
