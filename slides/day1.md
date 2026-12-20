---
course: "AI Cost Engineering and Model Routing"
code: "AE-312"
version: "2027.5.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-312/slides/day1.html"
---

# AI Cost Engineering and Model Routing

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

#### [day1#course-map] The course at a glance

*AI Cost Engineering and Model Routing*

### Session 1: The token cost model

#### [day1#s1] The token cost model

*Session 1*

- Price one request from its token counts and a price sheet
- Explain why cached, reasoning and failed tokens change the bill
- Reconcile a cost model with an invoice line by line

Course map: Day 1 of 3, session 1 of 4

#### [day1#course-assumes] What this course assumes you know

*Refresher*

- A token is a piece of text that a model reads or writes as one unit; prices and limits count tokens.
- A model gateway is one service that every model call passes through: it checks the caller's key and logs the call.
- A client that stops waiting for an answer has hit a timeout; sending the request again is a retry.
- An agent is a model that works through a task in steps, calling tools: functions that your code runs for it.

More depth: AE-203.

#### [day1#three-applications] A mobile and fibre operator runs three applications behind one gateway

*The case study*

- **Care assistant.** Answers customers in Arabic and English. 37,974 requests in October, SAR 911.
- **Call-summary job.** Summarises calls after they end. 25,633 requests, SAR 846, and a pilot on a rented server.
- **Dispute agent.** Handles billing disputes, step by step. 3,200 sessions, one per dispute: SAR 2,515.

In October the gateway logged 97,318 attempts, and the invoice was **SAR 8,242.62**. Your job is to explain it.

#### [day1#price-sheet] A request costs its tokens times the price of each kind

*The price sheet*

| Tier | Input | Cached input | Output |
| --- | --- | --- | --- |
| `tier-s` | 0.60 | 0.06 | 2.40 |
| `tier-m` | 3.00 | 0.30 | 12.00 |
| `tier-l` | 12.00 | 1.20 | 48.00 |

SAR per million tokens, synthetic. A tier is one size of model; cached input is prompt text the provider has already read.

> **The shape is what lasts.** Output costs several times input, cached input a fraction of it; the figures change every few months.

#### [day1#prefill-and-decode] Reading a prompt and writing an answer are different work

*Why the prices differ*

- **Prefill.** Reads the whole prompt in one pass: cheap per token, paid on every call.
- **Decode.** Writes one token per pass: dear per token, and it sets most of the latency, the wait for the answer.
- **Prefix cache.** Keeps the start of a prompt already read; reusing it is billed at the cached price.

One answer of the care assistant: 6,831 tokens in, 199 out.

It cost SAR 0.0229, **90%** of it input.

#### [day1#four-kinds-of-token] A log row holds four kinds of token, and they overlap

*The cost model*

Reasoning tokens are written by the model before its answer and never shown to the user.

```python
# file: the cost of one row, in SAR
uncached = input_tokens - cached_tokens        # input INCLUDES cached
cost = ( uncached          * price["input"]
       + cached_tokens     * price["cached_input"]
       + (output_tokens + reasoning_tokens) * price["output"]   # output EXCLUDES reasoning
       ) / 1e6
```

> **What goes wrong.** Providers and gateways define these fields differently: check whether input includes cached tokens and output includes reasoning.

#### [day1#what-a-failure-costs] The answer never arrived. Who pays for the call?

*Failed calls*

| Status in the log | What happened | Billed? |
| --- | --- | --- |
| `ok` | The answer arrived | Yes |
| `timeout` | The client gave up; the provider had started to answer | Yes: the prompt and what was written so far |
| `error` | The provider refused the request | No |

October has 1,751 timeouts in the log. They cost SAR 57 and nobody received their answers.

#### [day1#close-for-the-wrong-reasons] The first model lands near the invoice. Is it a good model?

*Four cost models*

| Cost model | SAR | Against its token lines, 4,770.62 |
| --- | --- | --- |
| Naive: successful rows, input and output | 4,870.75 | +2.1% |
| + cached input at the cached price | 3,076.23 | -35.5% |
| + reasoning tokens as output | 4,651.17 | -2.5% |
| + billed timeouts | 4,708.59 | -1.3% |

> **Close is not correct.** Two large errors cancelled; they stop cancelling when the traffic mix changes.

#### [day1#accelerator-hours] The call-summary pilot ran on a rented server. What did one summary cost?

*The other unit of cost*

- The server, a node, holds an accelerator: a chip built to run models fast.
- It is paid by the hour, used or idle: **248 hours at SAR 14**, SAR 3,472 on the invoice.
- It served 4,500 summaries and was busy **18%** of its leased time.

- **0.033** SAR for the same job on the provider's API
- **0.772** SAR per summary on the node

#### [day1#reconcile-by-line] Reconcile: set the model beside the invoice line by line, and name the gap

*From log to invoice*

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

#### [day1#session-is-the-unit] One dispute is one session. How far apart are their bills?

*The unit of work*

- **0.72** SAR, the median session of the dispute agent
- **11.07** SAR, the dearest: 15 times the median
- **70** steps in that session; most take 3 to 11

Count an agent's bill in sessions: the ten dearest of October are all disputes, and an average per request hides them.

#### [day1#every-step-resends] What does each step of a session send to the model?

*The dearest session*

- step 1: 3,980 tokens in, none cached
- step 2: 6,377 tokens in, 3,968 of them cached
- step 8: 9,441 tokens in, 9,088 cached
- step 70: 34,823 tokens in, 34,304 cached, after one billed timeout

> **That is context growth.** Each prompt holds everything before it, so cost grows faster than steps: half this session's cost came after step 44.

#### [day1#cache-carries-the-agent] What would the agent's month cost without the prefix cache?

*The dispute agent's month*

| Item | Value |
| --- | --- |
| The agent's month, as billed | SAR 2,515 |
| The same month with no cached token | SAR 4,339 |

- Each step's prompt starts with the previous step's prompt, so most of it is billed at the cached price.
- Breaking the prefix, with a new model or an edited history, pays the full input price.

#### [day1#retries-multiply] A retry resends the whole prompt, and an incident multiplies retries

*Retries*

- The dearest session made **95 attempts for 70 steps**; 24 of them were billed timeouts.
- Immediate retries turn one incident into several times the load.
- Small in SAR; large in waiting.

- **What to configure.** Fewer attempts, a growing pause between them, and a circuit breaker: it stops calling a provider that keeps failing.

#### [day1#four-parts-of-a-session] Split a session's bill into four parts

*The agent's bill*

| Part | What it is | October, SAR | Share |
| --- | --- | --- | --- |
| Base | steps within a step budget, a limit on steps (here 12), at the first step's prompt size | 1,889.66 | 75.1% |
| Context growth | input beyond the first step's prompt | 455.25 | 18.1% |
| Extra steps | steps beyond the budget | 131.78 | 5.2% |
| Retries | billed attempts that did not succeed | 38.40 | 1.5% |

#### [day1#tool-that-returns-a-year] Eight ordinary steps cost SAR 7.42. What happened?

*Another dear session*

- A tool returned a year of itemised bills, again on later calls: the prompt reached 436,891 tokens.
- The same thing happened in 124 of 3,200 sessions. Those 4% hold SAR 188 of the SAR 455 of context growth.

- **The fix is in the tool.** Page its result: return the three bills the dispute names, with a way to ask for more.

#### [day1#three-fixes-sized] Three causes, three fixes, each with its size

*What to fix first*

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

#### [day1#allocate-first] Give spend an owner first, then lower it

*One invoice, five teams*

- **At the operator.** The finance business partner gets one invoice a month and one question: whose is it?

- Until spend has an owner, nobody has a reason to lower it.
- Attribution gives each request's cost a **team**, an **application** and an **environment**.
- The gateway records it, because every request passes through it.

#### [day1#keys-and-tags] A key says who is calling; a tag says what for

*Two mechanisms*

- **A gateway key.** Issued to one team, application and environment. Attribution is a join with the key register.
- **A tag on the request.** Sent by the application: `app=call-summary;caller=billing-agent`. Finer than a key.

> **Prefer keys.** A request without a key is refused. A tag is only as reliable as the code that sets it: on one shared key, 8% of requests had none.

#### [day1#shared-key] The register says one team spent SAR 1,157. Three things are inside

*What the register hides*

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
- Together, the unallocated spend is **1.6%** of the invoice: small, visible, and somebody's job to shrink.

- **Do not spread it.** Spreading it makes the table add up and removes the reason to fix the tags.

#### [day1#showback-table] A showback table shows each team its spend, and adds up to the invoice

*Who spent what*

| Item | Value |
| --- | --- |
| Contact-centre analytics | SAR 4,318 · 52.4% |
| Billing operations | SAR 2,581 · 31.3% |
| Customer care | SAR 971 · 11.8% |
| Network analytics | SAR 240 · 2.9% |
| Unallocated | SAR 133 · 1.6% |

Contact-centre analytics leads because of the node lease, SAR 3,472, not because of the call-summary job's tokens.

#### [day1#showback-before-chargeback] Finance wants to bill the teams from this table. When?

*From table to budget*

1. **1 · Showback** each team sees its spend; no money moves
2. **2 · Corrections** "that is not ours": tags and keys get fixed
3. **3 · Chargeback** each team's budget is charged, from a table people trust

> **Why the order.** The first tables are wrong in ways only the teams can see.

#### [day1#caller-or-owner] The dispute agent asks the call-summary job for a summary. Who pays?

*Shared work*

- **Owner pays.** The call-summary job's team pays for every summary. Simple; it carries other teams' demand.
- **Caller pays.** The requesting team pays. Fairer on demand; the owner loses a reason to cut cost.

There is no settled answer. At the operator the rule moves **SAR 46.05** between two teams: state the rule on the table.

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
- **Hard level.** Every later request it covers is refused until the window ends.
- **Window and scope.** How long it counts, a day or a month; and what it covers: a key, an application, an environment, a team.

> **Use both.** Soft alone is ignored; hard alone is an outage without warning.

#### [day1#scope-decides] One budget for the whole gateway. Who lost the most requests?

*17 October, replayed*

- A tool outage made the agent loop; the single daily budget, SAR 260, ran out before evening.
- Refused for the rest of the day: **474 requests of the care assistant**, 261 of the agent, 216 of the call-summary job.
- 229 customers of the care assistant got no answer in its busiest hours.

- **The budget worked.** It stopped the spend. Its scope refused everyone: give each application its own budget.

#### [day1#levels-from-data] Levels come from the month's data, not from a round number

*Choosing the levels*

| Application | Median day | Highest normal day | Hard | Soft |
| --- | --- | --- | --- | --- |
| Care assistant | 32.9 | 36.0 | 60 | 48 |
| Call-summary job | 28.3 | 32.1 | 70 | 56 |
| Dispute agent | 79.9 | 106.6 | 165 | 132 |

SAR per day, October without the incident day.

**A starting rule.** Hard: about one and a half times the highest normal day. Soft: 80% of hard.

#### [day1#policy-as-data] The policy is a file you can review, replay and version

*The policy*

```json
// file: budgets in the lab's gateway model
{"window": "day",
 "budgets": [
   {"scope": "app", "match": "assistant",     "soft_sar": 48,  "hard_sar": 60},
   {"scope": "app", "match": "call-summary",  "soft_sar": 56,  "hard_sar": 70},
   {"scope": "app", "match": "billing-agent", "soft_sar": 132, "hard_sar": 165}]}
```

#### [day1#hard-limit-trips] The same day with a budget for each application

*17 October, replayed again*

- **39 min** from the agent's soft alert to its hard limit
- **961** agent requests refused, in 28 sessions
- **0** requests of the care assistant refused
- **SAR 80** not spent that day

> **A refusal is not free.** 28 customers with a dispute: hand each to a person, and say so.

#### [day1#rate-limit-or-budget] The agent starts to loop. Which control notices first?

*Two controls*

- **Budget.** SAR per day or month, for the total. It does not notice a burst until the money is gone.
- **Rate limit.** Requests or tokens per minute, for bursts and loops. At 12 a minute the loop was slowed **3 hours 23 minutes** before the budget ran out.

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

- **Know what is billed.** Four kinds of token, billed failures, sessions that grow, and hours that are paid idle.
- **Size before you fix.** Reconcile with the invoice, split the bill into parts, size each fix.
- **Owners, then limits.** Keys per application, an unallocated row, showback first, budgets whose scope matches what they protect.

#### [day1#next] Route and cache

*Tomorrow*

First the lowest quality the owners accept, in Arabic and in English; then the cheapest way to keep it, measured before it is trusted.

- Optional: a free key for a hosted model, for one step of Lab 2.1. Without it the step uses supplied outputs.
- Read the 100 tasks of one application in `labs/data/eval/`.
