# BASEL III Endgame — Home Lending Basel III Data Requirements

> Research notes from the **Home Lending Basel III Data** chat only.  
> Scope: U.S. **Category I** banking organization, Home Lending data curation, Basel III Endgame / expanded risk-based approach, residential mortgage exposures, HELOCs, MSAs, servicing, mortgage capital markets, securitization, and operational-risk attribution.  
> Exclusions: no project-specific HLDI/GCP/ADS architecture notes, no unrelated WF project document context.

---

## 1. Regulatory baseline

As of **May 20, 2026**, the U.S. Basel III Endgame framework should be treated as a **current proposed-rule target state**, not as a finalized production rule.

Official source anchors used for these notes:

- Federal Reserve press release, March 19, 2026: agencies requested comment on proposals to modernize the regulatory capital framework; comments are due **June 18, 2026**.  
  <https://www.federalreserve.gov/newsevents/pressreleases/bcreg20260319a.htm>
- Federal Reserve proposal detail page: the proposal would require Category I and II banking organizations to use a new **expanded risk-based approach**; it also proposes removing the threshold-based deduction for mortgage servicing assets.  
  <https://www.federalreserve.gov/apps/proposals/FR-2026-0008-01/details>
- Federal Register proposal: **Regulatory Capital Rule: Category I and II Banking Organizations, Banking Organizations with Significant Trading Activity, and Optional Adoption for Other Banking Organizations**, 91 FR 14952, March 27, 2026.  
  <https://www.federalregister.gov/documents/2026/03/27/2026-05959/regulatory-capital-rule-category-i-and-ii-banking-organizations-banking-organizations-with>
- FDIC financial institution letter summary: proposal significantly revises RWA measurement for Category I and II banking organizations, including credit risk, operational risk, market risk, and CVA.  
  <https://www.fdic.gov/news/financial-institution-letters/2026/regulatory-capital-rule-category-i-and-ii-banking>
- Federal Register companion proposal: **Regulatory Capital Rules: Regulatory Capital and Standardized Approach for Risk-weighted Assets**, 91 FR 15162, March 27, 2026.  
  <https://www.federalregister.gov/documents/2026/03/27/2026-05960/regulatory-capital-rules-regulatory-capital-and-standardized-approach-for-risk-weighted-assets>
- FFIEC / FDIC Call Report instruction references for mortgage product classifications, including closed-end first-lien, closed-end junior-lien, open-end HELOC, reverse mortgages, 1-4 family residential construction, and mortgage banking activity.  
  <https://www.fdic.gov/resources/bankers/call-reports/crinst-031-041/2023/2023-09-rc-c1.pdf>  
  <https://www.fdic.gov/resources/bankers/call-reports/crinst-031-041/2018/2018-06-rc-p.pdf>

### Important design assumption

Because the current U.S. Basel III Endgame framework is still in proposed-rule form, the Home Lending curated view should not hardcode final capital treatment as if the proposal is final.

Required versioning fields:

```text
basel_rule_version
capital_approach
calculation_parameter_set_id
risk_weight_table_id
derivation_version
derivation_run_ts
```

Example values:

```text
basel_rule_version = US_B3E_2026_NPR
capital_approach = expanded_risk_based_approach
```

---

## 2. Category I bank context

For this research, assume **Category I bank** means a U.S.-domiciled global systemically important banking organization and its depository institution subsidiaries.

From the Federal Register proposal, Category I standards apply to:

```text
U.S.-domiciled bank holding companies identified as global systemically important BHCs,
and their depository institution subsidiaries.
```

Category I banks are the largest, most complex banking organizations and are subject to the highest level of regulatory capital, liquidity, market risk, operational risk, and reporting expectations.

### Category I Basel calculation is enterprise-wide

Home Lending is only one contributor to the denominator and related capital inputs. The full calculation is bank-wide.

```text
CET1 Ratio      = CET1 Capital / Expanded Total RWA
Tier 1 Ratio    = Tier 1 Capital / Expanded Total RWA
Total Capital   = Total Capital / Expanded Total RWA

Expanded Total RWA =
    Credit RWA
  + Equity RWA
  + Securitization RWA
  + Market Risk RWA
  + CVA RWA
  + Operational Risk RWA
  + other rule-specific RWA adjustments
```

Home Lending does **not** own the enterprise capital numerator or all enterprise denominator components. Home Lending owns or materially contributes the Home Lending inputs required by the enterprise capital engine.

---

## 3. Full Category I Basel III Endgame data domains

| Enterprise domain | Data required | Home Lending relevance |
|---|---|---|
| Regulatory scope / consolidation | Legal entity, booking entity, consolidation status, accounting portfolio, currency, report date, regulatory approach | Required for every Home Lending exposure row |
| Capital numerator | CET1, AT1, Tier 2, deductions, AOCI treatment, eligible reserves, DTAs, MSAs, securitization gain-on-sale deductions/adjustments | Home Lending directly contributes MSAs, RMBS/securitization interests, gain-on-sale, and AOCI-sensitive securities |
| Credit RWA | Exposure class, exposure amount, obligor, collateral, guarantee, lien, maturity, default/past-due, CCF for off-balance exposures, risk-weight rule | Core Home Lending requirement |
| Real estate RWA | Residential/commercial/statutory/ADC/other real estate classification, LTV, cash-flow dependency, prudent underwriting, valuation, lien priority | Core Home Lending requirement |
| Off-balance-sheet RWA | Commitments, unused HELOC lines, cancellability, committed amount, CCF, contractual maximum, maturity | Core for HELOCs, construction commitments, and some pipeline/funding commitments |
| Securitization RWA | Pool, tranche, attachment/detachment, seniority, retained interest, recourse, underlying asset type, RMBS class | Home Lending Capital Markets requirement |
| GSE / government exposures | FHA, VA, USDA guarantee, Ginnie Mae, Fannie Mae, Freddie Mac, GSE exposure type, subordinated flag | Home Lending + Capital Markets requirement |
| Market risk RWA | Trading book flag, covered position, desk, CUSIP, notional, fair value, sensitivities, default risk, securitization position, hedges | Home Lending Capital Markets requirement for HFS, RMBS, TBA, MSR hedges |
| CVA / counterparty credit risk | OTC derivative counterparty, notional, netting set, CSA, collateral, maturity, exposure measure, CVA hedge | Applies to Capital Markets hedging and derivative activity |
| Operational risk RWA | Business indicator components: interest income/expense, interest-earning assets, dividend income, noninterest income/expense, realized securities gains/losses, operational losses | Home Lending must provide LOB/product attribution; final op-risk calculation is enterprise financial-statement driven |
| Reporting / controls | Data lineage, overrides, rule version, DQ flags, explainability, reconciliation to GL/regulatory reports | Required for auditability |

### Basel components and Home Lending responsibility

| Basel III Endgame component | Bank-wide data required | Home Lending-specific contribution |
|---|---|---|
| Capital numerator | CET1, AT1, Tier 2, deductions, AOCI, DTAs, minority interest, MSAs | MSA balances and valuation lineage; final numerator is Finance-owned |
| Credit risk RWA | Exposure class, exposure amount, collateral, guarantees, obligor/counterparty, LTV, delinquency, off-balance commitments | Mortgages, HELOCs, junior liens, construction/permanent loans, HFS loans, portfolio loans |
| Real estate exposure classification | Regulatory residential real estate, other real estate, ADC, HVCRE, pre-sold construction, statutory multifamily | Residential mortgage classification, first-lien eligibility, LTV, cash-flow dependency, modification status, delinquency |
| Securitization RWA | Securitization position, tranche, attachment/detachment, pool, maturity, rating/SSFA inputs, recourse | Retained MBS/RMBS tranches, retained interests, repurchase/recourse, agency/private-label securitization positions |
| Market risk RWA | Trading positions, covered positions, sensitivities, VaR/ES model inputs if applicable, standardized market-risk inputs | Pipeline, IRLCs, forward-sale commitments, MSR hedges, TBA/MBS positions, trading-book mortgage assets |
| CVA RWA | Derivative exposures, counterparties, hedges, collateral, SA-CCR/CVA inputs | Derivatives used to hedge pipeline, MSR, MBS, interest-rate risk |
| Operational risk RWA | Business indicator inputs, income, expense, interest-earning assets, operational losses | Product/cost-center attribution for interest income, fee income, gain-on-sale, servicing income, mortgage banking revenue, expense, op-loss events |
| Disclosure/reporting | Capital lineage, exposure classes, RWA, reconciliations, audit trails | Explainable lineage, controls, data-quality evidence |

### Operational risk note

Under the proposal, operational-risk RWA is based on a standardized approach:

```text
Operational Risk RWA = 12.5 × Business Indicator Component
```

The business indicator is built from financial-statement inputs such as interest income, interest expense, interest-earning assets, dividend income, noninterest income, realized gains/losses, certain noninterest expenses, and operational losses. Inputs generally use three-year rolling averages, while interest-earning assets use a prior 12-quarter-end average.

For Home Lending, this means the curated view must support attribution to the enterprise op-risk calculation, even if the final calculation is not owned by Home Lending.

---

## 4. What specifically belongs in the Home Lending Basel curated view

Home Lending should produce a **Basel Home Lending Exposure View**, not just a loan table.

### In scope

| Home Lending exposure area | Include? | Rationale |
|---|---:|---|
| Closed-end first-lien residential mortgages | Yes | Primary residential real estate credit RWA |
| Closed-end junior-lien mortgages / second mortgages | Yes | May be other real estate or combined exposure depending on lien ownership |
| HELOCs and other open-end home equity lines | Yes | Drawn balance + unused commitment / CCF |
| HELOCs converted to non-revolving repayment status | Yes | Still need HELOC lineage and exposure treatment |
| Reverse mortgages | Yes | Open-end or closed-end depending structure; may have government insurance / HECM attributes |
| Construction-to-permanent residential loans | Yes | May be ADC/pre-sold/statutory classification before permanent phase |
| Residential construction-only loans | Yes | May be ADC/pre-sold construction rather than standard residential mortgage |
| Bridge loans secured by 1-4 family residential property | Yes | May be ADC/other real estate depending purpose and structure |
| Renovation / home improvement loans | Yes | Need collateral, purpose, valuation, and lien data |
| Lot / land loans | Yes if Home Lending owns them | Usually not standard residential mortgage; may fall under land/ADC/other real estate |
| Government-guaranteed mortgages: FHA, VA, USDA | Yes | Guaranteed and unguaranteed portions require different treatment |
| GSE / agency exposures: Fannie, Freddie, Ginnie | Yes | Investor, securitization, guarantee, and MBS treatment |
| Loans held for investment | Yes | Banking-book credit RWA |
| Loans held for sale | Yes | Credit or market risk depending book/designation |
| Trading-book mortgage assets | Yes | Market-risk treatment, not simple banking-book credit RWA |
| Loans sold with servicing retained | Yes | MSA / servicing fee / recourse / repurchase exposure |
| Loans sold with servicing released | Yes historically / for sale lineage | No ongoing servicing exposure, but sale and rep/warranty exposure may remain |
| Loans serviced for others | Yes | MSA, servicing revenue, advances, operational risk attribution |
| Bank-owned loans serviced by others | Yes | Loan credit RWA remains with bank; current status must come from servicer feed |
| Mortgage servicing assets | Yes | Proposal risk-weights MSAs at 250% instead of threshold deduction |
| Servicing advances / claims receivable | Yes | Balance-sheet exposure and operational risk relevance |
| Mortgage pipeline commitments | Yes | Off-balance commitments where terms are agreed |
| Interest rate lock commitments | Yes | Pipeline/market-risk/valuation relevance |
| Forward sale commitments | Yes | Mortgage Capital Markets market-risk relevance |
| Capital Markets RMBS / MBS / retained tranches | Yes | Securitization, market risk, credit spread risk |
| TBA forwards, swaps, options, MSR hedges | Yes | Market/CVA/counterparty exposure |
| Repurchase / indemnification / recourse obligations | Yes | Contingent credit exposure |
| Operational loss and business-indicator attribution | Yes | Required for Home Lending contribution to operational RWA |

### Out of scope for the Home Lending-owned view, but required elsewhere

| Excluded from Home Lending view | Owner |
|---|---|
| Enterprise CET1 / Tier 1 / Total capital stack | Treasury / Regulatory Capital |
| GSIB surcharge inputs | Enterprise Regulatory Reporting |
| Non-home-lending corporate, sovereign, bank, retail card, auto, commercial real estate portfolios | Respective LOBs |
| Enterprise operational risk final aggregation | Finance / Operational Risk / Regulatory Capital |
| Enterprise market risk desk eligibility and aggregation | Market Risk / Capital Markets |
| Final enterprise regulatory reporting submission | Regulatory Reporting / Finance |

---

## 5. Home loan / Home Lending exposure taxonomy

This should be modeled as multiple dimensions, not one flat `loan_type`. Basel treatment depends on lien, property, ownership, purpose, repayment source, accounting classification, and servicing relationship.

### 5.1 Core credit structure

| Product / exposure type | Basel relevance | Typical source product |
|---|---|---|
| Closed-end first-lien mortgage | Core regulatory residential real estate candidate | Originations + Servicing |
| Closed-end junior-lien mortgage / second mortgage / home equity loan | Usually other real estate unless combined with bank-held first lien under applicable treatment | Originations + Servicing |
| HELOC — first lien | Needs drawn balance plus undrawn commitment for LTV/exposure | Originations + Servicing |
| HELOC — junior lien | Often other real estate; requires first-lien ownership and senior-lien data | Originations + Servicing |
| HELOC in draw period | Revolving open-end line; undrawn commitment is critical | Servicing |
| HELOC in repayment period | No longer revolving but still retains HELOC lineage | Servicing |
| HELOC converted closed-end | Converted non-revolving status; still tied to original HELOC terms | Servicing |
| Reverse mortgage | Closed-end or open-end; must identify HECM/government insurance, principal limit, balance behavior | Originations + Servicing |
| Construction-to-permanent loan | May become residential mortgage after conversion; pre-conversion may be construction/ADC | Originations |
| Residential construction-only loan | May be ADC/pre-sold construction rather than regulatory residential real estate | Originations |
| Renovation / home improvement loan | Can be closed-end or open-end; LTV may use improved property value if valid | Originations |
| Lot / land loan | Usually ADC/land/other real estate treatment, not standard residential mortgage | Originations |
| Bridge loan | Needs purpose, collateral, and source of repayment; often not clean regulatory residential mortgage | Originations |
| Piggyback second lien | Simultaneous junior lien originated with first mortgage | Originations |
| Portfolio mortgage | Owned exposure; credit RWA applies | Servicing |
| Held-for-sale mortgage | Credit/market/accounting treatment depends on HFS/trading classification | Capital Markets |
| Trading-book mortgage asset | Market risk path; not just banking-book credit RWA | Capital Markets |
| Sold loan with servicing retained | No owned loan credit exposure, but servicing/MSA/op-risk inputs remain | Servicing + Capital Markets |
| Sold loan with servicing released | No ongoing servicing exposure, but sale lineage and rep/warranty can remain | Capital Markets |
| Loans serviced for others | No credit RWA unless advances, recourse, rep/warranty, or MSA | Servicing |
| Bank-owned loans serviced by others | Credit RWA still applies; current performance must come from servicer feed | Servicing |
| RMBS / MBS / retained securitization interest | Securitization or market-risk framework, not raw mortgage-loan table treatment | Capital Markets |

### 5.2 Controlled vocabulary: `home_lending_exposure_type`

| Value | Description |
|---|---|
| `closed_end_first_lien_mortgage` | Traditional first-lien mortgage; purchase or refinance |
| `closed_end_junior_lien_mortgage` | Closed-end second mortgage / junior lien |
| `heloc_draw_period` | HELOC in revolving draw period |
| `heloc_repayment_period` | HELOC no longer revolving but still originated as HELOC |
| `heloc_converted_closed_end` | HELOC converted to non-revolving closed-end status |
| `home_equity_installment_loan` | Closed-end home equity loan, typically junior lien |
| `reverse_mortgage_closed_end` | Lump-sum reverse mortgage with no future draws |
| `reverse_mortgage_open_end` | Reverse mortgage with line or periodic future advances |
| `construction_to_permanent_loan` | Single loan converting from construction to permanent mortgage |
| `residential_construction_loan` | Construction secured by 1-4 family property before permanent conversion |
| `bridge_loan` | Short-term loan secured by residential property pending sale/refi |
| `piggyback_second_lien` | Simultaneous junior lien originated with first mortgage |
| `portfolio_mortgage` | Retained on bank balance sheet |
| `correspondent_purchased_mortgage` | Purchased from correspondent channel |
| `wholesale_mortgage` | Broker/wholesale-originated mortgage |
| `retail_originated_mortgage` | Direct-to-consumer / branch / digital-originated mortgage |
| `whole_loan_hfs` | Whole loan held for sale |
| `whole_loan_hfi` | Whole loan held for investment |
| `trading_mortgage_asset` | Mortgage asset in trading book |
| `agency_mbs` | Agency mortgage-backed security |
| `nonagency_rmbs` | Non-agency residential mortgage-backed security |
| `retained_rmbs_tranche` | Retained securitization tranche |
| `msa_asset` | Mortgage servicing asset |
| `servicing_advance` | Recoverable servicing advance |
| `repurchase_or_recourse_obligation` | Repurchase, indemnification, recourse, or rep/warranty exposure |
| `pipeline_irlc` | Interest rate lock commitment |
| `forward_sale_commitment` | Forward sale / TBA / mandatory delivery commitment |
| `derivative_hedge` | Derivative hedge related to mortgage/MSR/MBS/pipeline activity |

### 5.3 Program / investor / guarantee types

| Type | Description |
|---|---|
| `conventional_conforming` | Conforming conventional mortgage |
| `conventional_nonconforming` | Nonconforming conventional mortgage |
| `jumbo` | Above conforming limit / jumbo |
| `fha_guaranteed` | FHA-insured / U.S. government-guaranteed exposure |
| `va_guaranteed` | VA-guaranteed exposure |
| `usda_guaranteed` | USDA/RHS-guaranteed exposure |
| `ginnie_mae_pool` | Government-guaranteed mortgage pool exposure |
| `fannie_mae_sale_or_pool` | Fannie Mae investor / GSE exposure |
| `freddie_mac_sale_or_pool` | Freddie Mac investor / GSE exposure |
| `private_label_securitized` | Private-label RMBS / non-agency securitization |
| `bank_owned_whole_loan` | Whole loan retained by bank |
| `reverse_hecm` | FHA Home Equity Conversion Mortgage / government-insured reverse mortgage |

### 5.4 Purpose / channel

| Dimension | Values to support |
|---|---|
| Loan purpose | Purchase, rate/term refinance, cash-out refinance, home improvement, renovation, construction, construction-to-permanent, bridge, lot/land, other |
| Origination channel | Retail, direct, digital, branch, correspondent, wholesale, broker, bulk purchase, table-funded, acquired portfolio |
| Sale strategy | Portfolio-retain, best-efforts sale, mandatory sale, securitize, GSE delivery, FHA/VA/USDA delivery, private-label securitization |

### 5.5 Occupancy / repayment source

| Dimension | Values |
|---|---|
| Occupancy | Primary residence, second/vacation home, investor/rental, owner-occupied non-principal, mixed-use, vacant, construction |
| Basel cash-flow dependency | Not dependent, dependent, indeterminate |
| Cash-flow basis | Principal residence, borrower personal income only, rental income used, lease income used, sale proceeds used, refinance proceeds used, business income unrelated to property used |

### 5.6 Lien / collateral relationship

| Dimension | Values |
|---|---|
| Lien position | First lien, second lien, third+ lien, unsecured after charge-off, unknown |
| Bank-held stack | Bank holds first only, bank holds junior only, bank holds first + junior, bank holds junior with external first lien, intervening lien exists |
| Collateral group | One loan-one property, multiple loans-one property, one loan-multiple properties, cross-collateralized |

### 5.7 Accounting / capital treatment

| Dimension | Values |
|---|---|
| Balance sheet classification | HFI, HFS, trading, fair-value option, sold, securitized, derecognized, servicing-only, MSA |
| Capital component | Credit RWA, securitization RWA, market risk RWA, CVA RWA, operational risk attribution, MSA RWA |
| Servicing relationship | Owned and serviced, owned serviced by others, serviced for others, subserviced, servicing retained, servicing released |

### 5.8 Collateral / lien / servicing status vocabulary

| Type | Description |
|---|---|
| `first_lien` | First-priority residential mortgage lien |
| `junior_lien_bank_holds_first` | Junior lien where bank also owns first lien |
| `junior_lien_bank_does_not_hold_first` | Junior lien where senior lien is external |
| `intervening_lien_present` | Another party has lien between bank-held liens |
| `owner_occupied_primary_residence` | Borrower principal residence |
| `second_home` | Non-principal residence, non-rental unless otherwise indicated |
| `investment_rental_property` | Rental or investor property |
| `serviced_for_others` | Bank services loan not owned by bank |
| `serviced_by_others` | Bank owns exposure but third party services it |
| `subserviced` | Third-party subservicing arrangement |
| `sold_servicing_retained` | Loan sold, servicing retained |
| `sold_servicing_released` | Loan sold, servicing released |
| `msa_only` | Mortgage servicing asset without loan credit exposure |
| `servicing_advance` | Recoverable P&I, T&I, corporate, foreclosure, or claim advance |

---

## 6. Basel residential real estate mechanics for Home Lending

### 6.1 Core mortgage risk drivers

| Risk driver | Why it matters |
|---|---|
| Exposure ownership | Owned exposure creates credit RWA. Servicing-only does not, except for MSAs, servicing advances, rep/warranty, recourse, or operational-risk attribution. |
| First-lien vs junior-lien | Regulatory residential real estate treatment is generally first-lien focused. Junior-lien HELOCs or second mortgages where the bank does not also hold the first lien may fall into other real estate exposure. |
| Current exposure amount | LTV uses current amortized balance plus any undrawn committed amount. This is critical for HELOCs. |
| Property value at origination | Regulatory LTV generally uses origination value, not refreshed market value, except specified downward revisions, extraordinary permanent reductions, or qualifying value-increasing modifications. |
| Private mortgage insurance | PMI is not used to reduce the Basel LTV for the proposed LTV tables, although it can support prudent underwriting evidence. |
| Cash-flow dependency | Principal residence is excluded from cash-flow dependency. Non-principal residences, second homes, vacation homes, and rental/investor properties are dependent unless underwriting relied solely on borrower personal income/resources rather than rental, resale, or refinance proceeds. |
| Prudent underwriting | Required for regulatory residential real estate classification. Must evidence ATR/repayment capacity, supervisory LTV compliance, valuation standards, and no impermissible modification/restructure. |
| Delinquency / nonaccrual | 90+ DPD or nonaccrual status changes risk-weight treatment / eligibility. |
| Modification / restructure | Modified/restructured loans may fail regulatory residential real estate eligibility, subject to rule-specific exceptions. |
| Government guarantee | FHA/VA/USDA exposures generally require guaranteed and unguaranteed treatment; U.S. government-backed portions typically get preferential treatment. |
| GSE exposure | Fannie/Freddie exposure type, guarantee, subordination, and security treatment matter. |
| MSA balance | MSAs are not loan exposures but are Home Lending capital inputs; proposed treatment risk-weights them at 250%. |

### 6.2 Regulatory residential real estate eligibility

For a Home Lending exposure to qualify as regulatory residential real estate under the proposed approach, it generally must be:

```text
residential mortgage exposure
AND first-lien secured
AND not ADC
AND not pre-sold construction
AND not statutory multifamily
AND not HVCRE
AND secured by owner-occupied or rented residential property
AND made under prudent underwriting standards
AND underwritten based on borrower ability to repay
AND valued under regulatory LTV/property-value rules
AND not modified or restructured except permitted exceptions
```

Combined lien treatment matters:

```text
If the bank holds both the first and junior lien on the same property,
and there is no intervening lien,
then the bank-held liens may need to be treated as one combined exposure.
```

### 6.3 Regulatory LTV

Basel LTV for the proposed treatment uses:

```text
extension_of_credit_amount = current_amortized_balance + undrawn_committed_amount

regulatory_ltv_ratio = extension_of_credit_amount / regulatory_property_value_amount
```

Implementation rules:

| Rule | Data implication |
|---|---|
| Use current amortized balance as the loan pays down | Must snapshot current balance from Servicing |
| Include undrawn committed amount | HELOCs need current line limit, draw status, and available/undrawn commitment |
| Do not reduce LTV for credit-loss provisions | ACL/allowance must be captured for accounting but excluded from LTV numerator reduction |
| Do not reduce LTV for PMI | PMI captured separately; set `pmi_excluded_from_reg_ltv_flag = true` |
| Use origination property value | Need original appraisal, purchase price, acquisition cost, and valuation lineage from Originations |
| Purchase transactions use lower of acquisition cost and market value | Need both purchase price/acquisition cost and appraised/market value |
| Allow supervisor-required downward revision | Need supervisor/risk adjustment lineage |
| Allow extraordinary permanent value reduction | Need disaster/impairment/current valuation signals from Servicing/Risk |
| Allow value-increasing modification only when supported | Need modification, improvement, and valuation evidence |

### 6.4 Cash-flow dependency

Cash-flow dependency should be derived from occupancy and underwriting source-of-repayment data, not just current property status.

```text
cash_flow_dependent_flag = false
  when principal_residence_flag = true

cash_flow_dependent_flag = true
  when non-principal residence
   and rental_income_used_flag = true
    or lease_income_used_flag = true
    or sale_proceeds_used_for_repayment_flag = true
    or refinance_proceeds_used_for_repayment_flag = true

cash_flow_dependent_flag = false
  when non-principal residence
   and personal_income_only_underwriting_flag = true

cash_flow_dependent_flag = unknown
  when required underwriting source-of-repayment data is missing
```

### 6.5 Proposed residential risk weights by LTV and cash-flow dependency

| Regulatory LTV bucket | Not dependent on real estate cash flows | Dependent on real estate cash flows |
|---:|---:|---:|
| `<= 50%` | 20% | 30% |
| `> 50% and <= 60%` | 25% | 35% |
| `> 60% and <= 80%` | 30% | 45% |
| `> 80% and <= 90%` | 40% | 60% |
| `> 90% and <= 100%` | 50% | 75% |
| `> 100%` | 70% | 105% |

### 6.6 Other real estate treatment

Other real estate exposures receive **150% risk weight**, except when the exposure is a residential mortgage exposure that is **not dependent on real-estate cash flows**, in which case the proposed treatment is **100% risk weight**.

Examples that may fall into other real estate exposure treatment:

- Junior-lien HELOC where the bank does not hold the first lien.
- Closed-end second mortgage where the senior lien is external.
- Exposure that fails regulatory residential real estate criteria but remains secured by residential real estate.
- Real estate exposure with missing or invalid lien/valuation/underwriting data.

### 6.7 Off-balance commitments

For unused commitments:

| Commitment type | Proposed CCF concept |
|---|---:|
| Unconditionally cancelable commitment | 10% CCF |
| Other commitments | Generally 40% CCF |

Important distinction:

```text
LTV numerator uses the notional undrawn committed amount.
RWA exposure uses CCF-adjusted off-balance exposure.
```

Do not conflate these.

---

## 7. Recommended curated-view design

A literal single table is possible, but a naive single mortgage-loan view will fail because Basel needs multiple grains:

- loan
- commitment
- property
- lien group
- borrower/obligor
- servicing relationship
- MSA asset
- servicing advance
- pipeline position
- securitization position
- MBS/RMBS security
- derivative hedge
- GL/financial metric
- operational loss event

### Recommended logical view

```text
home_lending_basel_curated_vw
```

Recommended logical row grain:

```text
one row per:
  as_of_date
+ legal_entity_id
+ exposure_id
+ exposure_component_type
```

Alternative compatible grain:

```text
one row per:
  as_of_date
+ legal_entity_id
+ record_type
+ exposure_or_position_or_event_id
```

### Required `record_type` / `exposure_component_type` enum

```text
LOAN
HELOC_LINE
UNFUNDED_COMMITMENT
HFS_LOAN
HFI_LOAN
TRADING_MORTGAGE_ASSET
PIPELINE_IRLC
FORWARD_SALE_COMMITMENT
MBS_RMBS_POSITION
SECURITIZATION_TRANCHE
AGENCY_MBS
NONAGENCY_RMBS
MSA_ASSET
SERVICING_ONLY_LOAN
SERVICING_ADVANCE
REP_WARRANTY_RECOURSE_EXPOSURE
DERIVATIVE_HEDGE
OP_RISK_FINANCIAL_METRIC
OP_LOSS_EVENT
```

### Physical/semantic design recommendation

Use one consumption view, but do not build it as one physical source table. Build governed domain components and expose a conformed semantic view.

Recommended component facts/dimensions:

```text
loan_exposure_fact
commitment_fact
collateral_property_dim
lien_group_dim
borrower_underwriting_dim
servicing_fact
msa_fact
capital_markets_instrument_fact
securitization_fact
operational_risk_period_fact
operational_loss_event_fact
basel_derivation_fact
```

Recommended Home Lending sub-domain components:

```text
hl_borrower_underwriting_curated
hl_collateral_valuation_curated
hl_loan_servicing_curated
hl_lien_stack_curated
hl_heloc_commitment_curated
hl_servicing_msa_curated
hl_capital_markets_pipeline_curated
hl_mbs_securitization_curated
hl_operational_risk_attribution_curated
hl_basel_derivation_curated
```

Source product roles:

```text
Originations     -> borrower, underwriting, collateral, appraisals, product, purpose
Servicing        -> current balance, delinquency, nonaccrual, lien state, HELOC line, modification, MSA, servicing relationship
Capital Markets  -> HFS/trading, pipeline, IRLC, sale, securitization, MBS/RMBS, hedge, fair value
Finance/Risk     -> GL, RWA engine, capital numerator, operational-risk engine, regulatory reporting
```

Home Lending should not invent Finance/Risk outputs. It should provide source-of-truth Home Lending inputs plus join keys, derivation explainability, and preview fields where useful.

---

## 8. Full curated-view data requirements

Legend:

| Marker | Meaning |
|---|---|
| `R` | Raw/mastered source attribute |
| `D` | Derived in curated layer |
| `P` | Parameter/rule-table lookup |
| `H` | Historical snapshot required |
| `O` | Originations |
| `S` | Servicing |
| `CM` | Capital Markets |
| `F/R` | Finance/Risk external join or downstream calculation |

### 8.1 Keys, scope, lineage, and reporting

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `as_of_date` | `DATE` | R/H | S / CM / F/R | Regulatory reporting snapshot date |
| `reporting_period_id` | `STRING` | D | F/R | Example: `2026Q1` |
| `basel_rule_version` | `STRING` | P | F/R | Example: `US_B3E_2026_NPR`; mandatory because rule is not final |
| `capital_approach` | `ENUM` | P | F/R | `expanded_risk_based_approach`, `standardized`, etc. |
| `calculation_parameter_set_id` | `STRING` | P | F/R | Links to rule parameter table |
| `capital_view_row_id` | `STRING` | D | Curated | Hash of `as_of_date`, `legal_entity_id`, `record_type`, exposure id |
| `legal_entity_id` | `STRING` | R | S / CM / F/R | Bank legal entity owning or servicing exposure |
| `booking_entity_id` | `STRING` | R | S / CM | Booking/subsidiary entity |
| `consolidation_scope_code` | `ENUM` | R/D | F/R | Consolidated BHC, bank subsidiary, nonbank sub, off-balance |
| `consolidation_scope_flag` | `BOOLEAN` | D | F/R | Include/exclude from consolidated bank calculation |
| `business_unit_code` | `STRING` | R | O / S / CM | Home Lending, Mortgage Banking, Servicing, MSR, Capital Markets |
| `line_of_business_code` | `STRING` | R | O / S / CM | LOB/sub-LOB code |
| `source_system_product` | `ENUM` | R | Curated | `ORIGINATIONS`, `SERVICING`, `CAPITAL_MARKETS`, `FINANCE_RISK` |
| `source_system_name` | `STRING` | R | O / S / CM | LOS, servicing platform, hedge/pipeline platform, MBS platform |
| `source_record_id` | `STRING` | R | O / S / CM | Native source primary key |
| `record_type` | `ENUM` | R/D | Curated | Grain discriminator |
| `exposure_id` | `STRING` | D | Curated | Canonical Basel exposure ID |
| `exposure_component_id` | `STRING` | D | Curated | Distinguishes drawn, undrawn, MSA, security, hedge, etc. |
| `exposure_component_type` | `ENUM` | D | Curated | `loan_drawn_balance`, `undrawn_commitment`, `msa_asset`, `rmbs_tranche`, etc. |
| `application_id` | `STRING` | R | O | Required for pipeline/origination lineage |
| `pipeline_application_id` | `STRING` | R | O / CM | Pipeline lineage |
| `loan_id` | `STRING` | R | O / S | Enterprise loan id |
| `note_id` | `STRING` | R | O / S | Note-level id where multiple notes exist |
| `facility_id` | `STRING` | R | O / S | Facility/credit line id; especially for HELOC |
| `commitment_id` | `STRING` | R | O / S / CM | HELOC, IRLC, forward commitment |
| `servicing_loan_id` | `STRING` | R | S | Required even when loan is not bank-owned |
| `investor_loan_id` | `STRING` | R | S / CM | GSE, agency, private investor id |
| `borrower_id_token` | `STRING` | R/D | O / S | Tokenized borrower id |
| `borrower_id_hash` | `STRING` | R/D | O / S | Privacy-safe borrower hash |
| `co_borrower_count` | `INTEGER` | R | O / S | Count of obligated co-borrowers |
| `borrower_count` | `INTEGER` | R | O | Number of obligors |
| `collateral_property_id` | `STRING` | R | O / S | Property/collateral id |
| `property_collateral_id` | `STRING` | R | O / S | Alternate property/collateral id |
| `collateral_group_id` | `STRING` | D | O / S | Links multiple liens/loans on same collateral |
| `lien_group_id` | `STRING` | D | O / S | Groups first + junior liens on same property |
| `security_position_id` | `STRING` | R | CM | MBS/RMBS/trading position id |
| `instrument_id` | `STRING` | R | CM | CUSIP, trade ID, derivative ID, security ID |
| `servicing_asset_id` | `STRING` | R | S | MSA/servicing contract ID |
| `msa_asset_id` | `STRING` | R | S / CM | MSA valuation asset id |
| `securitization_pool_id` | `STRING` | R | CM / S | Pool or securitization ID |
| `gl_account_id` | `STRING` | R | F/R | GL tie-out account |
| `cost_center_id` | `STRING` | R | F/R | Product/cost-center attribution |
| `product_profit_center_id` | `STRING` | R | F/R | Operational-risk / P&L attribution |
| `regulatory_report_line_code` | `STRING` | D | F/R | FR Y-9C / Call Report / FFIEC mapping |
| `currency_code` | `STRING` | R | S / CM | ISO currency |
| `exchange_rate_to_usd` | `DECIMAL(18,8)` | R/D | F/R | Needed if non-USD exposure exists |
| `data_lineage_hash` | `STRING` | D | Curated | Audit lineage fingerprint |
| `lineage_batch_id` | `STRING` | R | Curated | Batch/process id |
| `source_extract_ts` | `TIMESTAMP` | R | O / S / CM | Source extraction timestamp |
| `loaded_at_ts` | `TIMESTAMP` | R | Curated | Load timestamp |
| `last_updated_ts` | `TIMESTAMP` | R | Curated | Curated-row update timestamp |
| `source_record_hash` | `STRING` | D | Curated | Change detection and audit |
| `record_effective_from_ts` | `TIMESTAMP` | R/H | Curated | SCD effective start |
| `record_effective_to_ts` | `TIMESTAMP` | R/H | Curated | SCD effective end |
| `current_record_flag` | `BOOLEAN` | D | Curated | Current-state indicator |
| `data_quality_status` | `ENUM` | D | Curated | `PASS`, `WARN`, `FAIL`, `SUPPRESSED` |
| `missing_data_reason_code` | `STRING` | D | Curated | Required when Basel treatment falls back due to missing data |

### 8.2 Product, exposure, and accounting classification

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `product_family` | `ENUM` | R | O / S / CM | Mortgage, HELOC, home equity loan, reverse, construction, MSA, MBS/RMBS, derivative, pipeline |
| `home_lending_exposure_type` | `ENUM` | D | O / S / CM | Controlled taxonomy from section 5 |
| `product_type_detail` | `ENUM` | R | O / S / CM | First mortgage, second mortgage, HELOC first lien, HELOC junior lien, construction-perm, etc. |
| `loan_product_type` | `ENUM` | R | O / S | First mortgage, HELOC, second mortgage, reverse, construction, bridge |
| `credit_facility_type` | `ENUM` | R | O / S | `closed_end`, `open_end`, `revolving_line`, `commitment` |
| `loan_purpose_code` | `ENUM` | R | O | Purchase, refinance, cash-out refinance, home improvement, construction, bridge, other |
| `loan_purpose` | `ENUM` | R | O | Purchase, rate/term refi, cash-out refi, home equity, construction, bridge |
| `hmda_purpose_code` | `STRING` | R | O | Useful because HMDA fields often capture required purpose/property dimensions |
| `origination_channel_code` | `ENUM` | R | O | Retail, correspondent, wholesale, broker, bulk purchase |
| `origination_channel` | `ENUM` | R | O | Retail, correspondent, wholesale, digital, branch |
| `originated_or_purchased_code` | `ENUM` | R | O / CM | Originated, purchased, acquired, repurchased |
| `acquisition_date` | `DATE` | R | CM / S | For purchased/acquired loans and op-risk acquired-entity lineage |
| `loan_program_type` | `ENUM` | R | O | Conventional, FHA, VA, USDA, jumbo, portfolio, reverse |
| `agency_program_type` | `ENUM` | R | O / S / CM | Conventional conforming, jumbo, FHA, VA, USDA/RHS, HECM, GSE, private-label |
| `conforming_status` | `ENUM` | D | O / CM | Conforming, nonconforming, jumbo |
| `qualified_mortgage_flag` | `BOOLEAN` | R | O | Compliance and RMBS prime/subprime classification support |
| `qualified_residential_mortgage_flag` | `BOOLEAN` | D | O / CM | RMBS prime mapping |
| `higher_priced_mortgage_loan_flag` | `BOOLEAN` | R | O | RMBS subprime mapping |
| `high_cost_mortgage_flag` | `BOOLEAN` | R | O | Compliance/risk attribute; RMBS subprime mapping |
| `hpml_flag` | `BOOLEAN` | R | O | Higher-priced mortgage loan flag |
| `reverse_mortgage_flag` | `BOOLEAN` | R | O / S | Reverse mortgage indicator |
| `construction_to_perm_flag` | `BOOLEAN` | R | O | Construction/permanent transition |
| `bridge_loan_flag` | `BOOLEAN` | R | O | Bridge loan indicator |
| `heloc_flag` | `BOOLEAN` | R | O / S | Home equity line indicator |
| `heloc_draw_status` | `ENUM` | R | S | `draw`, `repayment`, `frozen`, `terminated` |
| `heloc_converted_closed_end_flag` | `BOOLEAN` | R | S | HELOC converted after draw period |
| `basel_exposure_class` | `ENUM` | D | Curated / F/R | Regulatory residential real estate, other real estate, ADC, securitization, MSA, derivative, market-risk position |
| `residential_mortgage_exposure_flag` | `BOOLEAN` | D | Curated | Dwelling-secured mortgage exposure indicator |
| `real_estate_exposure_flag` | `BOOLEAN` | D | Curated | Exposure secured by residential/real estate collateral |
| `real_estate_exposure_type` | `ENUM` | D | Curated | Regulatory residential, other residential, ADC, pre-sold construction, statutory multifamily, HVCRE, CRE |
| `regulatory_residential_re_flag` | `BOOLEAN` | D | Curated | True only if first-lien and prudential criteria pass |
| `regulatory_residential_re_exposure_flag` | `BOOLEAN` | D | Curated | Same concept; use one canonical name in implementation |
| `other_real_estate_exposure_flag` | `BOOLEAN` | D | Curated | True when fails RRE/CRE/ADC/statutory category and remains real-estate exposure |
| `adc_exposure_flag` | `BOOLEAN` | D | O | Acquisition/development/construction exposure |
| `pre_sold_construction_flag` | `BOOLEAN` | D | O | Construction loan qualifying as pre-sold construction |
| `pre_sold_construction_loan_flag` | `BOOLEAN` | D | O | Same concept; normalize name |
| `statutory_multifamily_flag` | `BOOLEAN` | D | O / S | Statutory multifamily treatment |
| `statutory_multifamily_mortgage_flag` | `BOOLEAN` | D | O / S | Same concept; normalize name |
| `hvc_re_flag` | `BOOLEAN` | D | O / S | HVCRE indicator |
| `hvcre_exposure_flag` | `BOOLEAN` | D | O / S | Same concept; normalize name |
| `balance_sheet_ownership_code` | `ENUM` | R/D | S / CM / F/R | Owned, sold, securitized, serviced only, subserviced, derecognized |
| `servicing_relationship_code` | `ENUM` | R | S | Owned/serviced, owned-serviced-by-other, serviced-for-others, subserviced |
| `accounting_classification_code` | `ENUM` | R | CM / F/R | HFI, HFS, trading, FVO, AFS, HTM, derecognized, MSA |
| `accounting_portfolio` | `ENUM` | R | S / CM | `HFI`, `HFS`, `AFS`, `HTM`, `Trading`, `MSA`, `OffBalance` |
| `banking_or_trading_book_code` | `ENUM` | R/D | CM / F/R | Banking book vs trading book |
| `fair_value_option_flag` | `BOOLEAN` | R | CM / F/R | Required for accounting and market-risk path |
| `sale_or_transfer_status_code` | `ENUM` | R | CM / S | Unsold, sold, transferred HFS, securitized, repurchased |
| `securitized_flag` | `BOOLEAN` | R | CM | True when loan/asset is in securitized pool |
| `retained_interest_flag` | `BOOLEAN` | R | CM | Required for securitization RWA |
| `recourse_or_repwarranty_flag` | `BOOLEAN` | R/D | CM / S | Identify off-balance/contingent exposure |
| `investor_type_code` | `ENUM` | R | S / CM | Portfolio, Fannie, Freddie, Ginnie, FHA, VA, USDA, private investor, private-label |
| `investor_id` | `STRING` | R | S / CM | Investor or purchaser identifier |

### 8.3 Contract, rate, amortization, and lifecycle fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `application_date` | `DATE` | R | O | Pipeline / commitment lineage |
| `note_date` | `DATE` | R | O | Contract note date |
| `origination_date` | `DATE` | R | O | Basel and historical underwriting anchor |
| `closing_date` | `DATE` | R | O | Funding/closing date |
| `funding_date` | `DATE` | R | O / S | Exposure start |
| `maturity_date` | `DATE` | R | O / S | Contract maturity |
| `contractual_term_months` | `INTEGER` | D | O / S | Original term |
| `original_term_months` | `INTEGER` | R | O | Original contract term |
| `remaining_term_months` | `INTEGER` | D/H | S | Current remaining term: `maturity_date - as_of_date` |
| `rate_type_code` | `ENUM` | R | O / S | Fixed, ARM, step-rate, variable, reverse |
| `interest_rate_type` | `ENUM` | R | O / S | Fixed, ARM, hybrid ARM |
| `original_interest_rate` | `DECIMAL(9,6)` | R | O | Original note rate |
| `original_interest_rate_pct` | `DECIMAL(9,6)` | R | O | Same concept; normalize name |
| `current_interest_rate` | `DECIMAL(9,6)` | R/H | S | Current coupon |
| `current_interest_rate_pct` | `DECIMAL(9,6)` | R/H | S | Same concept; normalize name |
| `index_name` | `STRING` | R | O / S | SOFR, Prime, Treasury, etc. |
| `arm_index_name` | `STRING` | R | O / S | ARM index name |
| `margin_rate` | `DECIMAL(9,6)` | R | O / S | ARM/HELOC margin |
| `arm_margin_pct` | `DECIMAL(9,6)` | R | O / S | Same concept; normalize name |
| `rate_floor` | `DECIMAL(9,6)` | R | O / S | Rate floor |
| `rate_ceiling` | `DECIMAL(9,6)` | R | O / S | Rate ceiling/cap |
| `next_rate_reset_date` | `DATE` | R/H | S | ARM/HELOC repricing |
| `repricing_frequency_months` | `INTEGER` | R | O / S | Repricing interval |
| `amortization_type_code` | `ENUM` | R | O / S | Fully amortizing, interest-only, balloon, negative amortization, reverse |
| `amortization_type` | `ENUM` | R | O / S | Same concept; normalize name |
| `payment_schedule_type_code` | `ENUM` | R | O / S | Monthly, biweekly, interest-only, reverse disbursement, other |
| `interest_only_flag` | `BOOLEAN` | R | O / S | Product risk attribute |
| `interest_only_end_date` | `DATE` | R | O / S | IO period end |
| `balloon_flag` | `BOOLEAN` | R | O / S | Balloon risk attribute |
| `balloon_date` | `DATE` | R | O / S | Balloon maturity |
| `negative_amortization_flag` | `BOOLEAN` | R | O / S | Required for legacy/nontraditional products |
| `scheduled_monthly_payment_amount` | `DECIMAL(18,2)` | R/H | S | Borrower payment |
| `payment_due_date` | `DATE` | R/H | S | Next/current due date |
| `escrow_required_flag` | `BOOLEAN` | R | O / S | Servicing and collateral control |
| `line_revolving_flag` | `BOOLEAN` | R | O / S | HELOC/open-end indicator |
| `heloc_draw_period_end_date` | `DATE` | R | O / S | HELOC lifecycle |
| `heloc_repayment_period_start_date` | `DATE` | R | O / S | HELOC repayment phase |
| `line_freeze_flag` | `BOOLEAN` | R/H | S | Indicates ability to draw |
| `line_closed_flag` | `BOOLEAN` | R/H | S | Commitment availability |

### 8.4 Exposure amount, balance, and commitment fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `original_loan_amount` | `DECIMAL(18,2)` | R | O | Original note amount |
| `original_commitment_amount` | `DECIMAL(18,2)` | R | O | Original credit line or commitment |
| `unpaid_principal_balance` | `DECIMAL(18,2)` | R/H | S | Current UPB |
| `current_upb_amount` | `DECIMAL(18,2)` | R/H | S | Same concept; normalize name |
| `current_amortized_balance` | `DECIMAL(18,2)` | R/H | S / F/R | Used in regulatory LTV extension of credit |
| `current_amortized_cost_amount` | `DECIMAL(18,2)` | R/H | S / CM | Basel LTV numerator and accounting |
| `drawn_principal_amount` | `DECIMAL(18,2)` | R/H | S | Drawn portion; critical for HELOC |
| `available_credit_line_amount` | `DECIMAL(18,2)` | R/H | S | Remaining available line |
| `available_credit_amount` | `DECIMAL(18,2)` | R/H | S | Same concept; normalize name |
| `total_credit_line_amount` | `DECIMAL(18,2)` | R/H | S | HELOC line limit |
| `current_commitment_limit` | `DECIMAL(18,2)` | R/H | S | Current line limit |
| `commitment_contractual_amount` | `DECIMAL(18,2)` | R | O / S | Off-balance component |
| `commitment_maturity_date` | `DATE` | R | O / S | Commitment term |
| `commitment_legally_binding_flag` | `BOOLEAN` | R | O / S | Commitment definition |
| `commitment_cancelability_code` | `ENUM` | R | O / S | Unconditionally cancelable, conditionally cancelable, irrevocable |
| `unconditionally_cancelable_flag` | `BOOLEAN` | D | O / S | Determines 10% vs 40% CCF |
| `undrawn_committed_amount` | `DECIMAL(18,2)` | R/D/H | S | Included in regulatory LTV extension of credit |
| `undrawn_commitment_amount` | `DECIMAL(18,2)` | R/D/H | S | Same concept; normalize name |
| `funded_status_code` | `ENUM` | D | S | Funded, partially funded, unfunded, closed, frozen |
| `accrued_interest_receivable` | `DECIMAL(18,2)` | R | S / F/R | Needed for carrying-value reconciliation |
| `accrued_interest_receivable_amount` | `DECIMAL(18,2)` | R | S / F/R | Same concept; normalize name |
| `deferred_fee_cost_amount` | `DECIMAL(18,2)` | R | F/R | Accounting balance reconciliation |
| `deferred_fees_costs_amount` | `DECIMAL(18,2)` | R | S / F/R | Same concept; normalize name |
| `unamortized_premium_discount_amount` | `DECIMAL(18,2)` | R | F/R | Accounting balance reconciliation |
| `allowance_for_credit_loss_amount` | `DECIMAL(18,2)` | R | F/R | Not used to reduce proposed LTV, but needed for accounting reconciliation |
| `allowance_amount` | `DECIMAL(18,2)` | R | S / F/R | Same concept; normalize name |
| `current_carrying_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Balance sheet amount |
| `carrying_value_amount` | `DECIMAL(18,2)` | R/H | S / CM / F/R | Balance-sheet exposure |
| `fair_value_amount` | `DECIMAL(18,2)` | R/H | CM / F/R | HFS/trading/FVO/MSA |
| `book_value_amount` | `DECIMAL(18,2)` | R/H | F/R | GL carrying amount |
| `exposure_total_outstanding_amount` | `DECIMAL(18,2)` | D | Curated | Usually current amortized/drawn balance before undrawn |
| `extension_of_credit_amount` | `DECIMAL(18,2)` | D | Curated | `current_amortized_balance + undrawn_committed_amount`; required for Basel LTV |
| `extension_of_credit_for_ltv_amount` | `DECIMAL(18,2)` | D | Curated | Same concept; normalize name |
| `exposure_amount_pre_ccf` | `DECIMAL(18,2)` | D | Curated / F/R | Before credit conversion factor |
| `credit_conversion_factor_pct` | `DECIMAL(9,4)` | P | F/R | 10%, 40%, or other applicable CCF |
| `ccf_percent` | `DECIMAL(7,4)` | P | F/R | Same concept; normalize name |
| `off_balance_exposure_amount` | `DECIMAL(18,2)` | D | Curated / S | `undrawn_commitment_amount × CCF` |
| `exposure_at_default_amount` | `DECIMAL(18,2)` | D | F/R | Final exposure input to RWA engine |
| `usd_exposure_amount` | `DECIMAL(18,2)` | D | Curated / F/R | Exposure converted to USD |
| `combined_lien_balance_amount` | `DECIMAL(18,2)` | D | Curated | Sum of known lien stack |
| `combined_lien_exposure_amount` | `DECIMAL(18,2)` | D | Curated | Sum bank-held first and junior exposures in lien group |
| `chargeoff_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Credit performance |
| `recovery_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Recovery history |

### 8.5 Borrower, occupancy, and underwriting fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `borrower_type_code` | `ENUM` | R | O | Natural person, trust, LLC, corporation, other |
| `natural_person_flag` | `BOOLEAN` | D | O | Helps distinguish consumer vs business-purpose dwelling-secured loans |
| `occupancy_type_code` | `ENUM` | R | O / S | Primary, second home, investment/rental, owner-occupied, mixed-use |
| `occupancy_type` | `ENUM` | R | O / S | Same concept; normalize name |
| `principal_residence_flag` | `BOOLEAN` | D | O / S | Critical for cash-flow dependency |
| `owner_occupied_flag` | `BOOLEAN` | D | O | Eligibility criterion |
| `second_home_flag` | `BOOLEAN` | D | O / S | Cash-flow dependency logic |
| `investment_property_flag` | `BOOLEAN` | D | O / S | Cash-flow dependency logic |
| `investor_property_flag` | `BOOLEAN` | D | O / S | Same concept; normalize name |
| `rental_property_flag` | `BOOLEAN` | D | O / S | Cash-flow dependency logic |
| `qualifying_income_amount` | `DECIMAL(18,2)` | R | O | Underwriting repayment capacity |
| `verified_income_flag` | `BOOLEAN` | R | O | Prudential underwriting evidence |
| `income_verified_flag` | `BOOLEAN` | R | O | Same concept; normalize name |
| `income_verification_type_code` | `ENUM` | R | O | Full doc, bank statement, stated income, asset depletion, other |
| `documentation_level_code` | `ENUM` | R | O | Full doc, alternative doc, no doc, streamlined |
| `documentation_type` | `ENUM` | R | O | Same concept; normalize name |
| `source_of_repayment_type` | `ENUM` | R | O | Personal income, rental income, sale/refi, mixed |
| `rental_income_used_flag` | `BOOLEAN` | R | O | Cash-flow dependency input |
| `rental_income_used_for_underwriting_flag` | `BOOLEAN` | R | O | Same concept; normalize name |
| `lease_income_used_flag` | `BOOLEAN` | R | O | Cash-flow dependency input |
| `sale_proceeds_used_for_repayment_flag` | `BOOLEAN` | R | O | Cash-flow dependency input |
| `refinance_proceeds_used_for_repayment_flag` | `BOOLEAN` | R | O | Cash-flow dependency input |
| `sale_or_refi_used_for_repayment_flag` | `BOOLEAN` | D | O | Combined sale/refi cash-flow dependency input |
| `personal_income_only_underwriting_flag` | `BOOLEAN` | D | O | True when no property cash flow/re-sale/refi reliance |
| `debt_to_income_ratio` | `DECIMAL(9,6)` | R | O | ATR/prudent underwriting |
| `housing_expense_ratio` | `DECIMAL(9,6)` | R | O | Front-end DTI |
| `debt_service_coverage_ratio` | `DECIMAL(9,6)` | R | O | Rental/investor property analysis |
| `loan_to_income_ratio` | `DECIMAL(9,4)` | D | O | Optional credit-risk input |
| `borrower_credit_score` | `INTEGER` | R | O / S | Creditworthiness evidence |
| `credit_score_model_code` | `STRING` | R | O | FICO, Vantage, etc. |
| `credit_score_date` | `DATE` | R | O | Underwriting timestamp |
| `ability_to_repay_flag` | `BOOLEAN` | R/D | O | ATR evidence |
| `ability_to_repay_evaluated_flag` | `BOOLEAN` | R | O | Same concept; normalize name |
| `atr_exemption_reason_code` | `STRING` | R | O | Required when ATR not applicable |
| `underwriting_decision_date` | `DATE` | R | O | Underwriting anchor |
| `underwriting_policy_id` | `STRING` | R | O | Policy lineage |
| `underwriting_policy_version` | `STRING` | R | O | Versioned underwriting policy lineage |
| `prudent_underwriting_flag` | `BOOLEAN` | D | Curated / O | Required for regulatory residential RE eligibility |
| `supervisory_ltv_limit_pct` | `DECIMAL(9,4)` | P | Curated / O | Underwriting standard check |
| `supervisory_ltv_compliance_flag` | `BOOLEAN` | D | Curated / O | Based on policy/supervisory threshold |
| `original_ltv_ratio` | `DECIMAL(9,6)` | R/D | O | Origination LTV |
| `original_cltv_ratio` | `DECIMAL(9,6)` | R/D | O | Combined LTV |
| `original_hcltv_ratio` | `DECIMAL(9,6)` | R/D | O | HELOC/high-credit LTV |
| `borrower_reserves_amount` | `DECIMAL(18,2)` | R | O | Underwriting capacity evidence |

### 8.6 Property, collateral, and valuation fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `property_type_code` | `ENUM` | R | O / S | 1-4 family, condo, co-op, manufactured, multifamily, mixed-use, land, etc. |
| `property_type` | `ENUM` | R | O / S | Same concept; normalize name |
| `number_of_units` | `INTEGER` | R | O / S | Required to distinguish 1-4 vs 5+ multifamily |
| `dwelling_flag` | `BOOLEAN` | D | O | Dwelling-secured classification |
| `one_to_four_family_flag` | `BOOLEAN` | D | O | Mortgage-banking and capital classification |
| `multifamily_5plus_flag` | `BOOLEAN` | D | O | Could move out of core residential treatment |
| `mixed_use_flag` | `BOOLEAN` | R/D | O | May affect exposure classification |
| `manufactured_home_flag` | `BOOLEAN` | R | O | Property-type dimension |
| `condo_flag` | `BOOLEAN` | R | O | Property-type dimension |
| `coop_flag` | `BOOLEAN` | R | O | Property-type dimension |
| `condo_coop_flag` | `BOOLEAN` | D | O | Consolidated condo/co-op flag |
| `property_address_hash` | `STRING` | D | O / S | Privacy-safe property key |
| `property_state_code` | `STRING` | R | O / S | Geography |
| `property_country_code` | `STRING` | R | O / S | U.S./non-U.S. treatment |
| `property_county_code` | `STRING` | R | O / S | Geography |
| `property_msa_code` | `STRING` | R/D | O / S | Geography/market analysis |
| `property_zip5` | `STRING` | R | O / S | Geography |
| `property_zip_code` | `STRING` | R | O / S | Same concept; normalize name |
| `property_occupancy_status_code` | `ENUM` | R/H | S | Occupied, vacant, tenant-occupied, construction, unknown |
| `title_verified_flag` | `BOOLEAN` | R | O | Lien enforceability support |
| `perfected_security_interest_flag` | `BOOLEAN` | R/D | O / S | Required for lien/collateral reliance |
| `security_interest_perfected_flag` | `BOOLEAN` | R/D | O / S | Same concept; normalize name |
| `appraisal_required_flag` | `BOOLEAN` | D | O | Indicates valuation standard path |
| `valuation_method_code` | `ENUM` | R | O | Appraisal, evaluation, AVM, BPO, purchase price, independent valuation |
| `valuation_method` | `ENUM` | R | O | Same concept; normalize name |
| `original_appraised_value_amount` | `DECIMAL(18,2)` | R | O | Origination valuation |
| `appraised_market_value_amount` | `DECIMAL(18,2)` | R | O | Regulatory property value input |
| `purchase_price_amount` | `DECIMAL(18,2)` | R | O | Needed for purchase-money property value |
| `acquisition_cost_amount` | `DECIMAL(18,2)` | R | O | Basel property value may use lower of cost/market for purchase |
| `origination_market_value_amount` | `DECIMAL(18,2)` | R | O | Market value at origination |
| `value_at_origination_amount` | `DECIMAL(18,2)` | D | Curated | Regulatory valuation anchor |
| `regulatory_property_value_amount` | `DECIMAL(18,2)` | D | Curated | Denominator for Basel LTV |
| `valuation_date` | `DATE` | R | O | Appraisal/evaluation date |
| `valuation_source_system` | `STRING` | R | O | Source lineage |
| `valuation_independent_flag` | `BOOLEAN` | R/D | O | Required for non-appraisal-rule valuations |
| `independent_valuation_flag` | `BOOLEAN` | R/D | O | Same concept; normalize name |
| `appraisal_rule_compliant_flag` | `BOOLEAN` | R/D | O | Required valuation-control field |
| `readily_marketable_collateral_value_amount` | `DECIMAL(18,2)` | R/D | O / S | Included only if eligible and discounted |
| `other_acceptable_collateral_value_amount` | `DECIMAL(18,2)` | R/D | O / S | Included only if eligible and discounted |
| `collateral_discount_amount` | `DECIMAL(18,2)` | D | Curated | Discount applied to non-real-estate collateral |
| `value_increasing_modification_flag` | `BOOLEAN` | R/D | O / S | Allows specific value update if supported |
| `value_increasing_modification_amount` | `DECIMAL(18,2)` | R/D | O / S | Improvement amount |
| `revised_property_value_amount` | `DECIMAL(18,2)` | R | S | Only if allowed by rule exception |
| `value_revision_reason_code` | `ENUM` | R | S / F/R | Supervisor down, disaster/permanent reduction, value-improving modification |
| `extraordinary_permanent_value_reduction_flag` | `BOOLEAN` | R/D | S | Disaster/impairment downward adjustment trigger |
| `supervisor_downward_value_revision_flag` | `BOOLEAN` | R | F/R | Supervisor-required valuation reduction |
| `current_property_value_optional_amount` | `DECIMAL(18,2)` | R/H | S / CM | Useful for risk, not default Basel LTV denominator |
| `valuation_refresh_date` | `DATE` | R/H | S / CM | Current valuation date if refreshed |
| `property_value_derivation_code` | `STRING` | D | Curated | Explains regulatory property value calculation |

### 8.7 Lien stack and collateral priority fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `recorded_lien_position_code` | `ENUM` | R | O / S | First, second, third+, unknown |
| `lien_position` | `ENUM` | R | O / S | First, junior, unknown |
| `first_lien_flag` | `BOOLEAN` | D | O / S | Basel regulatory residential test |
| `junior_lien_flag` | `BOOLEAN` | D | O / S | Other real estate / combined lien test |
| `first_priority_legally_enforceable_flag` | `BOOLEAN` | R | O / S | Required for first-lien treatment |
| `senior_lien_balance_amount` | `DECIMAL(18,2)` | R/D/H | O / S | Known senior lien exposure |
| `junior_lien_balance_amount` | `DECIMAL(18,2)` | R/D/H | O / S | Known junior exposure |
| `known_external_senior_lien_amount` | `DECIMAL(18,2)` | R/H | O / S | Needed for bank junior liens |
| `bank_holds_first_lien_flag` | `BOOLEAN` | D | Curated / S | Determines whether junior may be linked to bank-held first |
| `bank_holds_junior_lien_flag` | `BOOLEAN` | D | Curated / S | Identifies second/HELOC exposure |
| `intervening_lien_flag` | `BOOLEAN` | R/D | O / S | Critical for lien-priority treatment |
| `combined_lien_treatment_required_flag` | `BOOLEAN` | D | Curated / S | True when first + junior held by bank and no intervening lien |
| `combined_lien_group_exposure_id` | `STRING` | D | Curated / S | Combined exposure key |
| `simultaneous_second_flag` | `BOOLEAN` | R/D | O | Piggyback/simultaneous lien indicator |
| `piggyback_loan_flag` | `BOOLEAN` | R/D | O | Piggyback structure |
| `cross_collateralized_flag` | `BOOLEAN` | R/D | O / S | Loan/property relationship |
| `first_lien_loan_id` | `STRING` | R/D | O / S | Link to first lien where bank owns/knows it |
| `linked_junior_lien_loan_id` | `STRING` | R/D | O / S | Link to second/HELOC |
| `title_policy_type_code` | `ENUM` | R | O | Title policy type |
| `title_priority_confirmed_flag` | `BOOLEAN` | R/D | O / S | Evidence of enforceable lien order |
| `lien_perfection_date` | `DATE` | R | O / S | Perfection timestamp |
| `payoff_subordination_status_code` | `ENUM` | R/H | S | Subordination/payoff status |

### 8.8 Delinquency, default, nonaccrual, and modification fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `loan_status_code` | `ENUM` | R/H | S | Active, paid off, charged off, REO, foreclosed, sold, service-released |
| `servicing_status_code` | `ENUM` | R/H | S | Boarding, active servicing, transferred, subserviced, released |
| `days_past_due` | `INTEGER` | R/H | S | Required for 90+ treatment |
| `delinquency_bucket_code` | `ENUM` | D/H | Curated | Current, 30, 60, 90+, foreclosure, REO |
| `past_due_30_plus_flag` | `BOOLEAN` | D | S | Performance segmentation |
| `past_due_60_plus_flag` | `BOOLEAN` | D | S | Performance segmentation |
| `past_due_90_plus_flag` | `BOOLEAN` | D | S | Basel override / default |
| `past_due_principal_amount` | `DECIMAL(18,2)` | R/H | S | Performance detail |
| `past_due_interest_amount` | `DECIMAL(18,2)` | R/H | S | Performance detail |
| `nonaccrual_flag` | `BOOLEAN` | R/H | S / F/R | Critical Basel override |
| `nonaccrual_date` | `DATE` | R/H | S / F/R | Nonaccrual history |
| `default_flag` | `BOOLEAN` | R/D/H | S | Default indicator |
| `default_date` | `DATE` | R/H | S | Default timestamp |
| `default_status_code` | `ENUM` | R | S | Current default status |
| `nonperforming_status_date` | `DATE` | R | S | Timing |
| `foreclosure_flag` | `BOOLEAN` | R/H | S | Loss/default status |
| `foreclosure_start_date` | `DATE` | R/H | S | Foreclosure timestamp |
| `foreclosure_status_code` | `ENUM` | R | S | Default servicing |
| `reo_flag` | `BOOLEAN` | R/H | S | Real-estate-owned status; may no longer be loan exposure |
| `bankruptcy_flag` | `BOOLEAN` | R/H | S | Borrower bankruptcy |
| `charge_off_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Credit loss history |
| `charge_off_date` | `DATE` | R/H | S / F/R | Charge-off timestamp |
| `forbearance_flag` | `BOOLEAN` | R/H | S | Loss-mit status |
| `forbearance_start_date` | `DATE` | R/H | S | Forbearance period |
| `forbearance_end_date` | `DATE` | R/H | S | Forbearance period |
| `loss_mitigation_flag` | `BOOLEAN` | R/H | S | Loss-mit status |
| `loss_mitigation_status_code` | `ENUM` | R | S | Workout context |
| `modification_flag` | `BOOLEAN` | R/H | S | Eligibility input |
| `modification_date` | `DATE` | R/H | S | Modification timestamp |
| `modification_type_code` | `ENUM` | R/H | S | Rate, term, principal, capitalization, forbearance, trial, permanent |
| `restructured_flag` | `BOOLEAN` | R/H | S / F/R | Regulatory residential RE eligibility input |
| `troubled_debt_restructuring_legacy_flag` | `BOOLEAN` | R/H | S / F/R | Legacy accounting/control flag |
| `hamp_only_modification_flag` | `BOOLEAN` | R/H | S | Useful for legacy rule-difference handling |
| `hamp_mod_only_flag` | `BOOLEAN` | R | S | Same concept; normalize name |
| `ninety_plus_or_nonaccrual_flag` | `BOOLEAN` | D/H | Curated | `days_past_due >= 90 OR nonaccrual_flag` |

### 8.9 Guarantees, insurance, and credit-risk mitigation

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `government_guarantee_flag` | `BOOLEAN` | R/D | O / S | FHA/VA/USDA etc. |
| `government_guarantee_type` | `ENUM` | R | O / S | FHA, VA, USDA, none |
| `guarantee_type_code` | `ENUM` | R | O / S | FHA, VA, USDA/RHS, FSA, other U.S. government, private |
| `guarantor_id` | `STRING` | R | O / S | Guarantor identifier |
| `guarantor_type_code` | `ENUM` | R | O / S | U.S. government, agency, GSE, private insurer, other |
| `guarantee_coverage_percent` | `DECIMAL(9,6)` | R | O / S | Coverage percentage |
| `government_guarantee_pct` | `DECIMAL(9,4)` | R | O / S | Same concept; normalize name |
| `guarantee_claimable_amount` | `DECIMAL(18,2)` | R/D | S | Amount recoverable |
| `guarantee_effective_date` | `DATE` | R | O / S | Start date |
| `guarantee_expiration_date` | `DATE` | R | O / S | End/cancellation date |
| `fha_case_number` | `STRING` | R | O / S | FHA lineage |
| `va_loan_number` | `STRING` | R | O / S | VA lineage |
| `usda_rh_case_number` | `STRING` | R | O / S | USDA/RHS lineage |
| `guaranteed_amount` | `DECIMAL(18,2)` | D | S | Current guaranteed exposure |
| `unguaranteed_amount` | `DECIMAL(18,2)` | D | S | Residual exposure |
| `gse_counterparty` | `ENUM` | R | CM / S | Fannie, Freddie, FHLB, Farmer Mac, none |
| `pmi_flag` | `BOOLEAN` | R | O / S | Mortgage insurance indicator |
| `pmi_provider_id` | `STRING` | R | O / S | PMI counterparty |
| `pmi_coverage_percent` | `DECIMAL(9,6)` | R | O / S | PMI coverage |
| `pmi_coverage_pct` | `DECIMAL(9,4)` | R | O / S | Same concept; normalize name |
| `pmi_cancellable_flag` | `BOOLEAN` | R | O / S | PMI servicing state |
| `lender_paid_mi_flag` | `BOOLEAN` | R | O / S | LPMI indicator |
| `mortgage_insurance_premium_amount` | `DECIMAL(18,2)` | R | S | Premium/cost |
| `pmi_considered_for_underwriting_flag` | `BOOLEAN` | D | O | Supports prudent underwriting |
| `pmi_excluded_from_reg_ltv_flag` | `BOOLEAN` | D | Curated | Should be true under proposed LTV rule |
| `pmi_excluded_from_risk_ltv_flag` | `BOOLEAN` | D | Curated | Same concept; normalize name |
| `credit_risk_mitigation_eligible_flag` | `BOOLEAN` | D | F/R | Final eligibility for CRM treatment |
| `guarantee_risk_weight_substitution_flag` | `BOOLEAN` | D | F/R | Downstream capital-engine decision |

### 8.10 Basel-specific derived fields and RWA outputs

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `regulatory_ltv_ratio` | `DECIMAL(9,6)` | D/H | Curated | `extension_of_credit_amount / regulatory_property_value_amount` |
| `regulatory_ltv_ratio_no_pmi` | `DECIMAL(9,4)` | D/H | Curated | Same LTV; explicit no-PMI naming |
| `regulatory_ltv_bucket_code` | `ENUM` | D/H | Curated | `<=50`, `50-60`, `60-80`, `80-90`, `90-100`, `>100`, `UNKNOWN` |
| `regulatory_ltv_band` | `ENUM` | D/H | Curated | Same concept; normalize name |
| `cash_flow_dependent_flag` | `BOOLEAN` | D/H | Curated | Required for risk-weight table selection |
| `cash_flow_dependency_basis_code` | `ENUM` | D | Curated | Principal residence, rental income, sale proceeds, refi proceeds, personal-income-only, unknown |
| `basel_qualifying_rre_flag` | `BOOLEAN` | D/H | Curated | Passes regulatory residential real estate criteria |
| `basel_nonqualifying_reason_code` | `STRING` | D | Curated | Junior lien, modified, missing valuation, non-prudent underwriting, ADC, HVCRE, etc. |
| `regulatory_property_value_available_flag` | `BOOLEAN` | D | Curated | LTV eligibility control |
| `extension_of_credit_available_flag` | `BOOLEAN` | D | Curated | LTV eligibility control |
| `first_lien_eligibility_flag` | `BOOLEAN` | D | Curated | Required for regulatory RRE |
| `owner_or_rented_property_flag` | `BOOLEAN` | D | Curated | Eligibility field |
| `not_modified_or_restructured_flag` | `BOOLEAN` | D | Curated | Eligibility field |
| `prudent_underwriting_eligibility_flag` | `BOOLEAN` | D | Curated | Eligibility field |
| `valuation_eligibility_flag` | `BOOLEAN` | D | Curated | Eligibility field |
| `ninety_plus_or_nonaccrual_override_flag` | `BOOLEAN` | D/H | Curated | Higher/fallback RW logic |
| `past_due_or_nonaccrual_override_flag` | `BOOLEAN` | D | Curated | Same concept; normalize name |
| `fha_va_twenty_percent_rw_flag` | `BOOLEAN` | D | Curated / F/R | Government-guaranteed treatment |
| `risk_weight_table_id` | `STRING` | P/D | Curated / F/R | Example: `ERBA_RRE_NOT_DEP`, `ERBA_RRE_DEP`, `OTHER_RE`, `MSA_250` |
| `base_credit_risk_weight_pct` | `DECIMAL(9,4)` | P | F/R | Rule lookup before overrides |
| `credit_risk_weight_percent` | `DECIMAL(7,4)` | P/D | F/R | Derived or validated by capital engine |
| `final_credit_risk_weight_pct` | `DECIMAL(9,4)` | D | Curated / F/R | Final rule outcome |
| `delinquency_override_risk_weight_percent` | `DECIMAL(7,4)` | D | F/R | Override for 90+/nonaccrual where applicable |
| `other_real_estate_override_flag` | `BOOLEAN` | D | Curated / F/R | 100% or 150% depending treatment |
| `other_re_override_risk_weight_percent` | `DECIMAL(7,4)` | D | F/R | 100% or 150% other-real-estate treatment |
| `government_guaranteed_portion_risk_weight_pct` | `DECIMAL(9,4)` | P | F/R | Government-guaranteed portion |
| `unguaranteed_portion_risk_weight_pct` | `DECIMAL(9,4)` | P | F/R | Residual risk weight |
| `gse_exposure_risk_weight_pct` | `DECIMAL(9,4)` | P | CM / F/R | GSE exposure treatment |
| `subordinated_exposure_flag` | `BOOLEAN` | D | CM | Drives elevated treatment |
| `msa_risk_weight_percent` | `DECIMAL(7,4)` | P | F/R | 250% under proposal |
| `msa_risk_weight_pct` | `DECIMAL(9,4)` | P | F/R | Same concept; normalize name |
| `fallback_risk_weight_percent` | `DECIMAL(7,4)` | D | F/R | Used when required data missing |
| `risk_weight_reason_code` | `STRING` | D | Curated / F/R | Explainable reason for assigned RW |
| `rwa_exposure_amount` | `DECIMAL(18,2)` | D | F/R | Exposure amount used for RWA |
| `credit_exposure_amount_for_rwa` | `DECIMAL(18,2)` | D | Curated / F/R | On-balance + CCF-adjusted off-balance |
| `credit_rwa_amount_preview` | `DECIMAL(18,2)` | D | Curated / F/R | Optional preview: `rwa_exposure_amount × risk_weight` |
| `credit_rwa_amount` | `DECIMAL(18,2)` | D | Curated / F/R | `credit_exposure_amount_for_rwa × final_credit_risk_weight_pct` |
| `rwa_currency_code` | `STRING` | R | F/R | Reporting currency |
| `rwa_fx_rate` | `DECIMAL(18,8)` | R | CM / F/R | FX conversion where needed |
| `securitization_framework_applicable_flag` | `BOOLEAN` | D | CM / F/R | True for retained MBS/RMBS/tranche positions |
| `market_risk_covered_position_flag` | `BOOLEAN` | D | CM / F/R | True for trading-book/covered positions |
| `cva_applicable_flag` | `BOOLEAN` | D | CM / F/R | True for relevant derivative exposures |
| `operational_risk_attribution_flag` | `BOOLEAN` | D | F/R | Links record to op-risk BI/op-loss attribution |
| `capital_component_code` | `ENUM` | D | F/R | Credit, securitization, market, CVA, operational, MSA |
| `derivation_version` | `STRING` | D | Curated | Versioned logic |
| `derivation_run_ts` | `TIMESTAMP` | D | Curated | Calculation timestamp |

### 8.11 Servicing, servicing-only, and MSA fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `servicing_portfolio_type_code` | `ENUM` | R | S | Owned serviced, serviced for others, subserviced, released, owned serviced by others |
| `servicing_status` | `ENUM` | R | S | Owned serviced, serviced for others, serviced by others, subserviced, sold servicing retained/released |
| `servicer_id` | `STRING` | R | S | Current servicer |
| `servicing_owner_entity_id` | `STRING` | R | S / F/R | Entity that owns servicing rights |
| `subservicer_id` | `STRING` | R | S | External/internal subservicer |
| `servicing_rights_owner_id` | `STRING` | R | S / CM | MSR owner |
| `investor_owner_type` | `ENUM` | R | S / CM | Bank portfolio, Fannie, Freddie, Ginnie, private investor |
| `investor_owner_id` | `STRING` | R | S / CM | Investor counterparty |
| `servicing_retained_flag` | `BOOLEAN` | R | S / CM | Loan sale with servicing retained |
| `servicing_released_flag` | `BOOLEAN` | R | S / CM | Servicing released |
| `servicing_transfer_date` | `DATE` | R | S | Transfer/release date |
| `servicing_fee_rate` | `DECIMAL(9,6)` | R | S / CM | Contractual servicing fee |
| `gross_servicing_fee_income_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Op-risk and revenue attribution |
| `net_servicing_fee_income_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Op-risk and revenue attribution |
| `servicing_fee_income_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Operational risk / BI attribution |
| `ancillary_fee_income_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Operational risk / BI attribution |
| `late_fee_income_amount` | `DECIMAL(18,2)` | R/H | S / F/R | Operational risk / BI attribution |
| `escrow_balance_amount` | `DECIMAL(18,2)` | R/H | S | Servicing exposure/control |
| `custodial_balance_amount` | `DECIMAL(18,2)` | R/H | S | Servicing control |
| `servicing_advance_pi_amount` | `DECIMAL(18,2)` | R/H | S | Possible exposure |
| `servicing_advance_tax_insurance_amount` | `DECIMAL(18,2)` | R/H | S | Possible exposure |
| `servicing_advance_corporate_amount` | `DECIMAL(18,2)` | R/H | S | Recoverable advance exposure |
| `claim_receivable_amount` | `DECIMAL(18,2)` | R/H | S | FHA/VA/GSE/private investor claim |
| `advance_recoverability_status` | `ENUM` | R | S | Performing, delinquent, impaired, charged off |
| `delinquent_serviced_upb_amount` | `DECIMAL(18,2)` | D/H | S | Servicing portfolio risk |
| `loans_serviced_for_others_flag` | `BOOLEAN` | D | S | No owned credit RWA unless related exposures |
| `serviced_for_others_flag` | `BOOLEAN` | D | S | Same concept; normalize name |
| `serviced_for_others_upb_amount` | `DECIMAL(18,2)` | R | S | MSA / servicing scale |
| `loans_serviced_by_others_flag` | `BOOLEAN` | D | S | Bank owns loan; servicer feed required |
| `serviced_by_others_flag` | `BOOLEAN` | D | S | Same concept; normalize name |
| `serviced_by_others_upb_amount` | `DECIMAL(18,2)` | R | S | Owned exposure with external servicing |
| `msa_recognized_flag` | `BOOLEAN` | R/D | S / CM / F/R | MSA balance exists |
| `msa_asset_flag` | `BOOLEAN` | D | S | Identifies MSA row |
| `msa_id` | `STRING` | R | S | Servicing asset key |
| `msa_carrying_value_amount` | `DECIMAL(18,2)` | R/H | S / CM / F/R | Capital input; 250% RW under proposal |
| `msa_fair_value_amount` | `DECIMAL(18,2)` | R/H | S / CM / F/R | Valuation control |
| `msa_valuation_date` | `DATE` | R/H | CM / F/R | Valuation timestamp |
| `msa_amortization_amount` | `DECIMAL(18,2)` | R/H | F/R | Accounting |
| `msa_impairment_reserve_amount` | `DECIMAL(18,2)` | R/H | F/R | Accounting/valuation |
| `msa_hedge_id` | `STRING` | R | CM | Links to MSR hedge |
| `msa_capital_treatment_code` | `ENUM` | D | F/R | `RISK_WEIGHT_250`, subject to final rule version |
| `msa_rwa_amount` | `DECIMAL(18,2)` | D | S / F/R | `msa_carrying_value_amount × 250%` |

### 8.12 Capital Markets, mortgage pipeline, sale, securitization, and hedge fields

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `held_for_sale_flag` | `BOOLEAN` | R | CM / S | Loan HFS designation |
| `held_for_investment_flag` | `BOOLEAN` | R | S | Banking-book loan |
| `trading_book_flag` | `BOOLEAN` | R | CM | Market risk scope |
| `market_risk_position_id` | `STRING` | R | CM | Market-risk system key |
| `loan_sale_status` | `ENUM` | R | CM / S | Unsold, sold, pooled, securitized, repurchased |
| `sale_date` | `DATE` | R | CM | Sale timing |
| `loan_sale_date` | `DATE` | R | CM | Sale date |
| `loan_sale_price_amount` | `DECIMAL(18,2)` | R | CM | Sale proceeds |
| `gain_loss_on_sale_amount` | `DECIMAL(18,2)` | R/D | CM / F/R | Op-risk BI / accounting input |
| `repurchase_obligation_flag` | `BOOLEAN` | R | CM / S | Contingent exposure |
| `repurchase_obligation_amount` | `DECIMAL(18,2)` | D | CM / S | Exposure amount |
| `recourse_obligation_flag` | `BOOLEAN` | R | CM | Credit enhancement / securitization |
| `recourse_obligation_amount` | `DECIMAL(18,2)` | D | CM | Contingent exposure |
| `representation_warranty_exposure_flag` | `BOOLEAN` | R | CM | Contingent repurchase/indemnification |
| `interest_rate_lock_commitment_flag` | `BOOLEAN` | R | CM | IRLC indicator |
| `irlc_id` | `STRING` | R | CM | IRLC id |
| `lock_date` | `DATE` | R | CM | Lock start |
| `lock_expiration_date` | `DATE` | R | CM | Lock expiry |
| `lock_amount` | `DECIMAL(18,2)` | R | CM | Committed amount |
| `locked_interest_rate` | `DECIMAL(9,6)` | R | CM | Locked rate |
| `expected_close_date` | `DATE` | R | O / CM | Pipeline forecast |
| `fallout_probability` | `DECIMAL(9,6)` | R/D | CM | Pipeline valuation/market risk |
| `best_efforts_or_mandatory_code` | `ENUM` | R | CM | Sale commitment type |
| `forward_sale_commitment_id` | `STRING` | R | CM | Forward sale/TBA commitment |
| `tba_forward_flag` | `BOOLEAN` | R | CM | TBA pipeline hedge |
| `hedge_instrument_id` | `STRING` | R | CM | Hedge link |
| `hedge_type_code` | `ENUM` | R | CM | TBA, swap, futures, option, Treasury, other |
| `hedge_notional_amount` | `DECIMAL(18,2)` | R | CM | Hedge exposure |
| `hedge_relationship_id` | `STRING` | R | CM | Hedge accounting/economic hedge |
| `derivative_contract_id` | `STRING` | R | CM | Hedge/OTC derivative ID |
| `derivative_counterparty_id` | `STRING` | R | CM | CVA/counterparty linkage |
| `counterparty_id` | `STRING` | R | CM | Derivative/SFT counterparty |
| `netting_set_id` | `STRING` | R | CM | CCR/CVA input |
| `collateral_agreement_id` | `STRING` | R | CM | CSA/collateral linkage |
| `cva_covered_position_flag` | `BOOLEAN` | D | CM | CVA scope |
| `repo_sft_flag` | `BOOLEAN` | R | CM | Repo-style transaction indicator |
| `posted_collateral_amount` | `DECIMAL(18,2)` | R | CM | CCR/SFT input |
| `received_collateral_amount` | `DECIMAL(18,2)` | R | CM | CCR/SFT input |
| `hfs_transfer_date` | `DATE` | R | CM / F/R | Date moved to held-for-sale |
| `hfs_carrying_amount` | `DECIMAL(18,2)` | R/H | CM / F/R | HFS amount |
| `securitization_id` | `STRING` | R | CM | Securitization deal id |
| `pool_id` | `STRING` | R | CM | Pool identifier |
| `securitization_accounting_treatment_code` | `ENUM` | R | CM / F/R | Sale, secured borrowing, consolidation, retained interest |
| `security_cusip` | `STRING` | R | CM | Security identifier |
| `rmbs_cusip` | `STRING` | R | CM | Security identifier |
| `issuer_type` | `ENUM` | R | CM | Ginnie, Fannie, Freddie, private-label, trust |
| `guarantor_type` | `ENUM` | R | CM | U.S. government, GSE, private, none |
| `agency_or_private_label_mbs_code` | `ENUM` | R | CM | Agency, GSE, Ginnie, private-label |
| `securitization_exposure_flag` | `BOOLEAN` | D | CM | Identifies securitization treatment |
| `securitization_role` | `ENUM` | R | CM | Originator, sponsor, investor, servicer |
| `securitization_type` | `ENUM` | R | CM | Agency MBS, non-agency RMBS, CMO, retained tranche |
| `rmbs_prime_subprime_class` | `ENUM` | D | CM / O | Prime, mid-prime, subprime; uses QRM/HPML/high-cost flags |
| `underlying_pool_upb_amount` | `DECIMAL(18,2)` | R/H | CM | Pool exposure |
| `underlying_pool_loan_count` | `INTEGER` | R | CM | Pool data |
| `underlying_pool_qrm_pct` | `DECIMAL(9,4)` | D | CM / O | Prime RMBS support |
| `underlying_pool_hpml_pct` | `DECIMAL(9,4)` | D | CM / O | Subprime RMBS support |
| `underlying_pool_high_cost_pct` | `DECIMAL(9,4)` | D | CM / O | Subprime RMBS support |
| `pool_weighted_avg_ltv_ratio` | `DECIMAL(9,6)` | D | CM | Pool analytics |
| `pool_delinquency_metrics_json` | `JSON` | R/D/H | CM | Pool performance metrics |
| `security_tranche_id` | `STRING` | R | CM | Tranche id |
| `tranche_id` | `STRING` | R | CM | Tranche key |
| `tranche_seniority` | `ENUM` | R | CM | Senior, mezzanine, subordinate, residual |
| `retained_tranche_flag` | `BOOLEAN` | R | CM | Capital exposure indicator |
| `attachment_point_percent` | `DECIMAL(9,6)` | R/D | CM / F/R | Securitization RWA input |
| `attachment_point_pct` | `DECIMAL(9,4)` | R/D | CM / F/R | Same concept; normalize name |
| `detachment_point_percent` | `DECIMAL(9,6)` | R/D | CM / F/R | Securitization RWA input |
| `detachment_point_pct` | `DECIMAL(9,4)` | R/D | CM / F/R | Same concept; normalize name |
| `tranche_maturity_date` | `DATE` | R | CM | Market/securitization input |
| `credit_enhancement_type` | `ENUM` | R | CM | Overcollateralization, reserve, subordination, guarantee |
| `ceio_flag` | `BOOLEAN` | R | CM | Credit-enhancing interest-only strip |
| `ceio_carrying_value_amount` | `DECIMAL(18,2)` | R | CM | Capital treatment |
| `fair_value_level_code` | `ENUM` | R | CM / F/R | Level 1/2/3 |
| `price_source_code` | `STRING` | R | CM | Vendor/model/manual |
| `market_value_amount` | `DECIMAL(18,2)` | R | CM | Fair value |
| `notional_amount` | `DECIMAL(18,2)` | R | CM | Derivative/TBA/security notional |
| `pv01_amount` | `DECIMAL(18,6)` | R/D | CM | Interest-rate sensitivity |
| `duration` | `DECIMAL(18,6)` | R/D | CM | Market-risk input |
| `convexity` | `DECIMAL(18,6)` | R/D | CM | Market-risk input |
| `delta_sensitivity_amount` | `DECIMAL(18,2)` | R | CM | Market risk standardized input |
| `vega_sensitivity_amount` | `DECIMAL(18,2)` | R | CM | Market risk standardized input |
| `curvature_sensitivity_amount` | `DECIMAL(18,2)` | R | CM | Market risk standardized input |
| `default_risk_exposure_amount` | `DECIMAL(18,2)` | D | CM | Market risk default risk input |
| `mark_to_market_gain_loss_amount` | `DECIMAL(18,2)` | R/H | CM / F/R | P&L and market-risk attribution |

### 8.13 Operational-risk and financial-attribution fields

These fields are not naturally loan-level. They should appear as period-level rows using `exposure_component_type = operational_risk_business_indicator_component` or join through `line_of_business_code`, `product_code`, `cost_center_id`, and `reporting_period_id`.

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `op_financial_period_start_date` | `DATE` | R | F/R | Period start |
| `op_financial_period_end_date` | `DATE` | R | F/R | Period end |
| `bi_reporting_period_id` | `STRING` | R | S / CM / F/R | Quarter or four-quarter window |
| `home_lending_business_activity_code` | `STRING` | R | O / S / CM | Mortgage origination, servicing, capital markets, etc. |
| `business_indicator_component_code` | `ENUM` | D | F/R | Interest/lease/dividend, noninterest, operational loss |
| `interest_income_amount` | `DECIMAL(18,2)` | R/H | F/R / S / CM | BI interest component |
| `interest_expense_amount` | `DECIMAL(18,2)` | R/H | F/R | BI input |
| `allocated_interest_expense_amount` | `DECIMAL(18,2)` | D | F/R | Funds transfer / FTP allocation |
| `net_interest_income_amount` | `DECIMAL(18,2)` | D | F/R | Interest income minus allocated interest expense |
| `interest_earning_assets_amount` | `DECIMAL(18,2)` | R/H | F/R | BI input; 12-quarter average |
| `interest_earning_assets_qe_amount` | `DECIMAL(18,2)` | R | F/R | Quarter-end amount for 12-quarter average |
| `dividend_income_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | BI input if applicable |
| `noninterest_income_amount` | `DECIMAL(18,2)` | R/H | F/R / S / CM | Origination fees, servicing fees, sale gains, trading-related income |
| `mortgage_origination_fee_income_amount` | `DECIMAL(18,2)` | R/H | F/R / O | Mortgage fee attribution |
| `origination_fee_income_amount` | `DECIMAL(18,2)` | R/H | O / F/R | Same concept; normalize name |
| `gain_on_sale_income_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Mortgage sale revenue |
| `gain_loss_on_hfs_sale_amount` | `DECIMAL(18,2)` | R | CM / F/R | BI / noninterest income |
| `servicing_fee_income_amount_bi` | `DECIMAL(18,2)` | R | S / F/R | BI attribution |
| `securitization_income_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Mortgage securitization revenue |
| `trading_revenue_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Mortgage capital-markets revenue |
| `realized_htm_gain_loss_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | BI input |
| `realized_afs_gain_loss_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | BI input |
| `realized_gain_loss_htm_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Same concept; normalize name |
| `realized_gain_loss_afs_amount` | `DECIMAL(18,2)` | R/H | F/R / CM | Same concept; normalize name |
| `noninterest_expense_for_bi_amount` | `DECIMAL(18,2)` | R/H | F/R | BI input |
| `excluded_nonfinancial_service_expense_amount` | `DECIMAL(18,2)` | R/H | F/R | BI exclusion control |
| `operational_loss_amount` | `DECIMAL(18,2)` | R/H | F/R | BI/op-loss input |
| `op_loss_event_id` | `STRING` | R | F/R | Event id |
| `operational_loss_event_id` | `STRING` | R | F/R | Same concept; normalize name |
| `gross_op_loss_amount` | `DECIMAL(18,2)` | R/H | F/R | Required for loss-event threshold and reporting |
| `op_loss_recovery_amount` | `DECIMAL(18,2)` | R/H | F/R | Recovery amount |
| `net_op_loss_amount` | `DECIMAL(18,2)` | D | F/R | Gross loss minus recoveries |
| `op_loss_occurrence_date` | `DATE` | R | F/R | Required event date |
| `op_loss_discovery_date` | `DATE` | R | F/R | Required event date |
| `op_loss_accounting_date` | `DATE` | R | F/R | P&L recognition date |
| `op_loss_event_type_category` | `ENUM` | R | F/R | One of seven operational-loss event categories |
| `operational_loss_event_type` | `ENUM` | R | F/R | Fraud, execution/process, legal, vendor, systems, etc. |
| `op_loss_driver_description` | `STRING` | R | F/R | Root cause / driver |
| `legal_loss_amount` | `DECIMAL(18,2)` | R | F/R | Operational loss subtype |
| `mortgage_servicing_abuse_loss_flag` | `BOOLEAN` | R | S / F/R | Home Lending-specific operational loss marker |
| `acquired_entity_flag` | `BOOLEAN` | R | F/R | Required for acquired/merged entity history |
| `acquired_entity_lookback_years` | `INTEGER` | D | F/R | Ten-year op-loss collection requirement where applicable |
| `three_year_average_basis_id` | `STRING` | D | F/R | Links to 3-year rolling BI calculation |
| `business_indicator_3yr_average_key` | `STRING` | D | F/R | Rolling average lineage |
| `op_rwa_allocation_method` | `ENUM` | D | F/R | Net interest income, interest-earning assets, noninterest income proxy |
| `allocated_operational_rwa_amount` | `DECIMAL(18,2)` | D | F/R | Home Lending contribution estimate |

### 8.14 Data quality, reconciliation, controls, and auditability

| Column | Type | R/D/P/H | Likely source product | Requirement / derivation |
|---|---:|---:|---|---|
| `referential_integrity_status` | `ENUM` | D | Curated | Validates joins across loan, borrower, collateral, servicing, CM, GL |
| `dq_rule_set_version` | `STRING` | R | Curated | Versioned DQ rules |
| `dq_critical_missing_flag` | `BOOLEAN` | D | Curated | Any required Basel field missing |
| `dq_missing_lien_flag` | `BOOLEAN` | D | Curated | Lien position absent |
| `dq_missing_property_value_flag` | `BOOLEAN` | D | Curated | Cannot calculate LTV |
| `dq_missing_undrawn_commitment_flag` | `BOOLEAN` | D | Curated | HELOC/commitment incomplete |
| `dq_ltv_calc_exception_flag` | `BOOLEAN` | D | Curated | Invalid numerator/denominator |
| `dq_lien_grouping_exception_flag` | `BOOLEAN` | D | Curated | Potential first/junior mismatch |
| `dq_cash_flow_dependency_exception_flag` | `BOOLEAN` | D | Curated | Occupancy/repayment source conflict |
| `dq_valuation_stale_exception_flag` | `BOOLEAN` | D | Curated | Valuation not supportable |
| `dq_servicing_investor_mismatch_flag` | `BOOLEAN` | D | Curated | Servicing and Capital Markets disagree |
| `dq_book_classification_exception_flag` | `BOOLEAN` | D | Curated | HFI/HFS/trading conflict |
| `ltv_derivation_status` | `ENUM` | D | Curated | Pass, fail, missing balance, missing property value, invalid denominator |
| `cash_flow_dependency_derivation_status` | `ENUM` | D | Curated | Pass, fail, unknown underwriting source |
| `valuation_compliance_status` | `ENUM` | D | Curated | Appraisal/evaluation rules passed or failed |
| `lien_position_validation_status` | `ENUM` | D | Curated | Lien stack validated, conflict, missing senior lien data |
| `ownership_servicing_reconciliation_status` | `ENUM` | D | Curated | Owned/serviced status reconciled to investor and GL |
| `balance_recon_to_gl_status` | `ENUM` | D | Curated / F/R | UPB/carrying amount reconciled |
| `portfolio_recon_to_servicing_status` | `ENUM` | D | Curated / S | Servicing population reconciled |
| `capital_engine_feed_status` | `ENUM` | D | Curated / F/R | Ready, blocked, suppressed, fed |
| `upstream_reconciliation_status` | `ENUM` | D | Curated | GL/reg-report tie-out |
| `exception_flag` | `BOOLEAN` | D | Curated | Any Basel-critical DQ exception |
| `exception_reason_code` | `STRING` | D | Curated | Missing LTV, missing property value, missing lien, stale servicing feed, etc. |
| `exception_owner` | `STRING` | R/D | Curated | Owning team |
| `exception_open_date` | `DATE` | R/D | Curated | Exception lifecycle |
| `exception_resolved_date` | `DATE` | R/D | Curated | Exception lifecycle |
| `manual_override_flag` | `BOOLEAN` | R/D | Curated / F/R | Manual Basel treatment override |
| `manual_override_reason` | `STRING` | R | Curated / F/R | Required for audit |
| `override_reason_code` | `ENUM` | R | Curated / F/R | Reason for override |
| `override_approver_id` | `STRING` | R | Curated / F/R | Approval lineage |
| `override_timestamp` | `TIMESTAMP` | R | Curated / F/R | Approval timestamp |
| `calculation_run_id` | `STRING` | D | Curated / F/R | Batch/calculation lineage |
| `audit_comment` | `STRING` | R | Curated / F/R | Supporting narrative |

---

## 9. Required derivations

### 9.1 Regulatory property value

```text
For purchase transaction:
  regulatory_property_value_amount = min(acquisition_cost_amount, origination_market_value_amount)

For non-purchase transaction:
  regulatory_property_value_amount = value_at_origination_amount

Allowed exceptions:
  - supervisor-required downward revision
  - extraordinary permanent value reduction
  - value-increasing modification supported by valid valuation
```

Primary source products:

```text
Originations -> purchase price, acquisition cost, original appraisal/evaluation, valuation date, valuation method
Servicing    -> current modification, property impairment, disaster, collateral updates
Finance/Risk -> supervisor-directed value adjustment, final policy treatment
```

### 9.2 Extension of credit for LTV

```text
extension_of_credit_for_ltv_amount =
    current_amortized_balance
  + undrawn_committed_amount
```

Notes:

- Use current amortized balance, not original balance.
- Include HELOC undrawn commitments.
- Do not reduce for allowance / ACL.
- Do not reduce for PMI.
- This is not necessarily the same as CCF-adjusted RWA exposure.

### 9.3 Regulatory LTV

```text
regulatory_ltv_ratio_no_pmi =
  extension_of_credit_for_ltv_amount / regulatory_property_value_amount
```

Required guards:

```text
if regulatory_property_value_amount is null or <= 0:
    ltv_derivation_status = FAIL_MISSING_OR_INVALID_DENOMINATOR
    regulatory_ltv_band = UNKNOWN

if extension_of_credit_for_ltv_amount is null:
    ltv_derivation_status = FAIL_MISSING_NUMERATOR
    regulatory_ltv_band = UNKNOWN
```

### 9.4 LTV band assignment

```text
if LTV <= 0.50:              <=50
if 0.50 < LTV <= 0.60:       50-60
if 0.60 < LTV <= 0.80:       60-80
if 0.80 < LTV <= 0.90:       80-90
if 0.90 < LTV <= 1.00:       90-100
if LTV > 1.00:               >100
else:                        UNKNOWN
```

### 9.5 Cash-flow dependency

```text
cash_flow_dependent_flag = false
  if principal_residence_flag = true

cash_flow_dependent_flag = true
  if principal_residence_flag = false
 and (
      rental_income_used_flag = true
   or lease_income_used_flag = true
   or sale_proceeds_used_for_repayment_flag = true
   or refinance_proceeds_used_for_repayment_flag = true
 )

cash_flow_dependent_flag = false
  if principal_residence_flag = false
 and personal_income_only_underwriting_flag = true

cash_flow_dependent_flag = unknown
  if underwriting source-of-repayment data is missing or contradictory
```

### 9.6 Regulatory residential real estate eligibility

```text
basel_qualifying_rre_flag =
    residential_mortgage_exposure_flag
and first_lien_eligibility_flag
and not adc_exposure_flag
and not pre_sold_construction_flag
and not statutory_multifamily_flag
and not hvcre_exposure_flag
and owner_or_rented_property_flag
and prudent_underwriting_eligibility_flag
and valuation_eligibility_flag
and not modification_flag
and not restructured_flag
```

Failing condition should populate:

```text
basel_nonqualifying_reason_code
risk_weight_reason_code
exception_reason_code, when driven by missing data
```

Possible `basel_nonqualifying_reason_code` values:

```text
NOT_RESIDENTIAL_MORTGAGE
NOT_FIRST_LIEN
JUNIOR_LIEN_EXTERNAL_FIRST
INTERVENING_LIEN_PRESENT
ADC_EXPOSURE
PRE_SOLD_CONSTRUCTION
STATUTORY_MULTIFAMILY
HVCRE
PROPERTY_NOT_OWNER_OCCUPIED_OR_RENTED
NON_PRUDENT_UNDERWRITING
MISSING_ATR_EVIDENCE
INVALID_VALUATION
MISSING_PROPERTY_VALUE
MODIFIED_OR_RESTRUCTURED
NINETY_PLUS_OR_NONACCRUAL
MISSING_LIEN_POSITION
MISSING_CASH_FLOW_DEPENDENCY_DATA
```

### 9.7 Combined lien treatment

```text
combined_lien_treatment_required_flag =
    bank_holds_first_lien_flag = true
and bank_holds_junior_lien_flag = true
and intervening_lien_flag = false
and collateral_group_id is not null
```

```text
combined_lien_exposure_amount =
  sum(current_amortized_balance + undrawn_committed_amount)
  for all bank-held liens in same lien_group_id
```

### 9.8 Off-balance exposure

```text
credit_conversion_factor_pct =
  0.10 if unconditionally_cancelable_flag = true
  0.40 if commitment_legally_binding_flag = true and not unconditionally cancelable
  rule-table value otherwise

off_balance_exposure_amount =
  undrawn_commitment_amount × credit_conversion_factor_pct
```

### 9.9 Risk-weight table selection

```text
if msa_recognized_flag:
    risk_weight_table_id = "MSA_250"

else if government_guarantee_flag and government_guarantee_type in ("FHA", "VA", "USDA", "RHS", "U.S._GOVERNMENT"):
    risk_weight_table_id = "US_GOV_GUARANTEE"

else if gse_counterparty in ("FANNIE_MAE", "FREDDIE_MAC") and not subordinated_exposure_flag:
    risk_weight_table_id = "GSE_NON_SUBORDINATED"

else if basel_qualifying_rre_flag and cash_flow_dependent_flag = false:
    risk_weight_table_id = "ERBA_RRE_NOT_DEPENDENT"

else if basel_qualifying_rre_flag and cash_flow_dependent_flag = true:
    risk_weight_table_id = "ERBA_RRE_DEPENDENT"

else if other_real_estate_exposure_flag
    and residential_mortgage_exposure_flag
    and cash_flow_dependent_flag = false:
    risk_weight_table_id = "OTHER_RE_RESIDENTIAL_NOT_DEPENDENT_100"

else if other_real_estate_exposure_flag:
    risk_weight_table_id = "OTHER_RE_150"

else if securitization_exposure_flag:
    risk_weight_table_id = "SECURITIZATION_FRAMEWORK"

else if market_risk_covered_position_flag:
    risk_weight_table_id = "MARKET_RISK_FRAMEWORK"

else if cva_applicable_flag:
    risk_weight_table_id = "CVA_FRAMEWORK"

else:
    risk_weight_table_id = "CAPITAL_ENGINE_REQUIRED"
```

### 9.10 Credit RWA

```text
credit_exposure_amount_for_rwa =
    on_balance_exposure_amount
  + off_balance_exposure_amount
  + other applicable exposure add-ons

credit_rwa_amount =
  credit_exposure_amount_for_rwa × final_credit_risk_weight_pct
```

### 9.11 MSA RWA

```text
msa_rwa_amount = msa_carrying_value_amount × 2.50
```

Design note: The proposal removes the threshold-based capital deduction for mortgage servicing assets and instead risk-weights MSAs at 250%. Keep this as parameterized rule logic because the rule is not final.

### 9.12 RMBS prime / mid-prime / subprime classification support

```text
rmbs_prime_subprime_class =
  PRIME      if underlying pool primarily QRM / qualifying prime attributes
  SUBPRIME   if underlying pool primarily HPML / high-cost / subprime attributes
  MID_PRIME  otherwise
```

Required supporting inputs:

```text
qualified_residential_mortgage_flag
higher_priced_mortgage_loan_flag
high_cost_mortgage_flag
underlying_pool_qrm_pct
underlying_pool_hpml_pct
underlying_pool_high_cost_pct
pool loan count / UPB / composition
```

### 9.13 Operational-risk allocation

The enterprise operational RWA engine owns final calculation. Home Lending supports attribution.

```text
allocated_operational_rwa_amount =
  enterprise_operational_rwa_amount × Home_Lending_BI_contribution_ratio
```

Possible attribution bases:

```text
interest income
net interest income
interest-earning assets
noninterest income
servicing income
gain-on-sale income
trading / mortgage banking revenue
operational loss amount
cost center / profit center allocation
```

---

## 10. Source-system ownership map

| Data category | Originations | Servicing | Capital Markets | Notes |
|---|---|---|---|---|
| Application, borrower, underwriting | Primary | Secondary | No | Originations owns underwriting facts; Servicing may preserve only subset |
| ATR, income, DTI, credit score | Primary | Updates only | No | Critical for prudent underwriting and cash-flow dependency |
| Product, purpose, channel | Primary | Secondary | Secondary | CM owns sale strategy once locked/sold |
| Product terms at origination | Primary | Current terms | No | Need original and current values |
| Property, appraisal, purchase price, valuation | Primary | Current/revised values | No | Basel LTV needs origination valuation lineage |
| Lien at origination | Primary | Current lien / releases / modifications | No | Reconcile title/origination with current servicing/subordination |
| Current UPB, amortized balance, delinquency, nonaccrual | No | Primary | Secondary for HFS/trading | Servicing is source for UPB, DPD, nonaccrual, modification |
| HELOC line and undrawn amount | Origination terms | Primary current state | No | Current commitment availability belongs in Servicing |
| Modifications, restructurings, HAMP exception | No | Primary | No | Critical Basel eligibility field |
| Serviced-for-others / serviced-by-others status | No | Primary | Secondary | Needs reconciliation across investor, servicing, sale data |
| MSA carrying value / fair value | No | Primary, often valuation feed | Secondary | Servicing owns portfolio; CM/Finance often owns valuation |
| Servicing advances, escrow, claims | No | Primary | No | Exposure and operational risk relevance |
| Loan sale, HFS, pooling, securitization | No | Secondary | Primary | CM owns sale/pool/securitization state |
| RMBS/MBS/CUSIP/tranche/pool | No | Loan-level supporting data | Primary | CM owns security/tranche/deal data |
| Repurchase, recourse, reps/warrants | Secondary | Secondary | Primary | Legal/Finance may own final exposure |
| TBA, swaps, options, MSR hedges | No | No | Primary | Required for market/CVA where relevant |
| Market value, sensitivities, notional, counterparty | No | No | Primary | CM owns market-risk inputs |
| Operational income/loss attribution | Origination fees | Servicing fees/losses | Sale gains, trading/securities income | Final data usually Finance/Risk |
| Op-loss events | Supporting | Supporting | Supporting | Final capture usually Operational Risk; Home Lending must provide product/process mapping |

---

## 11. Minimum viable curated view vs target state

### 11.1 MVP — required for Basel credit RWA on Home Lending

The minimum viable curated view must include:

```text
as_of_date
legal_entity_id
booking_entity_id
loan_id
facility_id
commitment_id
record_type
exposure_id
exposure_component_type
ownership_status
servicing_relationship_code
product_family
home_lending_exposure_type
loan_product_type
loan_purpose
accounting_portfolio
lien_position
first_lien_flag
junior_lien_flag
bank_holds_first_lien_flag
bank_holds_junior_lien_flag
intervening_lien_flag
combined_lien_treatment_required_flag
current_amortized_balance
current_upb_amount
undrawn_committed_amount
extension_of_credit_for_ltv_amount
regulatory_property_value_amount
regulatory_ltv_ratio_no_pmi
regulatory_ltv_band
principal_residence_flag
occupancy_type
rental_income_used_flag
lease_income_used_flag
sale_proceeds_used_for_repayment_flag
refinance_proceeds_used_for_repayment_flag
personal_income_only_underwriting_flag
cash_flow_dependent_flag
prudent_underwriting_flag
valuation_eligibility_flag
ability_to_repay_flag
modification_flag
restructured_flag
days_past_due
nonaccrual_flag
ninety_plus_or_nonaccrual_flag
government_guarantee_flag
government_guarantee_type
guaranteed_amount
unguaranteed_amount
pmi_flag
pmi_excluded_from_reg_ltv_flag
residential_mortgage_exposure_flag
regulatory_residential_re_exposure_flag
other_real_estate_exposure_flag
basel_exposure_class
risk_weight_table_id
final_credit_risk_weight_pct
credit_exposure_amount_for_rwa
credit_rwa_amount
risk_weight_reason_code
data_quality_status
exception_reason_code
basel_rule_version
calculation_parameter_set_id
```

### 11.2 Target state — full Home Lending Basel curated view

Add:

```text
MSA fields
servicing-only population
servicing advances
claims receivable
rep/warranty and recourse exposures
HFS/trading loan data
IRLC/pipeline data
forward-sale commitments
TBA positions
MBS/RMBS positions
retained securitization tranches
attachment/detachment/seniority fields
market-risk sensitivities
hedge/derivative data
CVA/counterparty/netting/collateral fields
operational-risk financial attribution
operational-loss event attribution
full GL reconciliation
full DQ/audit controls
manual override controls
rule parameter/version lineage
```

---

## 12. Non-negotiable implementation controls

| Rule | Failure impact |
|---|---|
| `loan_id`, `as_of_date`, `legal_entity_id`, `record_type`, and ownership status must be non-null | Cannot determine exposure population |
| Owned vs serviced-only must reconcile to GL/investor data | Risk of double counting or missing credit exposure |
| Bank-owned loans serviced by others must have servicer feed for balance, delinquency, nonaccrual, modification, lien, and collateral updates | Under-controlled RWA |
| Serviced-for-others loans must not be treated as owned credit exposure | Overstated RWA |
| HELOC `undrawn_committed_amount` must be populated | LTV and exposure amount understated |
| Do not conflate exposure amount for RWA with extension of credit for LTV | LTV includes notional undrawn commitment; RWA uses CCF-adjusted exposure |
| Regulatory property value must be traceable to origination valuation rules | Cannot assign low LTV-based RW with confidence |
| PMI must not reduce regulatory LTV | Wrong lower risk weight |
| Cash-flow dependency must use underwriting source-of-repayment data, not just current occupancy | Wrong risk-weight table |
| Junior lien must identify whether bank also holds first lien and whether an intervening lien exists | Wrong regulatory residential vs other-real-estate classification |
| Modification/restructure and 90+/nonaccrual must be current as of reporting date | Wrong override/fallback treatment |
| MSA balances must reconcile to Finance valuation and GL | Capital numerator/RWA error |
| HFS/trading/pipeline positions must route to Capital Markets, not loan-only credit RWA | Wrong capital component |
| Securitization exposures must include pool/tranche/seniority/attachment/detachment data | Cannot calculate securitization RWA |
| Derivative hedges must include counterparty/netting/collateral fields | Cannot support CCR/CVA/market-risk treatment |
| Operational-risk rows must be period-level, not forced into loan grain | Incorrect BI attribution and impossible reconciliation |
| All Basel-critical derivations need versioned logic and reason codes | Audit failure |

---

## 13. Data quality rule set

Critical DQ checks:

```text
DQ001  Required key fields populated
DQ002  Legal entity valid and in consolidation scope
DQ003  Ownership status reconciles to investor/accounting records
DQ004  Servicing status reconciles to investor and sale records
DQ005  HFI/HFS/trading/MSA accounting classification populated
DQ006  Loan product type maps to controlled taxonomy
DQ007  Lien position populated and valid
DQ008  First/junior lien grouping complete when same collateral exists
DQ009  External senior lien amount populated for bank-held junior liens when known
DQ010  Intervening lien status known for bank-held first+junior lien stacks
DQ011  Current amortized balance populated for owned exposures
DQ012  HELOC undrawn amount populated for open-end commitments
DQ013  Commitment cancellability populated for unused commitments
DQ014  Origination property value populated
DQ015  Purchase price/acquisition cost populated for purchase transactions
DQ016  Valuation method and valuation date populated
DQ017  Regulatory property value derivation successful
DQ018  LTV denominator greater than zero
DQ019  LTV band assigned or fallback reason populated
DQ020  PMI excluded from regulatory LTV calculation
DQ021  Occupancy populated
DQ022  Principal residence flag derivable
DQ023  Repayment source populated for non-principal residences
DQ024  Cash-flow dependency derivation successful
DQ025  Prudent underwriting evidence present
DQ026  ATR evidence present or exemption reason present
DQ027  Modification/restructured status current
DQ028  Days past due current as of reporting date
DQ029  Nonaccrual status current as of reporting date
DQ030  Government guarantee type and coverage populated when guarantee flag true
DQ031  Guaranteed and unguaranteed portions sum to exposure amount
DQ032  Serviced-for-others not included as owned credit exposure
DQ033  Bank-owned serviced-by-others feed current
DQ034  MSA carrying value reconciles to GL/Finance
DQ035  HFS/trading exposures route to Capital Markets treatment
DQ036  Securitization positions include CUSIP/pool/tranche/seniority
DQ037  Retained interests and recourse obligations identified
DQ038  Derivative hedge positions include counterparty/netting/collateral
DQ039  Operational-risk financial rows tie to cost center / profit center
DQ040  All manual overrides approved and timestamped
```

Fallback behavior:

```text
If Basel-critical data is missing:
  - do not silently assign favorable treatment
  - populate exception_reason_code
  - route to fallback risk weight / capital engine review
  - preserve all lineage and source data for remediation
```

---

## 14. Practical engineering notes

### 14.1 Do not build this as a physical mega-table

A single consumption view is useful, but a physical mega-table will be brittle because the data has mixed grain.

Better pattern:

```text
Conformed facts/dimensions -> Basel derivation layer -> home_lending_basel_curated_vw
```

The view should expose one interface for consumers while preserving correct grain behind it.

### 14.2 Use canonical IDs and cross-domain lineage

Minimum join keys:

```text
loan_id
facility_id
commitment_id
borrower_id_token
collateral_property_id
lien_group_id
servicing_loan_id
investor_loan_id
msa_asset_id
security_position_id
securitization_pool_id
instrument_id
gl_account_id
cost_center_id
legal_entity_id
as_of_date
```

### 14.3 Keep derivation logic parameterized

Because the U.S. rule is still proposed:

```text
risk weights
CCFs
eligibility criteria
MSA treatment
GSE/government treatment
market-risk scope
operational-risk formulas
```

must be stored in parameter/rule tables, not hardcoded in SQL.

### 14.4 Separate source-of-truth fields from preview calculations

Home Lending can provide preview RWA fields for validation, but final RWA should be calculated or validated by the enterprise capital engine.

Recommended separation:

```text
Source fields       -> raw mastered attributes
Derived fields      -> Home Lending Basel classification and explainability
Preview RWA fields  -> useful validation/calculation preview
Final RWA fields    -> Finance/Risk/capital-engine approved outputs
```

---

## 15. Final requirement framing

The Home Lending final curated view must support:

1. Identification of every Home Lending exposure or Basel-relevant position.
2. Classification into the correct Basel exposure class.
3. Calculation of regulatory LTV without PMI reduction.
4. Differentiation of cash-flow-dependent vs non-dependent residential mortgage exposures.
5. First-lien, junior-lien, combined-lien, and intervening-lien logic.
6. HELOC drawn and undrawn commitment treatment.
7. Delinquency, nonaccrual, default, modification, and restructure overrides.
8. Government guarantee, GSE, PMI, and credit-risk mitigation data.
9. MSA identification, carrying value, valuation, and 250% proposed risk-weight treatment.
10. Servicing-only, serviced-for-others, serviced-by-others, advances, claims, and MSA separation.
11. Mortgage Capital Markets HFS, trading, pipeline, IRLC, forward sale, TBA, derivative, hedge, and fair-value positions.
12. RMBS/MBS/securitization retained-interest treatment, including tranche, pool, seniority, attachment, and detachment data.
13. Operational-risk business indicator and loss-event attribution for mortgage origination, servicing, and capital markets.
14. Data quality controls, GL reconciliation, auditability, and versioned rule derivations.
15. A single consumption-ready semantic view backed by governed, grain-correct components.

---

## 16. Compact schema index by category

```text
A. Keys, scope, lineage, and reporting
B. Product, exposure, and accounting classification
C. Contract, rate, amortization, and lifecycle
D. Exposure amount, balance, and commitment
E. Borrower, occupancy, and underwriting
F. Property, collateral, and valuation
G. Lien stack and collateral priority
H. Delinquency, default, nonaccrual, and modification
I. Guarantees, insurance, and credit-risk mitigation
J. Basel-specific derived fields and RWA outputs
K. Servicing, servicing-only, and MSA
L. Capital Markets, pipeline, securitization, and hedging
M. Operational-risk and financial attribution
N. Data quality, reconciliation, controls, and auditability
```

