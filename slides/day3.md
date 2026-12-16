---
course: "AI Cost Engineering and Model Routing"
code: "AE-312"
version: "2027.3.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-312/slides/day3.html"
---

# AI Cost Engineering and Model Routing

## Day 3: Host, place and buy

Self-hosting against API prices after the data rules, a batch tier, cost per successful outcome and the review

#### [day3#title] Host, place and buy

*SDAIA Academy · AI Cost Engineering and Model Routing*

Day 3: Self-hosting against API prices after the data rules, a batch tier, cost per successful outcome and the review

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · AE-312

#### [day3#agenda] Host, place and buy

*Today*

- **Session 1 · Self-hosting economics**: A leased accelerator costs the same used or idle: self-hosting is a question of utilisation, after the data rules
- **Session 2 · Batch versus interactive**: Work that can wait costs half: what waiting means for a job, and which requests cannot wait
- **Session 3 · Cost per successful outcome**: The unit that decides is the outcome the business wanted, with the failures and the people who clean up after them in the cost
- **Session 4 · Many small models: placement and pools**: Twelve small models on idle accelerators: processor or accelerator by objective, shared pools sized at the summed peak, a reservation for the base only

#### [day3#review-day-2] A hit rate of zero

*Review of Day 2*

**Question:** An assistant's prompt of 8,400 tokens has 8,000 identical for every customer, yet nothing is cached. It begins with the current time in seconds. What do you change first?

- A. Move the time to the end, so the identical part comes first
- B. Add a semantic cache in front of the model
- C. Shorten the instructions to 6,000 tokens
- D. Ask the provider for a longer cache lifetime

### Session 1: Self-hosting economics

#### [day3#s1] Self-hosting economics

*Session 1*

- Compute cost per request of a self-hosted model as a function of utilisation
- Find break-even utilisation against API prices and draw it
- Apply the classification register before comparing prices

Course map: Day 3 of 3, session 1 of 4

#### [day3#placement-before-price] Where a dataset may be processed comes before any price

*The first question*

| Dataset | Application | Classification | Placement rule | Transfer assessment |
| --- | --- | --- | --- | --- |
| Plan sheet, policy text | Care assistant | Public | any region | - |
| Profile, chat history | Care assistant | Restricted | in-Kingdom, or outside if assessed | approved |
| Call transcripts | Call-summary job | Restricted | in-Kingdom, or outside if assessed | not approved |
| Bills and payments | Dispute agent | Restricted | in-Kingdom, or outside if assessed | not approved |
| Dispute decisions | Dispute agent | Restricted | in-Kingdom only | - |

The data protection officer's register; synthetic, like the whole case.

#### [day3#what-the-register-rules-out] October's placement of two applications is not allowed

*Reading the register against the log*

- **Care assistant.** Either region: its transfer assessment is approved.
- **Call-summary job.** In-Kingdom only; in October, the global region.
- **Dispute agent.** In-Kingdom only; in October, the global region.

> **A cost review can raise a cost.** The in-Kingdom region costs 30% more: moving the dispute agent adds about SAR 755 a month, and is not optional.

#### [day3#a-node-bills-hours] A leased accelerator bills hours, used or idle

*Self-hosting*

- **14.00** SAR an hour, on demand
- **8.33** SAR an hour, reserved for the month (SAR 6,200)
- **3.36** SAR an hour of operations (SAR 2,500 a month)

Synthetic prices of the case. An API bills tokens; a node bills time, divided over the requests it serves.

#### [day3#commit-or-on-demand] A commitment is paid every month; on-demand hours only when leased

*Committed capacity*

Another team: SAR 20 an hour on demand, or SAR 8,400 a month on a 12-month commitment.

| Workload | Leased hours, last six months | Lowest | Average |
| --- | --- | --- | --- |
| A · support assistant, 16 hours a day | 492, 470, 505, 488, 476, 498 | 470 | 488 |
| B · evaluation runs | 610, 150, 520, 90, 380, 330 | 90 | 347 |
| C · a model being retired | 560, 510, 455, 430, 390, 350 | 350 | 449 |

Which one should commit for twelve months?

#### [day3#commitment-break-even] Commit when every month of the term stays above break-even

*The break-even calculation*

```python
# file: commitment against on demand
break_even_hours = commitment_per_month / on_demand_per_hour
# 8,400 / 20 = 420 hours, 56.5% of the month
```

- **A:** lowest month 470. Commit: six months cost SAR 50,400, not 58,580.
- **B:** four months under 420. On demand.
- **C:** falling to 350. On demand: SAR 8,400 a month for SAR 7,000 of hours.

> **Commit the hours you are sure of** for the whole term; buy the peaks on demand.

#### [day3#capacity-at-the-objective] Capacity is what the node serves within the latency objective

*The throughput benchmark*

| Concurrent requests | Requests a minute | 95th percentile latency |
| --- | --- | --- |
| 1 | 5.5 | 11.0 s |
| 4 | 20.0 | 12.5 s |
| 16 | 60.0 | 17.0 s |
| 32 | 84.0 | 26.0 s |
| 64 | 96.0 | 48.0 s |

Objective: 95% within 20 seconds, so **3,600 an hour**. A nightly job with no objective can take 5,760.

#### [day3#cost-against-utilisation] Cost per request falls with utilisation, and only with utilisation

*Lab 3.1 · step 2*

```python
# file: self-hosted cost per request, in SAR
served = capacity_per_hour * utilisation
cost_per_request = hourly_cost / served
# hourly_cost: the lease, plus operations
```

| Utilisation | SAR per summary |
| --- | --- |
| 1% | 0.3248 |
| 5% | 0.0650 |
| 18% | 0.0180 |
| 50% | 0.0065 |
| 90% | 0.0036 |

Reserved node with operations: SAR 11.69 an hour. The same summary by API, in-Kingdom: 0.0434 medium, 0.0087 small.

#### [day3#break-even] Break-even depends on which API price the node has to beat

*Lab 3.1 · step 3*

| Against | Break-even utilisation | Summaries a month needed | Times today's volume |
| --- | --- | --- | --- |
| Medium tier, global | 9.7% | 260,000 | 10.4 |
| Medium tier, in-Kingdom | 7.5% | 200,000 | 8.0 |
| Small tier, global | 48.6% | 1,302,000 | 51.9 |
| Small tier, in-Kingdom | 37.4% | 1,002,000 | 39.9 |

> **Compare with the right alternative.** The small tier passed the call-summary job's floor: the node must beat it, at forty times today's volume.

#### [day3#summary-four-options] Four options for the call-summary job: placement, floor, then price

*Lab 3.1 · step 4*

| Option | SAR a month | Weaker language | Placement allowed |
| --- | --- | --- | --- |
| API, medium tier, global (October) | 838 | 96% | no |
| API, medium tier, in-Kingdom | 1,090 | 96% | yes |
| API, small tier, in-Kingdom | 218 | 92% | yes |
| Self-hosted, reserved node with operations | 8,700 | 94% | yes |

Recommended: the small tier, in-Kingdom, SAR 218 a month, exactly at the floor in Arabic.

#### [day3#when-to-host-anyway] Three reasons to host that the chart misses, and three costs

*Beyond the break-even*

- **Reasons.** Data no outside processor may see; a latency or availability need; steady volume near capacity.
- **Costs.** The open model must pass the floor in both languages; someone runs it; releases reopen the comparison.

> **Write the conditions down.** "API today; revisit at 200,000 summaries a month" is a recommendation.

#### [day3#check-break-even] A node at 15%

*Checkpoint*

**Question:** A leased node runs at 15% utilisation. Its break-even is 10% against today's API tier, and 45% against a cheaper tier that passed the floor last week. What do you recommend?

- A. Keep the node: it is above its break-even
- B. Lease a second node to bring the cost per request down
- C. Move the work to the cheaper tier, and revisit the node if volume triples
- D. Reserve the node for a year to lower its hourly price

#### [day3#lab-3-1] Break-even utilisation for self-hosting

Lab 3.1 · 25 min

Fill a cost model for serving an open-weight model and find break-even utilisation against API prices, after the classification register has said where each dataset may go.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D3_1_break_even.ipynb)

- [ ] Capacity at the latency objective, from the benchmark (5 min)
- [ ] Cost per request against utilisation (6 min)
- [ ] Break-even against the API prices, as a chart (7 min)
- [ ] The classification register first, then the recommendation (7 min)
- [ ] ✱ Stretch: Lease the node one hour a night: does the nightly job change the answer, and would the monthly reservation?

### Session 2: Batch versus interactive

#### [day3#s2] Batch versus interactive

*Session 2*

- Recompute the cost of a job on a batch tier
- Estimate turnaround under a submission schedule from completion times
- Split a workload into what can wait and what cannot

Course map: Day 3 of 3, session 2 of 4

#### [day3#work-that-can-wait] Work that can wait costs half

*Batch tiers*

- You submit a file of requests; the provider answers when it has capacity.
- Large providers' published terms: **half the price**, results **within 24 hours**.
- No streaming: each request stands alone, matched to its answer by an identifier.

- **At the operator.** The call-summary job summarises ended calls; nobody waits. It has always run on the interactive tier.

#### [day3#the-month-on-batch] The same month on the batch tier: half, and no failed attempts

*Lab 3.2 · steps 1 and 2*

- **1,132** SAR, 26,000 calls, interactive tier, in-Kingdom
- **561** SAR, the same calls on the batch tier
- **546** failed interactive attempts that were billed: SAR 10

#### [day3#within-24-hours] The promise is a ceiling; what you plan with is a distribution

*What "within 24 hours" means*

- **38 min** median completion of a batch
- **2 h 43** 95th percentile
- **6 h 49** the longest of the month

> **What goes wrong.** One test batch finishes in half an hour and becomes the promise; one in twenty takes five times as long.

#### [day3#turnaround] Turnaround is the wait to submit plus the completion time

*Lab 3.2 · step 3*

| Submission schedule | Median | 95th percentile | Within 12 hours |
| --- | --- | --- | --- |
| Every hour | 1.2 h | 3.0 h | 100% |
| Every 4 hours | 2.6 h | 4.6 h | 100% |
| Once a day | 11.1 h | 15.9 h | 58% |

The need: a summary in the customer's record within 12 hours. The price is the same for all three.

#### [day3#what-cannot-wait] Split the workload: 8% of the calls cannot wait

*Lab 3.2 · step 4*

1. **Urgent · 7.8%** complaints flagged for a call back: interactive tier
2. **The rest · 92.2%** batch tier, submitted every 4 hours
3. **SAR 605 a month** 47% less than interactive, every summary on time

> **The headline discount is a ceiling:** the saving is the discount times the share that can wait.

#### [day3#stacking-discounts] Discounts stack only on the tokens they both touch

*Lab 3.2 · stretch*

- Batch halves every token; a cached prefix only the **stable input**.
- The call-summary job's stable part, its instructions, is **10% of a prompt**; the transcript never repeats.
- Batch plus cache: **7.8% more** off the batch price.

- **Compare with the care assistant.** Nearly all of the care assistant's prompt is stable: the layout saved 82%.

#### [day3#batch-in-operation] A batch job needs the same controls as an interactive one

*Before it ships*

- **Attribution.** Tag the batch with its application, or it lands in "unallocated".
- **Budget.** One file can hold a day's spend: check the budget before submission.
- **Partial results.** Some requests fail or expire: resubmit them, and count them.

#### [day3#check-batch] A report by the morning

*Checkpoint*

**Question:** A job classifies 40,000 tickets a day for a report read next morning; 5% are outage reports an engineer must see within minutes. The batch tier costs half. What do you propose?

- A. Move every ticket to the batch tier, submitted once a day
- B. Keep every ticket on the interactive tier
- C. Move every ticket to the batch tier, submitted every five minutes
- D. Outage reports interactive; the rest in batches finished by the morning

#### [day3#lab-3-2] The call-summary job on a batch tier

Lab 3.2 · 25 min

Move the call-summary job to a batch tier and recompute cost and turnaround under three submission schedules, keeping urgent calls interactive.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D3_2_batch_tier.ipynb)

- [ ] What the job costs on the interactive tier (4 min)
- [ ] The same month on the batch tier (5 min)
- [ ] Turnaround under three submission schedules (9 min)
- [ ] Keep the urgent calls interactive, and decide (7 min)
- [ ] ✱ Stretch: Stack the batch discount with a cached prefix

### Session 3: Cost per successful outcome

#### [day3#s3] Cost per successful outcome

*Session 3*

- Join session cost with evaluation outcomes and report what did not join
- Compute cost per request, per session and per resolved dispute
- Compare two configurations at a quality floor, human escalations included

Course map: Day 3 of 3, session 3 of 4

#### [day3#three-denominators] The same money over three denominators tells three stories

*The unit that decides*

- **0.11** SAR per request of the dispute agent
- **0.79** SAR per session
- **1.05** SAR per dispute resolved correctly

The dispute agent's owner, the billing operations lead, buys correct resolutions, not requests. The unit is the outcome the business wanted.

#### [day3#what-did-not-join] Cost and outcomes live in two systems that never join completely

*Lab 3.3 · step 1*

| Rows | Count |
| --- | --- |
| Sessions in the gateway log | 3,200 |
| Reviewed outcomes in the billing tool | 3,136 |
| Joined | 3,076 |
| Sessions without an outcome | 124 |
| Outcomes without a session | 60 |

- The 124 unreviewed sessions were paid: **SAR 85.82**.
- Cost in, outcome out looks worse; both out looks better.
- Choose one, say which, show the other.

#### [day3#two-configurations] On the invoice, configuration B resolves a dispute for a third of the price

*Lab 3.3 · step 3*

| Configuration | Sessions | SAR per session | Resolved correctly | SAR per resolved dispute |
| --- | --- | --- | --- | --- |
| A · large tier, high reasoning | 733 | 0.917 | 81.4% | 1.125 |
| B · medium tier, high reasoning | 748 | 0.241 | 65.0% | 0.371 |

Same period: from B's first day, incident day excluded.

#### [day3#the-floor-in-production] B resolves fewer disputes, escalates twice as many and gets more wrong

*The quality floor, in production*

| Item | Value |
| --- | --- |
| A · escalated to a person | 11.3% |
| B · escalated to a person | 24.9% |
| A · wrong, of those it resolved | 5.1% |
| B · wrong, of those it resolved | 10.5% |

The owner's floor: at most 6% of resolved disputes wrong. A holds it; B does not.

#### [day3#the-people-in-the-cost] With the people who handle failures, the cheaper configuration costs twice as much

*Lab 3.3 · step 4*

| Per resolved dispute | A | B |
| --- | --- | --- |
| Model cost, SAR | 1.13 | 0.37 |
| With escalations and rework, SAR | 6.99 | 14.86 |
| The model's share of the total | 16% | 2% |

- **What a failure costs.** An escalation handled by a person: SAR 21. A wrong resolution reworked: SAR 55.

> **A review that stops at the invoice recommends B**, and doubles another team's cost.

#### [day3#choosing-the-outcome] Choose the outcome with the application's owner, before measuring

*For your own applications*

| Application | A request is | The outcome is | Who records it |
| --- | --- | --- | --- |
| Care assistant | one answer | a conversation closed without an agent | the contact centre |
| Call-summary job | one summary | a summary used unedited | the record tool |
| Dispute agent | one step | a dispute resolved correctly | the billing review |

> **No outcome recorded, no unit cost:** then the first recommendation is to record it.

#### [day3#check-cost-per-outcome] Half the price per session

*Checkpoint*

**Question:** A new agent configuration costs SAR 0.40 a session against 0.80 today, and completes 60% correctly against 80%. A person finishes each failure at SAR 10. Which costs less per correct task, people included?

- A. The new one: it costs half per session
- B. Today's: about SAR 3.50 against about SAR 7.30
- C. The new one: SAR 0.67 against 1.00 per success
- D. It cannot be said without the number of sessions

#### [day3#lab-3-3] Cost per resolved dispute

Lab 3.3 · 25 min

Join cost with evaluation outcomes and report cost per resolved dispute for two configurations of the dispute agent, with and without the cost of human escalations.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D3_3_cost_per_outcome.ipynb)

- [ ] Join session cost with outcomes, and count what did not join (6 min)
- [ ] Three unit costs: request, session, resolved dispute (6 min)
- [ ] Two configurations at the quality floor (7 min)
- [ ] Add the cost of human escalations (6 min)
- [ ] ✱ Stretch: An interval for the difference, by resampling sessions

### Session 4: Many small models: placement and pools

#### [day3#s4] Many small models: placement and pools

*Session 4*

- Choose a processor or an accelerator for each model by its latency objective
- Size a shared pool at the peak of its summed traffic, with a spare, and keep latency-bound models loaded
- Reserve the flat base and buy the peak on demand

Course map: Day 3 of 3, session 4 of 4

#### [day3#twelve-small-models] Twelve small models, each on its own accelerator, all month

*The data science platform*

- **21,427** SAR a month, twelve instances on demand
- **2.1%** busy, on average
- **24%** the busiest model in its busiest hour

A language identifier, an embedding model, an intent classifier, fraud and churn scores: each got an instance when it shipped.

#### [day3#requirement-first] The latency objective picks the hardware, not the habit

*Processor or accelerator*

| Model | Objective | Processor | Accelerator | Place |
| --- | --- | --- | --- | --- |
| Churn score, boosted trees | 200 ms | 9 ms | 8 ms | processor |
| Intent classifier, small encoder | 100 ms | 22 ms | 6 ms | processor |
| Abuse filter, encoder | 40 ms | 65 ms | 5 ms | accelerator |
| Passage reranker | 80 ms | 310 ms | 24 ms | accelerator |

Synthetic benchmark: 95th percentile, one request at a time. Nine of twelve meet their objective on a processor; size each as in AE-205.

#### [day3#peak-of-the-sum] Size a shared pool at the peak of the sum, not the sum of the peaks

*One processor pool for nine models*

- **9** instances, one per model
- **4** sum of the peaks, 2.08, plus a spare
- **3** peak of the sum, 1.80, plus a spare

Call-centre models peak in the morning, chat models in the evening. Each instance holds all nine: 2.1 GB of 32.

#### [day3#one-accelerator-pool] Three models share two accelerators, and all three stay loaded

*One accelerator pool for three models*

- **Memory:** 3.2 GB of 24.
- **Load:** a third of an instance at the summed peak; one plus a spare.
- **Cold load:** 5 to 9 seconds, against objectives of 40 to 80 ms.

> **Scale to zero only what can wait:** a batch job, not a model on a chat's path.

#### [day3#what-a-pool-can-break] A shared pool trades idle hardware for three new risks

*Before the pool ships*

- **Noisy neighbour.** A tagger at three quarters of an instance beside a 20 ms language identifier: load-test at the summed peak.
- **One failure domain.** One bad deployment stops nine models: roll back one at a time.
- **Who pays.** One bill: split it by each model's busy time, as in Day 1's showback.

#### [day3#base-and-peak] Reserve the base that runs every hour; leave the peak on demand

*Buying the pools*

| Instances | Hours a month | Break-even | Buy |
| --- | --- | --- | --- |
| Processor pool: the two base instances | 744 | 526 | reserved |
| Processor pool: the third, 14 busy hours a day | 434 | 526 | on demand |
| Accelerator pool: both instances | 744 | 438 | reserved |

Break-even: the reservation over the hourly price, SAR 500 / 0.95 and SAR 1,050 / 2.40 (synthetic prices).

#### [day3#four-placements] Placement, then sharing, then the purchase

*Lab 3.4 · step 5*

| Placement | SAR a month | Against today |
| --- | --- | --- |
| Today: one accelerator per model, on demand | 21,427 | - |
| By requirement: one instance per model | 11,718 | −45% |
| Two shared pools at peak size, on demand | 5,692 | −73% |
| Two shared pools, base reserved | 3,512 | −84% |

> **Order matters:** reserving twelve idle accelerators locks the waste in.

#### [day3#check-placement] Six idle accelerators

*Checkpoint*

**Question:** Six small models each have an accelerator instance, busy 3% on average. On a processor two would miss their latency objective; four would not. What do you do first?

- A. Reserve the six accelerator instances for a year to lower the hourly price
- B. Move all six to processors, since 3% busy shows accelerators are not needed
- C. Scale every instance to zero when idle, so idle hours cost nothing
- D. Pool the four on processors at their summed peak, and the two on shared accelerators

#### [day3#lab-3-4] Twelve small models, one placement each

Lab 3.4 · 25 min

Place twelve small models by their latency objectives, size a processor pool and an accelerator pool at their summed peak, and reserve only the base.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D3_4_placement.ipynb)

- [ ] Today's bill, and how busy each model is (4 min)
- [ ] Which models need an accelerator (6 min)
- [ ] A processor pool at the peak of the sum (5 min)
- [ ] An accelerator pool: memory and cold loads (5 min)
- [ ] Reserve the base and compare the placements (5 min)
- [ ] ✱ Stretch: Energy per thousand predictions (assumed figures)

#### [day3#the-review-ahead] The two-page review: savings add across invoice lines, not on the same tokens

*Before capstone day*

- **Three options**, each with measured saving, quality in both languages, risk and energy; one refused option, and why.
- **One total** the invoice can show: a layout, router and cache on one assistant are measured together, never added.
- **Guided self-study:** `C_cost_review.ipynb` drafts October's review and generates your scenario.

#### [day3#wrap-up] Host, place and buy

*Day 3 · three things to keep*

- **Placement, floor, then price.** The register first; a node must beat the best allowed alternative.
- **The outcome is the unit.** Cost per resolved dispute, people who handle failures included.
- **Hardware by requirement.** The objective picks processor or accelerator; pools sized at the summed peak; reserve only the base.

#### [day3#next] Your review, defended

*Capstone day*

An unseen month, measured results, two pages, and ten minutes to recompute one figure while the assessor watches.

- Work through `C_cost_review.ipynb`, generate your scenario and read `labs/capstone/README.md`.
- Reconcile the cost model with the invoice before any other number.
- Rehearse the recomputation once, with a timer.
