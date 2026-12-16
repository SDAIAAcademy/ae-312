---
course: "AI Cost Engineering and Model Routing"
code: "AE-312"
version: "2027.3.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-312/"
---

# AI Cost Engineering and Model Routing

Make the cost of language model applications measurable, attributable and smaller, without losing quality

Participants make the cost of language model applications measurable, attributable and smaller without losing quality. For a fictional telecom operator running three applications behind one gateway, a bilingual care assistant, a call-summary job and a billing-dispute agent, they work from a month of synthetic usage traces: they model cost per request and session, attribute spend to teams, set budgets, evaluate model tiers and reasoning settings on their own tasks, route with fallbacks, measure prefix and semantic caches, compare hosted and self-hosted serving, place many small models on processors, accelerators and shared pools, and report cost per successful outcome. Cluster capacity planning is AE-307; engine-level optimisation is AE-401.

- **Audience:** Practitioners. Engineers who have completed the level 200 set or can show equivalent work: a deployed model or language model application they built and can explain.
- **Prerequisites:** AE-203 Building Applications on Language Models; AE-205 Deploying AI Services: Containers, Serving and Monitoring; Groups and joins usage logs with SQL or dataframes; Has run an evaluation set against a language model application; Setup: a laptop CPU with uv, or Google Colab. Eleven of the twelve labs call no model; one step of Lab 2.1 calls a free hosted model and falls back to supplied outputs without a key. Nothing downloads a model. See labs/README.md.
- **Case study:** A regional mobile and fibre operator: The case organisation is a fictional regional mobile and fibre operator that runs three applications behind one model gateway: a bilingual care assistant, a job that summarises calls, and an agent that handles billing disputes. Participants work as its AI cost engineer on one month of synthetic gateway logs (about 97,000 rows), a provider invoice, a key register, price sheets, 100 labelled tasks per application and a data classification register, all generated with a fixed seed and holding no real personal data.

## Outcomes

- LO1 (Applied): Compute cost per request and per session from prompt, output and cached tokens, retries, agent steps and accelerator-hours, given a month of usage traces and a synthetic invoice
- LO2 (Applied): Configure attribution, budgets and limits per team, application and environment on a model gateway, given three applications sharing one gateway
- LO3 (Performance): Evaluate model tiers, reasoning settings and a routing policy on the operator's own tasks, choosing by cost per successful outcome at a fixed quality floor, given 100 labelled tasks per application
- LO4 (Applied): Measure how prefix and semantic caching change cost, latency and answer correctness, including isolation between customers, given replayed traffic for the care assistant
- LO5 (Performance): Decide between hosted APIs and self-hosted models, and place and buy serving capacity, with break-even, utilisation, latency-objective and data-placement rules and committed against on-demand hours, given price sheets, throughput benchmarks and the operator's classification register
- LO6 (Performance): Deliver a cost review with three measured savings options to engineering and finance stakeholders, given an unseen capstone scenario

## Day 1: Where the money goes

A cost model that matches the invoice, the sessions that cost the most, who spent what, and budgets that hold

#### [day1#title] Where the money goes

*SDAIA Academy · AI Cost Engineering and Model Routing*

Day 1: A cost model that matches the invoice, the sessions that cost the most, who spent what, and budgets that hold

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · AE-312

#### [day1#agenda] Where the money goes

*Today*

- **Session 1 · The token cost model**: What a request costs: uncached, cached, output and reasoning tokens, and what the provider bills when a call fails
- **Session 2 · Agents, retries and long contexts**: Why an agent session costs far more than its number of steps suggests, and where retries and long contexts hide
- **Session 3 · Attribution and showback**: From one invoice to who spent what: keys, tags, a showback table and the costs nobody owns
- **Session 4 · Budgets and limits**: Budgets that warn and budgets that refuse, and why their scope decides who is refused

### Session 1: The token cost model

#### [day1#s1] The token cost model

*Session 1*

- Price one request from its token counts and a price sheet
- Explain why cached, reasoning and failed tokens change the bill
- Reconcile a cost model with an invoice line by line

Course map: Day 1 of 3, session 1 of 4

#### [day1#three-applications] A mobile and fibre operator runs three applications behind one gateway

*The case study*

- **Care assistant.** A bilingual care assistant. 37,974 requests in October, SAR 911.
- **Call-summary job.** A job that summarises calls. 25,633 tagged requests, SAR 846, and a pilot on a leased node.
- **Dispute agent.** An agent that handles billing disputes. 3,200 sessions, SAR 2,515.

All three call the provider through **one model gateway**: 97,318 logged attempts in October, and an invoice of SAR 8,242.62 for you to explain.

#### [day1#price-sheet] A request costs its tokens times the price of each kind

*Recap from AE-203*

| Tier | Input | Cached input | Output |
| --- | --- | --- | --- |
| `tier-s` | 0.60 | 0.06 | 2.40 |
| `tier-m` | 3.00 | 0.30 | 12.00 |
| `tier-l` | 12.00 | 1.20 | 48.00 |

SAR per million tokens. A synthetic price sheet for the labs, not a provider's.

> **The shape is what lasts.** Output costs several times input, cached input a fraction of it; the figures change every few months.

#### [day1#prefill-and-decode] Reading a prompt and writing an answer are different work

*Why the prices differ*

- **Prefill.** Reads the whole prompt in one pass: cheap per token, paid on every call.
- **Decode.** Writes one token per pass: dear per token, and it sets the latency.
- **Cached prefix.** A prompt start already read is billed at a fraction of the input price.

One answer of the care assistant: 6,831 tokens in, 199 out, SAR 0.0229, of which **90%** is input.

#### [day1#four-kinds-of-token] A log row holds four kinds of token, and they overlap

*The cost model*

```python
# file: the cost of one row, in SAR
uncached = input_tokens - cached_tokens        # input INCLUDES cached
cost = ( uncached          * price["input"]
       + cached_tokens     * price["cached_input"]
       + (output_tokens + reasoning_tokens) * price["output"]   # output EXCLUDES reasoning
       ) / 1e6
```

> **What goes wrong.** Providers and gateways define these fields differently: check whether input includes cached tokens and output includes reasoning.

#### [day1#what-a-failure-costs] A failed call can still be a billed call

*Retries*

| Status in the log | What happened | Billed? |
| --- | --- | --- |
| `ok` | The answer arrived | Yes |
| `timeout` | The client gave up; the provider had started to answer | Yes: the prompt and what was written so far |
| `error` | The provider refused the request | No |

October has 1,751 timeouts in the log. They cost SAR 57 and nobody received their answers.

#### [day1#close-for-the-wrong-reasons] The naive model is 2% off, for two large reasons that cancel

*Lab 1.1 · the result*

| Cost model | SAR | Against the invoice |
| --- | --- | --- |
| Naive: successful rows, input and output | 4,870.75 | +2.1% |
| + cached input at the cached price | 3,076.23 | -35.5% |
| + reasoning tokens as output | 4,651.17 | -2.5% |
| + billed timeouts | 4,708.59 | -1.3% |

> **Close is not correct.** Two errors that cancel break when the traffic mix changes.

#### [day1#accelerator-hours] A leased accelerator is paid by the hour, used or idle

*The other unit of cost*

- The call-summary job's pilot leased one node for 8 hours a night: **248 hours at SAR 14**, SAR 3,472 on the invoice.
- It served 4,500 summaries and was busy **18%** of its leased time.

- **0.772** SAR per summary on the node
- **0.033** SAR for the same job on the API

#### [day1#reconcile-by-line] Reconcile by invoice line, and give the gap a name

*The evidence for this outcome*

1. **1 · Quantities** tokens by model and kind, from the log
2. **2 · Lines** beside each invoice line
3. **3 · Gap** what has no row of yours

The gateway's lines match the log token for token: SAR 8,180.59 against 8,242.62, a **0.75%** gap, all on a key the gateway never issued.

#### [day1#check-cost-model] A model that is 1% under

*Checkpoint*

**Question:** A cost model sums the log's successful rows and lands 1% under the invoice in a calm month. The next month has a two-hour provider incident. What happens to the gap?

- A. It stays near 1%, because failed calls are not billed
- B. It shrinks, because fewer requests succeed
- C. It widens, because timeouts are billed and the model leaves them out
- D. It moves at random from month to month

#### [day1#lab-1-1] A cost model that matches the invoice

Lab 1.1 · 25 min

Compute cost per request for the three applications and reconcile it with the synthetic invoice: from a naive model that is close for the wrong reasons to one that matches line by line, within 2% in total.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D1_1_cost_model.ipynb)

- [ ] Price one request by hand from the price sheet (5 min)
- [ ] The month with a naive model, against the invoice (5 min)
- [ ] Add cached tokens, reasoning tokens and billed failures (7 min)
- [ ] Add the accelerator-hours of the pilot node (4 min)
- [ ] Reconcile line by line and state the gap (4 min)
- [ ] ✱ Stretch: Find the spend the gateway never saw

### Session 2: Agents, retries and long contexts

#### [day1#s2] Agents, retries and long contexts

*Session 2*

- Compute cost per session from request rows
- Split a session into first attempts, retries, context growth and extra steps
- Size the saving of a step budget and of a trimmed tool result

Course map: Day 1 of 3, session 2 of 4

#### [day1#session-is-the-unit] An agent's bill is counted in sessions, not in requests

*The unit of work*

- **0.72** SAR, the median session of the dispute agent
- **11.07** SAR, its most expensive session
- **15x** the median, in one session of 70 steps

The ten dearest sessions of October all belong to the dispute agent; an average per request hides them.

#### [day1#every-step-resends] Every step resends everything before it

*Context growth*

- step 1: 3,980 tokens in, none cached
- step 2: 6,377 tokens in, 3,968 of them cached
- step 8: 9,441 tokens in, 9,088 cached
- step 70: 34,823 tokens in, 34,304 cached, after one billed timeout

> **Cost grows faster than steps.** Each prompt holds the earlier ones; half this session's cost came after step 44.

#### [day1#cache-carries-the-agent] An agent loop is affordable because its prefix is cached

*Cached tokens, again*

| Item | Value |
| --- | --- |
| The agent's month, as billed | SAR 2,515 |
| The same month with no cached token | SAR 4,339 |

- Each step's prompt starts with the previous step's prompt, so most of it is billed at the cached price.
- Breaking the prefix, with a new model or an edited history, pays the full input price.

#### [day1#retries-multiply] A retry resends the whole prompt, and an incident multiplies retries

*Retries*

- The worst session made **95 attempts for 70 steps**; 24 of them were billed timeouts.
- Immediate retries turn one incident into several times the load.
- Small in SAR, 1.5% of the agent's month; large in waiting.

- **What to configure.** Fewer attempts, a growing pause between them, and a circuit breaker that stops calling a provider that keeps failing.

#### [day1#four-parts-of-a-session] Split a session's bill into four parts

*Lab 1.2 · the split*

| Part | What it is | October, SAR | Share |
| --- | --- | --- | --- |
| Base | the steps within a budget of 12, at the first step's prompt size | 1,889.66 | 75.1% |
| Context growth | input beyond the first step's prompt | 455.25 | 18.1% |
| Extra steps | steps beyond the budget | 131.78 | 5.2% |
| Retries | billed attempts that did not succeed | 38.40 | 1.5% |

#### [day1#tool-that-returns-a-year] One tool without paging fills the context for the rest of the session

*Long contexts*

- In 124 of 3,200 sessions a tool returned a year of itemised bills, again on later calls.
- Those 4% hold SAR 188 of the SAR 455 of context growth.
- One reached 436,891 tokens in 8 steps: SAR 7.42.

- **The fix is in the tool.** Return the three bills the dispute names, with a way to ask for more.

#### [day1#three-fixes-sized] Three causes, three fixes, each with its size

*Measure before optimising*

| Cause | Fix | At stake in October |
| --- | --- | --- |
| The agent loops | a step budget and a stop rule for "pending" | SAR 131.78 |
| A tool returns too much | page and trim tool results | up to SAR 188.47 |
| Timeouts retried at once | fewer attempts, a pause, a circuit breaker | SAR 38.40 |

> **Size first.** The fix that sounds most urgent is not always the largest.

#### [day1#check-agent-cost] Twice the steps

*Checkpoint*

**Question:** After a tool change, the dispute agent takes 12 steps per session instead of 6. The prefix cache still works. What happens to a session's cost?

- A. It more than doubles, because each added step also resends a longer history
- B. It doubles, because cost is proportional to steps
- C. It barely moves, because the history is cached
- D. It stays the same, because only failed steps add cost

#### [day1#lab-1-2] The ten most expensive sessions

Lab 1.2 · 25 min

Find the ten most expensive sessions and attribute their cost to steps, retries and context growth, then size a fix for each cause.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D1_2_expensive_sessions.ipynb)

- [ ] Cost per session, and the top ten (5 min)
- [ ] Split each session: base, context growth, extra steps, retries (9 min)
- [ ] Read the worst session step by step (5 min)
- [ ] Three causes, three fixes and their size (6 min)
- [ ] ✱ Stretch: What the agent would cost without its prefix cache

### Session 3: Attribution and showback

#### [day1#s3] Attribution and showback

*Session 3*

- Attribute spend to team, application and environment through gateway keys and tags
- Produce a showback table that adds up to the invoice, with an unallocated row
- Compare two ways to allocate a cost that two teams share

Course map: Day 1 of 3, session 3 of 4

#### [day1#allocate-first] Allocate first, then optimise

*Attribution*

- One invoice, five teams: until spend has an owner, nobody has a reason to lower it.
- An owner is a **team**, an **application** and an **environment**.
- The gateway is where that is recorded, because every request passes through it.

- **At the operator.** The finance business partner gets one invoice a month and one question: whose is it?

#### [day1#keys-and-tags] A key says who is calling; a tag says what for

*Two mechanisms*

- **A gateway key.** Issued to one team, application and environment. Attribution is a join with the key register.
- **A tag on the request.** Sent by the application: `app=call-summary;caller=billing-agent`. Finer than a key, and only as reliable as the code that sets it.

> **Prefer keys.** A request without a key is refused; a tag can be left out, as on 8% of the shared key's requests.

#### [day1#shared-key] The register says one team spent SAR 1,157. Three things are inside

*Lab 1.3 · what the register hides*

| On `key-shared-legacy` | Requests | SAR |
| --- | --- | --- |
| Call-summary job, tagged | 25,633 | 846.21 |
| Another team's experiment on the large tier | 1,115 | 239.90 |
| No tag at all | 2,161 | 70.48 |

> **What goes wrong.** A key issued "for now", borrowed by another team for a week: SAR 0.215 a request against the call-summary job's 0.033.

#### [day1#unallocated-is-a-row] What nobody owns gets its own row

*Honest tables*

- **Untagged requests** on the shared key: SAR 70.48.
- **A provider key outside the gateway**: SAR 62.02, on the invoice and in no log.
- Together **1.6%** of the invoice: small, visible, and somebody's job to shrink.

- **Do not spread it.** Spreading it makes the table add up and removes the reason to fix the tags.

#### [day1#showback-table] The showback table adds up to the invoice

*Lab 1.3 · the result*

| Item | Value |
| --- | --- |
| Contact-centre analytics | SAR 4,318 · 52.4% |
| Billing operations | SAR 2,581 · 31.3% |
| Customer care | SAR 971 · 11.8% |
| Network analytics | SAR 240 · 2.9% |
| Unallocated | SAR 133 · 1.6% |

Contact-centre analytics leads because of the node lease, SAR 3,472, not because of the call-summary job's tokens.

#### [day1#showback-before-chargeback] Showback before chargeback

*A durable rule*

1. **1 · Showback** each team sees its spend; no money moves
2. **2 · Corrections** "that is not ours": tags and keys get fixed
3. **3 · Chargeback** budgets are charged, from a table people trust

> **Why the order.** The first tables are wrong in ways only the teams can see.

#### [day1#caller-or-owner] When one application calls another, there is no settled way to split the cost

*An open question*

- **Owner pays.** The call-summary job's team pays for every summary. Simple; it carries other teams' demand.
- **Caller pays.** The requesting team pays. Fairer on demand; the owner loses a reason to cut cost.

At the operator the rule moves **SAR 46.05** between two teams. State the rule on the table.

#### [day1#check-untagged] The untagged 8%

*Checkpoint*

**Question:** 8% of the requests on a shared key carry no tag. Finance wants the showback table finished today. What do you do with their cost?

- A. Give it to the team that owns the key
- B. Spread it over all teams by their share of spend
- C. Leave it out, since it cannot be attributed
- D. Report it in an "unallocated" row and open the fix: a key per application

#### [day1#lab-1-3] A showback table from gateway keys

Lab 1.3 · 25 min

Tag spend by team, application and environment through gateway keys and produce a showback table that adds up to the invoice.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D1_3_showback.ipynb)

- [ ] Join the usage log to the key register (5 min)
- [ ] Split the shared key by its tags (6 min)
- [ ] Showback by team, application and environment (7 min)
- [ ] Calls between applications: caller pays or owner pays (7 min)
- [ ] ✱ Stretch: Spread the idle accelerator-hours by tokens and by requests

### Session 4: Budgets and limits

#### [day1#s4] Budgets and limits

*Session 4*

- Write soft and hard budgets per application and environment
- Replay a spike and read which requests the gateway refused
- Choose between a budget and a rate limit for a given failure

Course map: Day 1 of 3, session 4 of 4

#### [day1#soft-and-hard] A soft budget tells someone; a hard budget refuses requests

*Budgets*

- **Soft level.** An alert when spend in the window crosses it. Nothing is refused.
- **Hard level.** Every later request in the scope is refused until the window ends.
- **Window and scope.** A day or a month; a key, an application, an environment, a team.

> **Use both.** Soft alone is ignored; hard alone is an outage without warning.

#### [day1#scope-decides] One budget for the whole gateway refused the wrong application

*17 October, replayed*

- A tool outage made the agent loop; the single daily budget, SAR 260, ran out before evening.
- Refused for the rest of the day: **474 requests of the care assistant**, 261 of the agent, 216 of the call-summary job.
- 229 customers of the care assistant got no answer in its busiest hours.

- **The budget worked.** It stopped the spend; its scope refused everyone.

#### [day1#levels-from-data] Levels come from the month's data, not from a round number

*Choosing the levels*

| Application | Median day | Highest normal day | Hard | Soft |
| --- | --- | --- | --- | --- |
| Care assistant | 32.9 | 36.0 | 60 | 48 |
| Call-summary job | 28.3 | 32.1 | 70 | 56 |
| Dispute agent | 79.9 | 106.6 | 165 | 132 |

SAR per day, October without the incident day. Hard at about one and a half times the highest normal day; soft at 80% of hard.

#### [day1#policy-as-data] The policy is a file you can review, replay and version

*Lab 1.4 · the policy*

```json
// file: policy of the lab's gateway model
{"window": "day",
 "budgets": [
   {"scope": "app", "match": "assistant",     "soft_sar": 48,  "hard_sar": 60},
   {"scope": "app", "match": "call-summary",  "soft_sar": 56,  "hard_sar": 70},
   {"scope": "app", "match": "billing-agent", "soft_sar": 132, "hard_sar": 165}],
 "rate_limits": [
   {"scope": "app", "match": "billing-agent", "requests_per_minute": 12}]}
```

#### [day1#hard-limit-trips] With budgets per application the hard limit trips on the agent only

*Lab 1.4 · the result*

- **39 min** from soft alert to hard limit
- **961** agent requests refused, in 28 sessions
- **0** requests of the care assistant refused
- **SAR 80** not spent that day

> **A refusal is not free.** 28 customers with a dispute: hand each to a person, and say so.

#### [day1#rate-limit-or-budget] A rate limit acts in a minute; a budget acts in a day

*Limits*

- **Rate limit.** Requests or tokens per minute, for bursts and loops. At 12 a minute the loop was slowed **2 hours 46 minutes** before the budget ran out.
- **Budget.** SAR per day or month. For the total. It does not notice a burst until the money is gone.

Cheapest of all: a step budget in the agent ends a loop at step 12.

#### [day1#check-budget-scope] Three applications, one budget

*Checkpoint*

**Question:** A gateway has one hard daily budget for all applications. An internal batch job doubles its volume. At the end of the afternoon the budget is reached. Who is refused in the evening?

- A. Only the batch job, since it caused the overspend
- B. Every application in the scope, the customer-facing one included
- C. Nobody: the gateway sends an alert and keeps serving
- D. The applications with the lowest priority first

#### [day1#lab-1-4] Soft and hard budgets, and a spike

Lab 1.4 · 25 min

Set soft and hard budgets per application on the gateway and trip the hard limit with the replayed spike of day 17, without refusing the care assistant.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D1_4_budgets.ipynb)

- [ ] Read the policy and replay a calm day (5 min)
- [ ] Replay the spike under one global budget (5 min)
- [ ] Budgets per application: soft and hard (8 min)
- [ ] Trip the hard limit and read the gateway log (4 min)
- [ ] A requests-per-minute limit for the agent (3 min)
- [ ] ✱ Stretch: A budget per environment, so that staging cannot spend production money

#### [day1#wrap-up] Where the money goes

*Day 1 · three things to keep*

- **Cost follows tokens, steps and utilisation.** Four kinds of token, billed failures, sessions that grow, and hours that are paid idle.
- **Measure before optimising.** Reconcile with the invoice, split the bill into parts, size each fix.
- **Allocate, then limit.** Keys per application, an unallocated row, showback first, budgets whose scope matches what they protect.

#### [day1#next] Route and cache

*Tomorrow*

The quality floor first, in Arabic and English; then the cheapest configuration that keeps it, a router, and two caches measured before they are trusted.

- Optional: a free key for a hosted model, for one step of Lab 2.1. Without it the step uses supplied outputs.
- Read the 100 tasks of one application in `labs/data/eval/`.

## Day 2: Route and cache

The cheapest configuration that keeps the quality floor, a router with a fallback, and two caches measured

#### [day2#title] Route and cache

*SDAIA Academy · AI Cost Engineering and Model Routing*

Day 2: The cheapest configuration that keeps the quality floor, a router with a fallback, and two caches measured

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · AE-312

#### [day2#agenda] Route and cache

*Today*

- **Session 1 · Own tasks, several settings**: Choosing a tier and a reasoning setting on your own tasks, with a quality floor in each language
- **Session 2 · Routing and cascades**: Sending each request to the cheapest tier that can do it, and paying for the times it could not
- **Session 3 · Prompt layout for prefix caching**: A provider reuses a prompt only as far as it is identical from its first token: lay the prompt out for that
- **Session 4 · Semantic caches and their risks**: Answering a new question with an old answer: hit rates, wrong answers, stale answers and one customer seeing another's

#### [day2#review-day-1] Which request is on the bill?

*Review of Day 1*

**Question:** A prompt of 20,000 tokens, 19,200 of them cached. The client times out after the provider wrote 300 tokens. How is this attempt billed?

- A. Not at all, because no answer arrived
- B. 800 input tokens at the input price, 19,200 at the cached price, 300 at the output price
- C. 20,000 tokens at the input price and 300 at the output price
- D. 20,000 at the input price, 19,200 more at the cached price, 300 at the output price

### Session 1: Own tasks, several settings

#### [day2#s1] Own tasks, several settings

*Session 1*

- Write a code grader for the care assistant and score six configurations
- Report quality, latency and cost per task, split by language
- Validate a shorter prompt in both languages, and check supplied results against a live rerun

Course map: Day 2 of 3, session 1 of 4

#### [day2#floor-first] Set the quality floor first, then cut cost

*The order of work*

1. **1 · Floor** the owner states the lowest acceptable pass rate
2. **2 · Measure** every candidate on your own tasks
3. **3 · Choose** the cheapest candidate above the floor

> **What goes wrong.** The floor is set wherever a cheap choice lands.

#### [day2#own-tasks] A leaderboard does not know your plans or your customers' Arabic

*Own-task evaluation*

- **100 labelled tasks per application**, half English, half Arabic.
- **A grader in code**: the required facts, in the customer's language.
- **Every candidate on the same tasks**, with tokens and latency recorded.

- **One task of the care assistant.** كم سعر باقة Data 55 في الشهر وماذا تشمل؟
  Must include: 55, 10. Language: Arabic.

#### [day2#six-configurations] Six configurations on 100 tasks: quality, latency, cost

*Lab 2.1 · the care assistant*

| Tier | Reasoning | Pass rate | Median latency | SAR per task |
| --- | --- | --- | --- | --- |
| `tier-s` | off | 83% | 1.1 s | 0.0050 |
| `tier-s` | high | 85% | 3.6 s | 0.0065 |
| `tier-m` | off | 95% | 1.8 s | 0.0257 |
| `tier-m` | high | 96% | 6.7 s | 0.0333 |
| `tier-l` | off | 97% | 2.8 s | 0.1020 |
| `tier-l` | high | 98% | 10.6 s | 0.1347 |

#### [day2#floor-per-language] The small tier passes in English and fails in Arabic

*The floor holds in each language*

| Item | Value |
| --- | --- |
| tier-s · English | 92% |
| tier-s · Arabic | 74% |
| tier-m · English | 96% |
| tier-m · Arabic | 94% |

Floor: 92% in each language. The average of 83% hides who pays: six in ten of the care assistant's customers write in Arabic.

#### [day2#what-reasoning-buys] Reasoning is paid in tokens and seconds: buy it where it helps

*Reasoning settings*

- **The care assistant, a lookup.** Medium tier: 95% to 96%, one task, for 30% more cost and 1.8 s to 6.7 s.
- **The dispute agent, a decision in steps.** Medium tier: 76% to 91%. Without reasoning, no tier reaches the floor of 90%.

#### [day2#three-applications-three-answers] Three applications, three different answers

*The results table*

| Application | Runs on | Cheapest above the floor | Finding |
| --- | --- | --- | --- |
| Care assistant | tier-m, off | tier-m, off | right-sized; routing is next |
| Call-summary job | tier-m, off | tier-s, off: 94%, SAR 0.0067 a task | 79% cheaper per task at the floor |
| Dispute agent | tier-l, high | tier-m, high: 91%, SAR 0.21 a task | at the floor: not settled |

#### [day2#trim-then-retest] A shorter prompt ships only after the evaluation passes in each language

*Lab 2.1 · step 4*

| The care assistant's prompt, medium tier | Input tokens | English | Arabic |
| --- | --- | --- | --- |
| Full | 7,862 | 96% | 94% |
| Duplicated rules removed | −23% | 96% | 94% |
| Three sections, chosen from English logs | −63% | 96% | 82% |

#### [day2#what-to-trim] Cut text paid at the full price; keep what one language needs

*Prompt trimming*

- **Cut first.** Repeated rules, sections no task cites, history the question does not use.
- **Test before cutting.** Examples only one language relies on; text the cache already makes cheap.

#### [day2#one-task-is-two-points] With 50 tasks per language, one task is two points

*How much a table can say*

- 94% and 92% differ by **one task**. Do not rank on that.
- A configuration on the floor has passed once, on this sample.

- **Report it this way.** "45 of 50, floor 46" is harder to misread than "90%".

#### [day2#check-the-recording] Supplied outputs are a recording: check a sample of it live

*Lab 2.1 · step 5*

1. **1 · Sample** ten tasks, five per language
2. **2 · Rerun** the same prompt, live
3. **3 · Compare** the same grader; read each disagreement

> **What it proves.** The prompt, task and grader work live. A free model does not confirm the tier's pass rates.

#### [day2#check-floor-language] 95% overall

*Checkpoint*

**Question:** A cheaper configuration scores 50 of 50 in English and 45 of 50 in Arabic. The floor is 92% in each language. What do you report?

- A. It passes: 95% is above the floor
- B. It passes if the floor for Arabic is lowered to 90%
- C. It fails and should be dropped from the table
- D. It fails the floor in Arabic; it is a candidate for English traffic only

#### [day2#lab-2-1] Three tiers, two reasoning settings, your own tasks

Lab 2.1 · 25 min

Score supplied outputs of three model tiers at two reasoning settings on 100 tasks for quality, latency and cost, test two shorter prompts against the floor, and rerun ten tasks live.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D2_1_own_tasks.ipynb)

- [ ] A grader for the care assistant (5 min)
- [ ] Score six configurations: quality, latency, cost (6 min)
- [ ] Split by language and apply the quality floor (5 min)
- [ ] Two shorter prompts, checked in both languages (4 min)
- [ ] Rerun ten tasks live and compare (5 min)
- [ ] ✱ Stretch: The same table for the call-summary job and the dispute agent

### Session 2: Routing and cascades

#### [day2#s2] Routing and cascades

*Session 2*

- Build a cascade with a quality check that needs no label and a fallback on errors
- Measure cost per successful outcome, failed first attempts included
- Write a router configuration that keeps the floor in Arabic and English, judged on the traffic it keeps on the cheap tier

Course map: Day 2 of 3, session 2 of 4

#### [day2#not-every-request] Most requests do not need the tier that the hardest ones need

*Routing*

- **5x** the price of tier-m over tier-s
- **46 of 50** English tasks the small tier gets right
- **37 of 50** Arabic tasks it answers right

A router sends each request to the cheapest tier that can do it.

#### [day2#three-kinds-of-router] Three ways to decide where a request goes

*Tiers, cascades and learned routers*

- **A rule before the call.** By language, application or intent. As good as the measurement behind it.
- **A cascade.** Try the cheap tier, check, escalate on failure. Pays twice for escalations.
- **A learned router.** A small model predicts whether the cheap tier will do. Needs its own evaluation.

Lab 2.2 builds the first two. All are judged by cost per successful outcome.

#### [day2#check-without-label] In production nobody tells the router that an answer was wrong

*The quality check of a cascade*

- **What a check can see.** An error, an empty answer, the wrong language, a hedge, a broken schema.
- **What it cannot see.** A fluent answer, in the right language, with the wrong fee.

> **Measure the check too.** On labelled tasks: failures caught, failures let through, right answers rejected.

#### [day2#what-the-check-misses] The check catches the visible failures; in Arabic most are not visible

*Lab 2.2 · the check, measured*

| Failures of the small tier | English | Arabic |
| --- | --- | --- |
| Caught by the check, escalated | 2 | 5 |
| Let through: confident and wrong | 2 | 8 |
| Right answers rejected | 0 | 0 |

A plain cascade ends at 48 of 50 in English and **42 of 50 in Arabic**: below the floor.

#### [day2#cost-per-successful-outcome] Failed first attempts are paid: divide all spend by the successes

*The number to choose by*

```python
# file: cost per successful outcome
spend     = sum(cost of EVERY attempt, the rejected ones too)
successes = number of requests whose final answer was right
cost_per_successful_outcome = spend / successes
```

> **Two ways to fool yourself.** Counting only the final attempt flatters a cascade; dividing by requests flatters a tier that is cheap and wrong.

#### [day2#router-results] The router that keeps both floors costs 38% less per success

*Lab 2.2 · the result*

| Policy | English | Arabic | SAR per success | Floor |
| --- | --- | --- | --- | --- |
| Always tier-s | 92% | 74% | 0.0060 | fails |
| Always tier-m | 96% | 94% | 0.0271 | holds |
| Cascade, s then m | 96% | 84% | 0.0075 | fails |
| Cascade for English, Arabic direct to m | 96% | 94% | 0.0167 | holds |

100 tasks, half in each language; supplied outputs.

#### [day2#judge-the-routed-traffic] Judge a router on the traffic it sends to the cheap tier

*Lab 2.2 · after the router*

- **83%** the small tier on all 100 tasks
- **46 of 48** answers the router keeps on it, all English
- **92%** the floor

The average includes requests the router never sends there. Grade a monthly sample of the kept answers, by language.

#### [day2#fallback-is-not-escalation] A fallback answers an outage; an escalation answers a doubt

*Two reasons to call a second model*

- **Fallback.** The first model errored after its retries; the gateway calls another. Protects availability.
- **Escalation.** The check rejected the answer; the router calls a stronger tier. Protects quality.

- A fallback target must pass the same floor, or an outage becomes a quality incident.

#### [day2#switching-costs-cache] A cache belongs to one model: a switch in mid-conversation starts cold

*Cache cost of switching models*

- **0.0047** SAR, a turn on tier-m with a warm cache
- **0.0247** SAR, the same turn right after a switch

- The new tier has never seen the prompt: **5.3 times** a warm turn.
- Route a conversation once, at its start.

#### [day2#check-cascade-cost] What the cascade costs

*Checkpoint*

**Question:** A cascade sends 100 requests to a tier at SAR 0.005; 20 fail the check and go on to one at SAR 0.025. 95 final answers are right. What is the cost per successful outcome?

- A. SAR 0.0105: all 120 calls are paid, divided by 95 successes
- B. SAR 0.0100: total spend divided by 100 requests
- C. SAR 0.0095: 80 cheap calls and 20 dear ones, divided by 95
- D. SAR 0.0150: the mean of the two tiers' prices

#### [day2#lab-2-2] A two-tier router with a quality check

Lab 2.2 · 25 min

Build a two-tier router with a quality check and fallback and measure cost per successful outcome against always using one tier.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D2_2_router.ipynb)

- [ ] Baselines: always small, always medium (4 min)
- [ ] A quality check that needs no label (6 min)
- [ ] The cascade, with fallback on errors (8 min)
- [ ] Cost per successful outcome, and the router file (7 min)
- [ ] ✱ Stretch: What a tier switch in the middle of a session costs in cache

### Session 3: Prompt layout for prefix caching

#### [day2#s3] Prompt layout for prefix caching

*Session 3*

- Explain how a prefix cache matches and how long it keeps an entry
- Find what breaks the shared prefix of two prompts
- Measure hit rate, cost, time to first token and total time before and after a new layout

Course map: Day 2 of 3, session 3 of 4

#### [day2#nothing-cached] The care assistant resends 8,400 tokens per request and none of them is cached

*The care assistant in October*

| Part of the prompt | Tokens |
| --- | --- |
| Clock | 14 |
| Customer profile | 27 |
| Instructions and plan sheet | 1,593 |
| Policy sections | 6,706 |
| History and question | 13 and up |

- 99% of the prompt is the same for every customer.
- The log shows **0** cached tokens for the care assistant.

#### [day2#how-a-prefix-cache-matches] A prompt is reused only as far as it is identical from its first token

*How a prefix cache works*

- **From the start.** Compared from token 1; the first difference ends the match.
- **A minimum, in steps.** One provider caches from 1,024 tokens, in steps of 128.
- **For minutes.** An unused entry expires after about 5 minutes; a use refreshes it.

#### [day2#three-breakers] Three things break the shared prefix, and one is invisible in the template

*Lab 2.3 · the diagnosis*

| Layout | Two prompts are equal up to token | What differs there |
| --- | --- | --- |
| Today | 13 | a clock with seconds in the first line |
| Clock moved to the end | 2 | the customer's profile |
| Profile after the policies | 1,597 | the policy sections, in another order each time |
| Policy sections sorted | 8,301 | the two customers' profiles |

#### [day2#stable-first] Stable first, variable last

*Prompt layout*

1. **1 · Same for everyone** instructions, plan sheet, policy sections in a fixed order
2. **2 · Same in a conversation** profile, then history
3. **3 · New each request** the question, then the clock

> **History is a prefix too:** turn 2 extends turn 1.

#### [day2#before-and-after] The same words in another order: 82% cheaper and first token sooner

*Lab 2.3 · the result*

- **0 → 98%** of input tokens read from the cache
- **60.19** SAR for two busy hours before
- **10.73** SAR after
- **-47%** median time to first token, 578 to 307 ms

2,219 replayed requests of two evening hours.

#### [day2#first-token-or-last] Streaming moves the first token, not the last one, and not the bill

*Streaming and time to first token*

| Median, two busy hours | First token | Whole answer |
| --- | --- | --- |
| Before the new layout | 578 ms | 1,714 ms |
| After | 307 ms | 1,441 ms |

Every output token is still generated and billed: about 7 ms each.

#### [day2#which-time-to-promise] A chat promises the first token; a summary promises the whole answer

*Choosing the objective*

- **The care assistant, streamed.** The objective is time to first token. A cached prefix shortens it; a shorter answer does not.
- **The call-summary job, read whole.** The objective is total time. Fewer output tokens shorten it; streaming does not.

#### [day2#when-caching-loses] A cache pays when entries are reused before they expire

*The limits of the result*

| 45 requests, several minutes apart | Hit rate | SAR |
| --- | --- | --- |
| No cache | 0% | 1.214 |
| 5-minute entries, writes at 1.25 times input | 16% | 1.297 |
| One-hour entries, writes at 2 times input | 98% | 0.282 |

> **Do not multiply the peak by the month.** At night entries expire unread; with a write premium the cache costs more than none.

#### [day2#check-prefix] The template looks right

*Checkpoint*

**Question:** A template puts 6,000 tokens of instructions and retrieved policy text first and the question last. Traffic is steady; almost no request shows cached tokens. What do you check first?

- A. Whether the cache lifetime is too short
- B. Whether the prompt is too short to be cached
- C. Whether two real prompts are identical token for token in that first part
- D. Whether a larger tier caches better

#### [day2#lab-2-3] Prompt layout for prefix reuse

Lab 2.3 · 25 min

Move stable content to the front of the care assistant's prompt and measure the cache hit rate and cost on two hours of replayed traffic.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D2_3_prefix_cache.ipynb)

- [ ] Replay the current layout through the prefix cache (5 min)
- [ ] Find what breaks the prefix (5 min)
- [ ] Reorder: stable first, variable last (8 min)
- [ ] Hit rate, cost and time to first token, before and after (7 min)
- [ ] ✱ Stretch: A quiet period: when does a cache with a write premium lose money?

### Session 4: Semantic caches and their risks

#### [day2#s4] Semantic caches and their risks

*Session 4*

- Measure hit rate and wrong-answer rate of a semantic cache at several thresholds
- Scope cache entries so that no answer crosses customers
- Write the isolation test that proves it

Course map: Day 2 of 3, session 4 of 4

#### [day2#response-caches] A response cache skips the model: it serves an answer it gave before

*The other kind of cache*

- **Prefix cache.** At the provider. The model still answers; it cannot return a wrong answer.
- **Exact response cache.** The same question, word for word, gets the stored answer.
- **Semantic response cache.** A question close enough to a stored one, by a similarity threshold, gets its answer.

> **A new failure.** An answer that was right for another question, day or customer.

#### [day2#hits-and-wrong-answers] A hit rate is half of a measurement

*Lab 2.4 · a cache with no scope*

| Cache | Hit rate | Wrong answers, of all questions | Another customer's answer |
| --- | --- | --- | --- |
| Exact match | 44.6% | 20.5% | 490 |
| Semantic, threshold 0.80 | 74.8% | 42.2% | 490 |
| Semantic, threshold 0.90 | 54.8% | 25.2% | 490 |
| Semantic, threshold 0.95 | 45.5% | 20.7% | 490 |

2,400 labelled questions to the care assistant over a month.

#### [day2#close-is-not-same] Two questions that differ in the one word that matters

*What a wrong hit looks like*

**Asked:** بعد الانتقال والهاتف الثابت في القرية: لا توجد بيانات. ماذا أفعل؟

**Served from the cache (weak example):** The answer stored for: بعد الانتقال والهاتف الثابت في القرية: رمز الخطأ 31. ماذا أفعل؟

"No data" and "error code 31" are close enough at 0.80.

#### [day2#isolation-is-not-a-threshold] No threshold stops one customer's answer reaching another

*Isolation between customers*

- "What is my current balance?" from two customers is the **same question**: similarity 1.
- The **data** differs: 490 answers crossed at every threshold.

- **This is a disclosure.** A balance shown to the wrong person is personal data disclosed: an incident for the data protection officer, not a quality metric.

#### [day2#scope-the-entries] Scope every entry by whose data produced it, and test that nothing crosses

*Lab 2.4 · the fix and its test*

```python
# file: Lab 2.4
def scope_of(q):                      # known when the answer is written
    return f"customer:{q['customer']}" if q["used_customer_data"] else "public"

def test_no_answer_crosses_customers(served):
    assert served.crossed.sum() == 0
```

- An answer that read the account lives in that customer's partition.
- The test needs no labels: it fails unscoped and passes scoped.

#### [day2#choose-the-threshold] With isolation fixed, the threshold trades hits for wrong answers

*Lab 2.4 · the scoped cache*

| Scoped cache, threshold | Hit rate | Wrong answers, of all questions | Crossed |
| --- | --- | --- | --- |
| 0.80 | 54.7% | 21.8% | 0 |
| 0.90 | 34.6% | 4.8% | 0 |
| 0.95 | 25.4% | 0.3% | 0 |

At most 1% wrong allowed: 0.95, a quarter of questions served without the model.

#### [day2#stale-answers] A cached answer is right until the world changes

*Staleness*

- A plan's price changed on day 15; the cache served the **old price twice** after it.
- A 3-day lifetime removes both and cuts hits from 25.4% to **8.9%**.
- Better: tag each entry with the plan sheet's version; a new version drops those entries at once.

- **Ask of any cache.** Whose data is in it? How long is it true? What tells it the truth changed?

#### [day2#check-semantic-cache] The balance of another customer

*Checkpoint*

**Question:** A semantic cache at 0.90 served one customer another customer's balance. The team proposes a threshold of 0.97. What do you answer?

- A. Agreed: at 0.97 only near-identical questions match
- B. It will not help: partition entries by customer when the answer used account data, and test it
- C. Use a stronger embedding model so the two questions separate
- D. Give the entries a lifetime of one hour

#### [day2#lab-2-4] A semantic cache and its wrong answers

Lab 2.4 · 25 min

Add a semantic cache to the care assistant, measure hit and wrong-answer rates at three thresholds and test that no answer crosses customers.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-312/blob/main/labs/D2_4_semantic_cache.ipynb)

- [ ] An exact-match cache as the baseline (4 min)
- [ ] A semantic cache at three thresholds (7 min)
- [ ] The wrong-answer rate from labelled questions (6 min)
- [ ] An isolation test: failing, then passing (8 min)
- [ ] ✱ Stretch: A price changes on day 15: how long does the cache serve the old one?

#### [day2#wrap-up] Route and cache

*Day 2 · three things to keep*

- **The floor first, per language.** Own tasks, counts beside percentages; every prompt change retested.
- **Cost per successful outcome.** Every attempt is paid; a router is judged on the traffic it keeps.
- **Measure a cache before trusting it.** Layout for a prefix cache; wrong answers, isolation and staleness for a response cache.

#### [day2#next] Host, place and buy

*Tomorrow*

Data placement before any price; then utilisation, a batch tier, the cost of a resolved dispute, and where twelve small models run.

- Read `labs/data/hosting/classification_register.csv`: six rows.
- Pick one saving from today you would defend to a finance partner, with its risk.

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

## Capstone: Capstone: the cost review, defended

An unseen scenario, a repository with measured results, a two-page review and a ten-minute live defence

#### [capstone#title] Capstone: the cost review, defended

*SDAIA Academy · AI Cost Engineering and Model Routing*

Capstone: An unseen scenario, a repository with measured results, a two-page review and a ten-minute live defence

AI Engineering Track · 3 teaching days + capstone day · 10 min talk and demo · AE-312

#### [capstone#agenda] How the presentations run

*Capstone*

- **Expectations and final prep**: the rubric, a last rehearsal, then the first presentations
- **Presentations**: ten minutes each, the assessor's questions included
- **Review and closing**: peer feedback, the trainer's review, what next

#### [capstone#rubric] The rubric

*How presentations are scored*

| Item | Value |
| --- | --- |
| Cost model accuracy | 20% |
| Routing evaluation | 25% |
| Caching evidence | 20% |
| Hosting analysis | 20% |
| Review quality | 15% |

> **Every figure in the review is printed by a cell of the notebook.** A saving without a measurement is a plan, not a result.

#### [capstone#format] 10 minutes for each defence

*Format*

- **1 · The month · 2 minutes.** Three numbers and the decision you ask for. Your review is on the screen.
- **2 · One figure, live · 5 minutes.** The assessor picks a savings figure. You recompute it from the log and say what it includes and what it leaves out.
- **3 · One routing decision · 3 minutes.** The assessor selects it. Which requests go where, what the check misses, what would change your mind.

> **No assistant during the defence.** Peer feedback after each one: a strength, a question and a suggestion.

#### [capstone#running-order] Who presents when

*Running order*

| # | Presenter | Scenario |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first presentation*

Run the notebook from the top once, rehearse one recomputation with a timer, open your review on this screen.

#### [capstone#now-presenting] Defence

*Now presenting*

#### [capstone#review] What the presentations showed

*Trainer review*

- **Strongest patterns.** What several projects got right.
- **Common gaps.** What most projects would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **Your review stays yours:** run it on one month of your own entity's usage log, with the outcome its owner names.
- **The follow-up task:** within a month, bring one saving that reached an invoice, with the quality figure beside it.
- **Next Academy courses:** AE-307 for cluster capacity planning, AE-401 for the serving engine and its optimisation.

#### [capstone#thanks] Thank you

*SDAIA Academy*

AI Cost Engineering and Model Routing
