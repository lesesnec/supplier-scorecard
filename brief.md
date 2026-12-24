# A supplier scorecard buyers can trust

*Product brief · Christiane Lesesne · December 2026 · Concept work for manufacturing and supply chain software. Hypotheses are marked.*

**One line:** manufacturing systems commonly score suppliers on on-time delivery and NCR (nonconformance) rate. A raw NCR rate can blame the wrong supplier: it treats 2 bad receipts out of 3 like 20 out of 30, and it counts problems caused by our own design or handling. Score suppliers on **supplier-caused defects, with an interval that shows how much data is behind the number**, and flag defects that slipped past incoming inspection.

[Working scorecard](scorecard.html) on synthetic data · [SQL](scorecard.sql) · [code](build_scorecard.py)

## 1. Starting point

- Purchasing and supply chain users manage suppliers, purchase orders, receiving and incoming inspection. Quality issues on supplier parts are logged as NCRs and roll up into a supplier score, typically on-time delivery and NCR rate.
- Incoming inspection results are usually stored on the inventory record, but are often not compared with problems found later in production or test (hypothesis to test).

## 2. Problem (hypotheses to test)

1. **Small samples.** A new supplier with 3 receipts and 2 problems looks far worse than an established supplier with 30 receipts and 5 problems. Startups switch suppliers often, so most suppliers have little history.
2. **Wrong cause.** An NCR on a supplier's part is not always the supplier's fault. Our design, handling or workmanship may be the cause. If the score counts every NCR, buyers drop good suppliers.
3. **Inspection escapes are hidden.** A defect found in production or test that passed incoming inspection says the inspection plan is weak, not only the supplier. A rate alone doesn't show it.

## 3. Users

| User | Decision |
|---|---|
| **Buyer / supply chain lead (primary)** | Keep, warn or replace a supplier; where to place the next PO |
| Supplier quality engineer | When to open a supplier corrective action; which parts need tighter incoming inspection |
| Ops lead | Is supply a risk to the schedule? |

## 4. Proposal

1. **Cause on every NCR.** One required field when an NCR is dispositioned: supplier, design, handling, workmanship or unknown. The score uses supplier-caused only. The others still show, so nothing is hidden.
2. **Rate per receipt, with an interval.** Show the share of receipts with a supplier-caused defect, plus a 90% interval (Wilson score) so a small sample looks uncertain instead of bad.
3. **A clear call per supplier.**
   - *Watch: too little data*: under 10 receipts.
   - *Act: supplier corrective action*: the low end of the interval is above the all-supplier rate.
   - *Act: tighten incoming inspection*: at least half of supplier-caused defects were found after incoming inspection passed them.
4. **Escape rate** next to each supplier and part, linked to that part's inspection procedure.

What the [working scorecard](scorecard.html) shows on synthetic data: the supplier with the worst raw rate has 3 receipts (watch, don't act); the supplier ranked 2nd worst on raw NCRs has 17 NCRs but only 1 is theirs (OK); the real problem is a supplier whose defects mostly slip past incoming inspection (act on both supplier and inspection plan).

**Not in v1:** automatic supplier emails, cost of poor quality in dollars, sharing scores across customers.

## 5. Metrics

| Type | Metric |
|---|---|
| North star | Share of supplier decisions (switch, corrective action, inspection change) made with the scorecard open in the prior 7 days |
| Outcome | Supplier-caused escapes per 100 receipts, 6 months after launch |
| Outcome | Repeat corrective actions on the same supplier and part |
| Adoption | Share of closed NCRs with a cause set (other than "unknown") |
| Guardrail | Time to close an NCR does not grow because of the new required field |
| Guardrail | Unknown cause stays under [ ]%; if it grows, the field is being skipped |

## 6. Risks

- **Cause is a judgment call.** Make "unknown" allowed and visible, and let supplier quality change it later.
- **Statistics can confuse.** Show the interval as a line and the call in words; put the math in a tooltip.
- **Suppliers may see their scores.** Wording and fairness matter more if scores are shared.

## 7. Discovery plan

Talk to 4 or 5 people who buy parts or manage suppliers for hardware: supply chain leads at startups, and the people who order parts for Stanford build teams.

1. Tell me about the last time you replaced a supplier. What made you decide?
2. What numbers did you look at, and where did they come from?
3. Has a supplier ever been blamed for a problem that turned out to be yours?
4. How do you decide how much to inspect incoming parts from a supplier?
5. What would make you trust a supplier score, or ignore it?

**Where my background fits:** [TODO, Chris: if true, one or two sentences on the FedEx cold chain project or Sourmilk's supplier and grocer network, and the supplier or partner decisions you saw made with data. Only what you actually did.]

| # | Role | Last supplier decision | Quote | Notes |
|---|---|---|---|---|
| 1 | [TODO] | | | |

Only record what people actually said.
