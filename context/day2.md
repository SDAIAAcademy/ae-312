---
course: "AI Cost Engineering and Model Routing"
code: "AE-312"
version: "2027.3.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-312/slides/day2.html"
---

# AI Cost Engineering and Model Routing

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
