# %% [markdown]
# # Lab 3.4 · Twelve small models, one placement each
#
# Day 3 · Session 4 (Many small models: placement and pools) · 25 min.
#
# Besides the three language-model applications, the data science platform of a regional mobile and fibre operator
# (the case organisation) serves twelve small models: the router's language identifier, the semantic cache's embedding
# model, an intent classifier, a fraud score, a churn score and seven more. Each one got its own accelerator instance when it shipped, and each instance runs all month.
# You measure how busy they are, place each model by its latency objective, size one processor pool and one
# accelerator pool at the peak of their summed traffic, and buy the flat base on a commitment.
#
# **AI policy: tutor.** An assistant may explain pandas syntax. The placement and the purchase are yours.
#
# **Reference state.** `data/hosting/small_models.csv` (twelve models: latency objective, memory, cold-load time and
# a benchmark on a processor instance and on an accelerator instance), `data/hosting/small_models_hourly.csv`
# (requests per hour of each model on the busiest day of October), `data/hosting/placement_prices.json`. All
# synthetic. No earlier lab is needed and no model is called.
#
# **Tasks**
# - [ ] 1 · Today's bill, and how busy each model is (4')
# - [ ] 2 · Which models need an accelerator (6')
# - [ ] 3 · A processor pool at the peak of the sum (5')
# - [ ] 4 · An accelerator pool: memory and cold loads (5')
# - [ ] 5 · Reserve the base and compare the placements (5')
# - [ ] ✱ Stretch · Energy per thousand predictions (assumed figures)

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-312.git"
    if not Path("/content/ae-312").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-312"], check=True)
    os.chdir("/content/ae-312/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("telecom.py").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import math

import pandas as pd

import telecom as M

# %%
models = pd.read_csv(M.DATA / "hosting" / "small_models.csv")
hourly = pd.read_csv(M.DATA / "hosting" / "small_models_hourly.csv")
PRICE = M.load_json("hosting/placement_prices.json")
HOURS, DAYS = PRICE["hours_per_month"], PRICE["days_in_month"]
SPARE = PRICE["pool_rules"]["spare_instances"]
rps = hourly.assign(rps=hourly.requests / 3600).pivot(index="hour", columns="model", values="rps")   # requests a second: hour by model
print(models[["model", "purpose", "kind", "memory_gb", "objective_p95_ms", "processor_p95_ms", "processor_rps_at_objective",
              "accelerator_p95_ms", "accelerator_rps_at_objective"]].to_string(index=False))
print(f"\n{int(hourly.requests.sum()):,} predictions on the busiest day | processor instance SAR {PRICE['processor']['on_demand_per_hour']:.2f} an hour, "
      f"accelerator instance SAR {PRICE['accelerator']['on_demand_per_hour']:.2f} an hour, on demand")

# %% [markdown]
# ## 1 · Today's bill, and how busy each model is (4')
#
# Every model runs on its own accelerator instance, on demand, all 744 hours of the month. In an hour, an instance
# is busy for the model's requests a second divided by what the instance serves at the objective
# (`accelerator_rps_at_objective`).
#
# ✏️ **Exercise** · Write `today(models, rps)` returning a pair: a frame with one row per model and the columns
# `model`, `busy_avg` (the mean busy share over the 24 hours) and `busy_peak` (the busiest hour), and the monthly
# cost of the twelve instances in SAR.

# %%
def today(models, rps):
    # BEGIN SOLUTION
    busy = rps / models.set_index("model").accelerator_rps_at_objective
    t = pd.DataFrame({"busy_avg": busy.mean(), "busy_peak": busy.max()}).rename_axis("model").reset_index()
    return t, len(models) * PRICE["accelerator"]["on_demand_per_hour"] * HOURS
    # END SOLUTION


# %%
# Check, with a safety net: the cells below still run when the exercise is not done yet
try:
    busy, COST_TODAY = today(models, rps)
except NotImplementedError:
    busy, COST_TODAY = M.reference("d3_4_busy"), M.reference("d3_4_today_sar")
M.keep("d3_4_busy", busy)
M.keep("d3_4_today_sar", COST_TODAY)
print(busy.round(3).to_string(index=False))
print(f"\ntwelve accelerator instances on demand: {M.sar(COST_TODAY)} a month | busy on average {busy.busy_avg.mean():.1%}; "
      f"the busiest model in its busiest hour {busy.busy_peak.max():.0%}")
M.check(abs(COST_TODAY - 12 * 2.40 * 744) < 0.01 and busy.busy_avg.mean() < 0.05,
        "twelve instances paid for every hour of the month, busy less than 5% of the time on average")

# %% [markdown]
# 🔍 The churn score is a model of gradient-boosted trees: 9 ms on a processor, 8 ms on the accelerator, against an
# objective of 200 ms. The accelerator buys it nothing. "Models run on accelerators" is a habit, not a requirement.

# %% [markdown]
# ## 2 · Which models need an accelerator (6')
#
# The requirement decides: a model goes to a processor instance when a processor meets its latency objective, and to
# an accelerator only when it does not. `processor_rps_at_objective` is the capacity at the objective: the
# requests a second that a load test served within it; it is 0 when even one request at a time misses the objective on a processor.
#
# ✏️ **Exercise** · Write `place(models, rps)`: a copy of `models` with four new columns: `peak_rps` (the model's
# busiest hour), `place` (`"processor"` or `"accelerator"`), `cap` (requests a second at the objective on that
# place) and `own_instances` (the instances the model would need alone at its peak, at least one).

# %%
def place(models, rps):
    # BEGIN SOLUTION
    t = models.copy()
    t["peak_rps"] = t.model.map(rps.max())
    t["place"] = ["processor" if c > 0 else "accelerator" for c in t.processor_rps_at_objective]
    t["cap"] = t.processor_rps_at_objective.where(t.place == "processor", t.accelerator_rps_at_objective)
    t["own_instances"] = [max(1, math.ceil(p / c)) for p, c in zip(t.peak_rps, t.cap)]
    return t
    # END SOLUTION


# %%
try:
    t = place(models, rps)
except NotImplementedError:
    t = models.merge(M.reference("d3_4_place"), on="model")
M.keep("d3_4_place", t[["model", "peak_rps", "place", "cap", "own_instances"]])
print(t[["model", "purpose", "objective_p95_ms", "processor_p95_ms", "peak_rps", "place", "cap", "own_instances"]].round(2).to_string(index=False))
hourly_price = t.place.map({k: PRICE[k]["on_demand_per_hour"] for k in ("processor", "accelerator")})
COST_OWN = float((t.own_instances * hourly_price).sum() * HOURS)
print(f"\none instance per model, each on the place its objective needs: {M.sar(COST_OWN)} a month, against {M.sar(COST_TODAY)} today")
M.check(sorted(t[t.place == "accelerator"].model) == ["SM-03", "SM-04", "SM-05"] and int(t.own_instances.sum()) == 12,
        "three models need an accelerator; nine meet their objective on a processor")
_ = (M.lab_dir("D3_4") / "placement.csv").write_text(t[["model", "purpose", "place", "objective_p95_ms", "peak_rps", "cap"]].to_csv(index=False), encoding="utf-8")

# %% [markdown]
# 🔍 The three accelerator models are the embedding model, the reranker and the abuse filter: transformers on the
# path of a chat answer, with objectives of 40 to 80 ms. The intent classifier is a transformer too, and it meets
# 100 ms on a processor with room to spare. Size, objective and traffic decide, not the word "neural".

# %% [markdown]
# ## 3 · A processor pool at the peak of the sum (5')
#
# The nine processor models can share instances: every instance holds all nine (about 2 GB of memory together) and a
# load balancer spreads the requests. In an hour the pool needs the sum over its models of `rps / cap`, rounded up,
# plus the spare instance of `pool_rules`. The models' busy hours differ: the call-centre models peak in the morning,
# the chat models in the evening.
#
# ✏️ **Exercise** · Write `pool_need(t, rps, where)`: for the models placed at `where`, a Series with one value per
# hour: the instances the pool needs in that hour, spare included.

# %%
def pool_need(t, rps, where, spare=SPARE):
    # BEGIN SOLUTION
    m = t[t.place == where].set_index("model")
    share = (rps[m.index] / m.cap).sum(axis=1)
    return share.apply(math.ceil) + spare
    # END SOLUTION


# %%
cpu = t[t.place == "processor"].set_index("model")
cpu_share = (rps[cpu.index] / cpu.cap).sum(axis=1)
try:
    need_cpu = pool_need(t, rps, "processor")
except NotImplementedError:
    need_cpu = pd.Series(M.reference("d3_4_need_cpu"), index=rps.index)
M.keep("d3_4_need_cpu", [int(x) for x in need_cpu])
peak_of_sum, sum_of_peaks = float(cpu_share.max()), float((cpu.peak_rps / cpu.cap).sum())
print("instances needed, hour by hour:", " ".join(str(int(x)) for x in need_cpu))
print(f"peak of the summed shares {peak_of_sum:.2f} (hour {int(cpu_share.idxmax())}) | sum of each model's peak share {sum_of_peaks:.2f}")
print(f"pool at its busiest hour: {int(need_cpu.max())} instances | sized by adding the peaks: {math.ceil(sum_of_peaks) + SPARE} | "
      f"one per model: {len(cpu)} | memory of the nine together {cpu.memory_gb.sum():.2f} GB of {PRICE['processor']['memory_gb']} GB")
M.check(int(need_cpu.max()) == 3 and math.ceil(sum_of_peaks) + SPARE == 4,
        "the peak of the sum needs one instance less than the sum of the peaks, and six fewer than one per model")

# %% [markdown]
# 🔍 A pool is sized at the peak of its summed traffic, which is lower than the sum of its models' peaks whenever
# they peak at different hours. One caution: a heavy model can push a strict neighbour over its objective. The
# call-reason tagger takes three quarters of an instance at its peak, beside the language identifier's 20 ms
# objective. Load-test the pool at the summed peak before it ships, and read each model's p95, not the pool's.

# %% [markdown]
# ## 4 · An accelerator pool: memory and cold loads (5')
#
# The three accelerator models can share too, if they fit in memory together and the pool keeps them loaded. A model
# that is loaded only when a request arrives (a cold load) answers in seconds, not milliseconds.
#
# ✏️ **Exercise** · Write `accelerator_pool(t, rps)`: a dictionary with `memory_gb` (the three models together),
# `fits` (within `max_memory_share` of the instance's memory), `peak_share` (the busiest hour of the summed busy
# shares), `instances` (the peak share rounded up, plus the spare) and `must_stay_loaded` (the models whose cold
# load is longer than their objective).

# %%
def accelerator_pool(t, rps):
    # BEGIN SOLUTION
    m = t[t.place == "accelerator"].set_index("model")
    share = (rps[m.index] / m.cap).sum(axis=1)
    mem = float(m.memory_gb.sum())
    return {"memory_gb": round(mem, 2), "fits": mem <= PRICE["pool_rules"]["max_memory_share"] * PRICE["accelerator"]["memory_gb"],
            "peak_share": round(float(share.max()), 3), "instances": math.ceil(share.max()) + SPARE,
            "must_stay_loaded": [k for k, r in m.iterrows() if r.cold_load_s * 1000 > r.objective_p95_ms]}
    # END SOLUTION


# %%
try:
    acc = accelerator_pool(t, rps)
except NotImplementedError:
    acc = M.reference("d3_4_acc_pool")
M.keep("d3_4_acc_pool", acc)
print(acc)
need_acc = pd.Series(acc["instances"], index=rps.index)
M.check(acc["fits"] and acc["instances"] == 2 and acc["must_stay_loaded"] == ["SM-03", "SM-04", "SM-05"],
        "the three fit on one instance; two instances with the spare; none of them may wait for a cold load")

# %% [markdown]
# 🔍 Scaling the accelerator pool to zero at night would save hours and break the objective: the first request after
# a quiet spell waits 5 to 9 seconds for its model. Keep latency-bound models loaded; scale-to-zero suits batch work.
# One pool is also one failure domain for three models on the path of every chat answer: the spare is not optional.

# %% [markdown]
# ## 5 · Reserve the base and compare the placements (5')
#
# A commitment suits an instance that runs more hours a month than its break-even, `reserved_per_month /
# on_demand_per_hour` (the rule of Session 1). The pools' base runs every hour; the processor pool's third instance
# runs only in busy hours. The busiest day stands for every day of the month: a cautious assumption.
#
# ✏️ **Exercise** · Write `monthly(need, kind)`: the monthly cost of a pool that follows `need` (instances by hour),
# with `need.min()` instances reserved and the instances above it on demand, hour by hour, over `DAYS` days.

# %%
def monthly(need, kind):
    # BEGIN SOLUTION
    p, base = PRICE[kind], int(need.min())
    return base * p["reserved_per_month"] + float((need - base).sum()) * DAYS * p["on_demand_per_hour"]
    # END SOLUTION


# %%
try:
    pooled = monthly(need_cpu, "processor") + monthly(need_acc, "accelerator")
except NotImplementedError:
    pooled = M.reference("d3_4_compare")[-1]["sar_month"]
on_demand_peak = (int(need_cpu.max()) * PRICE["processor"]["on_demand_per_hour"] + int(need_acc.max()) * PRICE["accelerator"]["on_demand_per_hour"]) * HOURS
compare = pd.DataFrame({"placement": ["today: one accelerator per model, on demand", "by requirement: one instance per model, on demand",
                                      "two shared pools at their peak size, on demand", "two shared pools: base reserved, peak on demand"],
                        "sar_month": [COST_TODAY, COST_OWN, on_demand_peak, pooled]})
compare["vs_today_pct"] = (100 * (compare.sar_month / COST_TODAY - 1)).round(1)
M.keep("d3_4_compare", compare.to_dict(orient="records"))
print(compare.round(2).to_string(index=False))
extra_hours = int((need_cpu - need_cpu.min()).sum()) * DAYS
for kind in ("processor", "accelerator"):
    print(f"{kind}: a reservation pays above {PRICE[kind]['reserved_per_month'] / PRICE[kind]['on_demand_per_hour']:,.1f} hours a month")
print(f"the processor pool's third instance runs {extra_hours} hours a month: on demand")
M.check(list(compare.sar_month) == sorted(compare.sar_month, reverse=True)
        and extra_hours < PRICE["processor"]["reserved_per_month"] / PRICE["processor"]["on_demand_per_hour"],
        "each step costs less than the one before; the peak instance runs fewer hours than its break-even, so it stays on demand")

# %% [markdown]
# 🔍 Three different savings, in order: placement by requirement, then sharing, then the purchase. Each needs the
# one before it: a commitment on twelve idle accelerators would lock the waste in for a year. Reserve what you
# expect to run every hour of the term; leave the peak on demand.

# %% [markdown]
# ## ✱ Stretch · Energy per thousand predictions
#
# `power_kw_assumed` gives an assumed average draw per instance, and `data/hosting/energy.json` the data-centre
# overhead (`local.overhead_factor`). Compute the kilowatt-hours of a month and the watt-hours per thousand
# predictions for today's placement and for the pooled one. Label both as assumed.

# %%
def stretch():
    # BEGIN SOLUTION
    kw, overhead = PRICE["power_kw_assumed"], M.load_json("hosting/energy.json")["local"]["overhead_factor"]
    predictions = hourly.requests.sum() * DAYS
    before = 12 * HOURS * kw["accelerator"] * overhead
    after = (float(need_cpu.sum()) * DAYS * kw["processor"] + float(need_acc.sum()) * DAYS * kw["accelerator"]) * overhead
    for name, kwh in (("today", before), ("pooled", after)):
        print(f"{name:7s} {kwh:7,.0f} kWh a month | {1000 * kwh / (predictions / 1000):5.1f} Wh per thousand predictions (assumed draw)")
    # END SOLUTION


try:
    stretch()
except NotImplementedError:
    print("✱ Stretch: not done yet")

# %% [markdown]
# ## Checkpoint
#
# 1. A churn score answers in 9 ms on a processor and 8 ms on an accelerator. Its objective is 200 ms. Where does it
#    run?
#    <details><summary>Answer</summary>On a processor. The accelerator buys one millisecond that nobody needs, at
#    two and a half times the hourly price.</details>
# 2. Nine models each peak at about a quarter of an instance, at different hours. Their summed traffic peaks at 1.8
#    instances. How many instances does the pool need?
#    <details><summary>Answer</summary>Two at the summed peak, plus one spare: three. Not nine, one per model, and
#    not the sum of their separate peaks (2.25), which would give four.</details>
# 3. A pool needs two instances every hour and a third for 14 hours a day. A reservation costs SAR 500 a month; on
#    demand, SAR 0.95 an hour. What do you buy?
#    <details><summary>Answer</summary>Reserve two: each runs 744 hours, above the break-even of about 526. Keep
#    the third on demand: 434 hours a month is below it.</details>
#
# **Carry forward.** `artifacts/D3_4/placement.csv` is the placement of the twelve models. The capstone's hosting
# analysis reads the same way: the requirement first, then capacity at the objective, then the purchase.
