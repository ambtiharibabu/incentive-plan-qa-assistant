import os
import random
from faker import Faker

fake = Faker()
random.seed(42)  # reproducible output every run

OUTPUT_DIR = "data/raw_docs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Shared vocabulary for sales comp domain ---
LOBS = ["Northeast", "Southeast", "Midwest", "West Coast", "Federal"]
PLANS = ["Plan A", "Plan B", "Plan C"]
ROLES = ["Account Executive", "Territory Manager", "Senior Rep", "Inside Sales Rep"]
CYCLES = ["Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024"]
TIERS = [
    ("0–79%", "0%"),
    ("80–99%", "50%"),
    ("100–119%", "100%"),
    ("120%+", "150%"),
]

def rep_id():
    return f"REP-{random.randint(1000, 9999)}"

# ── DOC TYPE 1: Plan Design (15 docs) ────────────────────────────────────────
def make_plan_design(i):
    plan = random.choice(PLANS)
    lob = random.choice(LOBS)
    role = random.choice(ROLES)
    threshold = random.randint(75, 85)
    cap = random.randint(150, 200)
    text = f"""INCENTIVE PLAN DESIGN DOCUMENT
Plan Name: {plan} — {lob} LOB
Effective Date: January 1, 2024
Prepared By: Sales Compensation Team

1. ELIGIBILITY
   Applicable Role: {role}
   Line of Business: {lob}
   Minimum Tenure Required: 90 days from hire date
   Employment Status: Full-time only

2. ATTAINMENT THRESHOLDS
   Minimum threshold to qualify for payout: {threshold}% of quota
   Payout cap: {cap}% of target incentive

3. PAYOUT TIERS
   Attainment Range    |  Payout %
   --------------------|----------
   0 – {threshold-1}%  |  0% (below threshold — no payout)
   {threshold}–99%     |  50% of target incentive
   100–119%            |  100% of target incentive
   120%+               |  150% of target incentive (capped at {cap}%)

4. MEASUREMENT PERIOD
   Payout Cycle: {random.choice(CYCLES)}
   Measurement Basis: Net new revenue, excluding renewals and returns

5. APPROVAL
   This plan requires sign-off from the Regional VP and HR Compensation team
   before participant enrollment. Changes mid-cycle require written amendment.
"""
    return text

# ── DOC TYPE 2: Participant Eligibility Memos (10 docs) ──────────────────────
def make_eligibility_memo(i):
    rid = rep_id()
    plan = random.choice(PLANS)
    lob = random.choice(LOBS)
    role = random.choice(ROLES)
    hire = fake.date_between(start_date="-3y", end_date="-91d")  # always 90+ days ago
    text = f"""PARTICIPANT ELIGIBILITY MEMO
To: Payroll & Compensation Operations
From: HR — Sales Compensation
Date: {fake.date_this_year()}
Re: Incentive Plan Enrollment — {rid}

PARTICIPANT DETAILS
   Rep ID: {rid}
   Role Title: {role}
   Line of Business: {lob}
   Hire Date: {hire}
   Manager: {fake.name()}

PLAN ASSIGNMENT
   Assigned Plan: {plan}
   Enrollment Effective: First day of current quarter
   Eligibility Status: ELIGIBLE

NOTES
   Participant meets minimum 90-day tenure requirement as of enrollment date.
   No performance improvement plans (PIPs) on record.
   Approved by: {fake.name()}, Compensation Director
   This memo serves as the official eligibility confirmation for {rid} under {plan}.
"""
    return text

# ── DOC TYPE 3: Quarterly Payout Cycle Summaries (10 docs) ───────────────────
def make_payout_summary(i):
    cycle = random.choice(CYCLES)
    lob = random.choice(LOBS)
    plan = random.choice(PLANS)
    total_reps = random.randint(18, 45)
    paid_reps = random.randint(int(total_reps * 0.6), total_reps)
    total_payout = round(random.uniform(80000, 400000), 2)
    text = f"""QUARTERLY PAYOUT CYCLE SUMMARY
Cycle: {cycle}
Line of Business: {lob}
Plan: {plan}
Prepared By: Sales Compensation Operations

SUMMARY STATISTICS
   Total Enrolled Participants: {total_reps}
   Participants Who Earned Payout: {paid_reps}
   Participants Below Threshold: {total_reps - paid_reps}
   Total Incentive Payout: ${total_payout:,.2f}

ATTAINMENT DISTRIBUTION
   Below threshold (< 80%):  {total_reps - paid_reps} reps
   Tier 1 (80–99%):          {random.randint(1, max(1, paid_reps//3))} reps
   Tier 2 (100–119%):        {random.randint(1, max(1, paid_reps//3))} reps
   Tier 3 (120%+):           {random.randint(1, max(1, paid_reps//4))} reps

PROCESSING NOTES
   Payout file submitted to Payroll on the 5th business day after cycle close.
   Disputes must be submitted within 15 calendar days of payout notification.
   Adjustments required: {random.choice(['None', '2 corrections for late deal credits', '1 rep tenure recalculation'])}

APPROVAL
   Reviewed and approved by Compensation Director and VP of Sales Operations.
"""
    return text

# ── DOC TYPE 4: SPM System Configuration Guides (10 docs) ────────────────────
def make_spm_config(i):
    lob = random.choice(LOBS)
    plan = random.choice(PLANS)
    text = f"""SPM SYSTEM CONFIGURATION GUIDE
Module: Incentive Plan Administration
LOB: {lob} | Plan: {plan}
Version: 2024.Q1

FIELD DEFINITIONS
   rep_id           : Unique participant identifier (format: REP-XXXX)
   quota_amount     : Assigned quota in USD for the measurement period
   actual_revenue   : Net new revenue closed, post-returns, pre-split
   attainment_pct   : actual_revenue / quota_amount × 100
   payout_amount    : Calculated incentive based on attainment tier
   eligibility_flag : Boolean — 1 = eligible, 0 = ineligible (PIP, leave, etc.)

WORKFLOW RULES
   1. Quota upload must be completed by Day 5 of the new quarter.
   2. Revenue feed from CRM (Salesforce) runs nightly at 11 PM EST.
   3. Attainment auto-calculates on revenue feed completion.
   4. Payout file generated on Day 3 after cycle close; routed to Payroll.
   5. Manual override requires dual approval: Comp Manager + HR Director.

AUDIT TRAIL
   All changes to plan parameters are logged with timestamp and user ID.
   Deletions are soft-deleted (flagged, not removed) for compliance retention.
   Retention policy: 7 years per CVS audit standards.

INTEGRATION NOTES
   CRM Source: Salesforce (nightly delta sync)
   HRIS Source: Workday (used for eligibility_flag and hire date)
   Output: Payroll flat file (CSV, UTF-8, pipe-delimited)
"""
    return text

# ── DOC TYPE 5: Compliance and Audit Policy Docs (5 docs) ────────────────────
def make_compliance_doc(i):
    text = f"""INCENTIVE COMPENSATION COMPLIANCE POLICY
Document ID: COMP-AUDIT-{random.randint(100,999)}
Effective Date: {fake.date_this_year()}
Owner: Sales Compensation Governance Team

PURPOSE
   This document establishes the controls and audit requirements for all
   incentive compensation plans administered under the Sales Compensation
   Operations function.

KEY CONTROLS
   1. Plan Design Approval: All plans require VP-level sign-off before enrollment.
   2. Eligibility Verification: HR must confirm tenure and PIP status before payout.
   3. Dispute Resolution: 15-day window post-notification; escalation to Comp Director.
   4. Data Retention: All plan docs, eligibility memos, and payout records retained 7 years.
   5. Separation of Duties: Plan design and payout calculation must be performed by
      separate team members to prevent conflicts of interest.

PROHIBITED ACTIONS
   - Retroactive quota changes after cycle close without written amendment
   - Manual payout edits without dual approval and audit log entry
   - Sharing participant payout data outside of authorized HR/Finance channels

ANNUAL REVIEW
   This policy is reviewed annually by the Compensation Governance Committee
   and updated to reflect changes in regulatory guidance or internal audit findings.
   Last reviewed: {fake.date_this_year()}
"""
    return text

# ── GENERATE ALL 50 DOCS ──────────────────────────────────────────────────────
generators = [
    ("plan_design",    make_plan_design,    15),
    ("eligibility",    make_eligibility_memo, 10),
    ("payout_summary", make_payout_summary,  10),
    ("spm_config",     make_spm_config,      10),
    ("compliance",     make_compliance_doc,   5),
]

count = 0
for doc_type, fn, n in generators:
    for i in range(n):
        content = fn(i)
        filename = f"{doc_type}_{i+1:02d}.txt"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "w") as f:
            f.write(content)
        count += 1

print(f"✅ Generated {count} documents in {OUTPUT_DIR}/")