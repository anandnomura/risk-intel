# Executive Demo Guide — Release Risk Intelligence Platform

## Overview

This guide walks a presenter through a compelling 15-minute executive demonstration of the Release Risk Intelligence Platform MVP.

**Core narrative:**
> "We now predict which releases will cause production incidents before they are deployed, explain exactly why in human language, correlate our predictions against actual outcomes, and continuously improve — reducing operational instability and protecting developer focus."

---

## Pre-Demo Setup (5 minutes before)

1. Start the platform:
   ```bash
   docker-compose up
   ```
2. Wait for backend startup log: `Initial model training complete`
3. Open http://localhost:3000 — the **Executive Overview** should show live KPI data
4. Open the **CAB Intelligence Console** — confirm change tickets are loaded
5. Verify "LIVE" indicator is green in the top AppBar

---

## Demo Sequence

### Scene 1 — Executive Overview (3 min)

**Open**: `Executive Overview` page

**Say**:
> "This is our operational command centre. At a glance we can see total releases, change success rate, how many have been predicted as high risk, and what our 30-day incident trend looks like. The model accuracy metric tells us how reliably our AI is predicting the right RCA outcome."

**Point to**:
- KPI cards in the top row
- The 12-week risk trend chart (observe high/medium/low segmentation)
- The incident trend bar chart
- "Top 5 Apps by Incident Volume" horizontal bar chart

**Pause on**: The risk trend. Ask the room:
> "Notice that Tier 1 apps are consistently in the high risk band — that's not random. The model is learning that ERP Core and Payment Processing share patterns of low maturity and emergency-heavy deployments."

---

### Scene 2 — CAB Intelligence (4 min)

**Open**: `CAB Intelligence Console`

**Say**:
> "When a change ticket arrives — think of this as your ServiceNow intake — our AI immediately scores it. Let me show you what happens."

**Click** on a HIGH RISK change ticket in the queue.

**Point to**:
- The large risk score (e.g. 78/100)
- The incident probability percentage
- The predicted RCA category

> "The model doesn't just say HIGH RISK. It tells us *why*. Watch the SHAP panel."

**Point to** the SHAP bar chart:
> "These bars represent the contribution of each feature to this prediction. The longer the red bar, the more that factor is pushing the risk up. Here we can see that a Friday evening deployment window, a missing rollback plan, and a schema change are the dominant risk drivers."

**Scroll to CAB Questions**:
> "And immediately the platform generates these CAB governance questions — automatically, without human analysis. Your CAB chair walks into the meeting knowing exactly what to ask before anyone opens a laptop."

---

### Scene 3 — Incident Correlation (3 min)

**Open**: `Incident Correlation Dashboard`

**Say**:
> "Every prediction we make gets compared against what actually happens in production. This is the learning loop."

**Point to**:
- The accuracy metric
- The RCA distribution pie chart

> "When a release causes an incident, the actual RCA is captured and matched against what we predicted. Over time, the model accuracy line in this chart should trend upward — that's the platform learning from every production event."

**Point to** the accuracy trend line:
> "This is the core business value. Each retraining cycle, the model gets sharper. We went from 62% accuracy at initial training to over 75% after three months of feedback."

---

### Scene 4 — Risk Heatmap (3 min)

**Open**: `Enterprise Risk Heatmap`

**Say**:
> "This is the portfolio view. We have 25 applications modelled here, spanning Tier 1 through Tier 3. The colour intensity tells you the risk posture. Red cards with large risk scores are where operational instability lives."

**Filter to Tier 1**:
> "Tier 1 applications — Payment Processing, ERP Core, Customer Portal — have the highest criticality. Notice that Operational Maturity bars for ERP Core are critically low. That's a structural risk that no amount of testing can fully compensate for."

**Point to maturity bars**:
> "A future roadmap item is connecting this directly to investment planning. When the maturity score drops below 2, the platform could automatically flag a technical debt remediation recommendation."

---

### Scene 5 — ML Explainability (2 min)

**Open**: `ML Explainability Dashboard`

**Say**:
> "For the technically curious — here is the full model transparency view. Current accuracy, F1 score, precision, and recall across all retraining runs. The radar chart shows our most predictive features."

**Point to radar**:
> "Prior incident count, test coverage score, and deployment window risk are consistently our most predictive features. This tells the engineering leadership team exactly where to invest to reduce risk at the source."

---

## Closing Statement

> "What you've seen today is a platform that takes your existing change management data — the same data that flows through ServiceNow today — and turns it into a continuous intelligence feed. Every release is scored. Every prediction is explained. Every outcome feeds back into the model. No more guessing which releases will cause incidents. The AI tells you — before you deploy."

---

## Q&A Prompts

**Q: How does this compare to static risk scoring in ServiceNow?**
A: Static scoring is rule-based and doesn't learn. This model improves with every incident feedback loop and weights feature interactions that no static rule can capture.

**Q: What's the integration story?**
A: The simulation runs on synthetic data today. Integration with live ServiceNow takes a REST connector to replace the synthetic generator. The ML layer and dashboards work identically.

**Q: How often does the model retrain?**
A: Every 60 minutes by default. In production, retraining can be triggered on-demand after significant incident data arrives.

**Q: What if the model makes a wrong prediction?**
A: Every false negative and false positive is tracked in the Incident Correlation dashboard. The model version history lets you see if accuracy degrades and trigger investigation.
