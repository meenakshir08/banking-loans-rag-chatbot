"""Hardcoded 3-page Banking / Loans policy document and suggested questions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentPage:
    """Represents a single page of the hardcoded banking loans guide."""

    page_number: int
    title: str
    content: str


DOCUMENT_TITLE = "Meridian Bank — Consumer & Retail Loans Policy and Product Guide"
DOCUMENT_SOURCE = "Meridian_Bank_Loans_Guide_2026.pdf"
DOCUMENT_VERSION = "2026.1 (Effective January 15, 2026)"

DOCUMENT_PAGES: list[DocumentPage] = [
    DocumentPage(
        page_number=1,
        title="Personal Loans, Auto Loans & Eligibility Criteria",
        content="""MERIDIAN BANK — CONSUMER & RETAIL LOANS POLICY AND PRODUCT GUIDE (2026 EDITION)
PAGE 1 OF 3: PERSONAL LOANS, AUTO LOANS & ELIGIBILITY CRITERIA

1.1 Unsecured Personal Loans
Meridian Bank offers fixed-rate, unsecured personal loans for debt consolidation, home improvement, medical bills, and major personal expenses.
- Loan Amounts: $2,500 minimum to $50,000 maximum.
- Repayment Terms: 12, 24, 36, 48, or 60 months.
- APR Tiers by FICO Score (as of January 2026):
  * Tier A (FICO 760 and above): 7.49% to 9.99% APR, 0% origination fee.
  * Tier B (FICO 700 to 759): 10.25% to 13.75% APR, 0% origination fee.
  * Tier C (FICO 660 to 699): 14.50% to 18.90% APR, 1.50% origination fee deducted from loan proceeds.
  * Below FICO 660: Ineligible for unsecured personal loans.
- Income & Debt-to-Income (DTI) Requirements: Applicants must demonstrate at least $32,000 in verifiable gross annual income and two years of continuous employment or business history. Maximum total DTI (including the proposed loan payment) is 40% for terms up to 48 months, and 36% for 60-month terms.

1.2 Auto Loans (New & Used Vehicles)
Auto loans are secured by a first-priority lien on the financed vehicle.
- New Vehicles (current or prior model year, untitled, under 5,000 miles):
  * Loan Amounts: $7,500 to $100,000; Terms up to 84 months.
  * Maximum Loan-to-Value (LTV): 110% of MSRP (including tax, title, and service contracts).
  * Starting APR: 5.65% for FICO 740+ on terms up to 60 months (adds +0.60% for 72 months and +1.10% for 84 months).
- Used Vehicles (model year within 7 calendar years and odometer under 90,000 miles):
  * Loan Amounts: $5,000 to $65,000; Terms up to 72 months.
  * Maximum LTV: 100% of NADA Clean Retail value.
  * Starting APR: 6.45% for FICO 740+ on terms up to 60 months.
- Autopay Discount: Borrowers enrolling in automatic payments from a Meridian Bank Checking account receive a 0.25% APR reduction on both new and used auto loans.

1.3 Co-Signer Policy
Co-signers are permitted for Unsecured Personal Loans and Auto Loans only (not permitted for Home Equity products).
- Co-signer Eligibility: Minimum FICO score of 700, maximum individual DTI of 35%, and U.S. residency.
- Co-signer Release: A co-signer may be released after 24 consecutive on-time monthly payments, provided the primary borrower independently meets a FICO score of at least 700 and the standard DTI limit for the remaining balance.""",
    ),
    DocumentPage(
        page_number=2,
        title="Home Equity Loans (HELOAN), HELOC & Collateral Rules",
        content="""MERIDIAN BANK — CONSUMER & RETAIL LOANS POLICY AND PRODUCT GUIDE (2026 EDITION)
PAGE 2 OF 3: HOME EQUITY LOANS (HELOAN), HELOC & COLLATERAL RULES

2.1 Fixed-Rate Home Equity Loan (HELOAN)
A HELOAN provides a single lump-sum disbursement secured by a second lien (or first lien if unencumbered) on an eligible residential property.
- Loan Amounts: $25,000 minimum to $400,000 maximum.
- Repayment Terms: 5, 10, 15, or 20 years with fixed monthly principal and interest payments.
- Maximum Combined Loan-to-Value (CLTV): 85% for owner-occupied primary residences; 80% for eligible second homes or 1-to-4 unit investment properties.
- Credit & DTI Thresholds: Minimum FICO score of 680 and maximum back-end DTI of 43%.
- Representative Rates: 7.15% APR (5-year and 10-year terms) and 7.65% APR (15-year and 20-year terms) for Tier A borrowers (FICO 740+ at <= 75% CLTV).

2.2 Home Equity Line of Credit (HELOC)
A HELOC is a revolving credit line secured by the borrower's primary residence only (investment properties are ineligible for HELOCs).
- Credit Line Limits: $15,000 minimum to $350,000 maximum.
- Variable Interest Rate: Indexed to the Wall Street Journal (WSJ) Prime Rate plus a margin of 0.50% to 2.75% based on FICO and CLTV.
- Rate Caps & Floors: Lifetime maximum APR cap of 18.00% and a contractual floor APR of 4.25%.
- Draw & Repayment Structure:
  * Draw Period (Years 1 to 10): Borrowers may draw and repay funds repeatedly; minimum monthly payment is interest-only.
  * Repayment Period (Years 11 to 25): Revolving access closes and the outstanding balance amortizes over 15 years in equal principal-and-interest installments.
- Fees: $50 annual maintenance fee, waived for any year in which the average daily HELOC balance is $25,000 or higher. If a HELOC is closed and reconveyed within 24 months of account opening, an early closure fee of $450 applies.

2.3 Valuation, Appraisal & Insurance Requirements
- Automated Valuation Model (AVM): Permitted for HELOAN/HELOC requests up to $150,000 where estimated CLTV is 70% or lower.
- Full Interior Appraisal: Mandatory for all requests exceeding $150,000, all requests with CLTV above 70%, and all investment properties. The standard appraisal fee is $525, paid by the borrower at application.
- Property Insurance: Active hazard insurance covering at least the replacement cost or total lien balance is required. Properties in FEMA Special Flood Hazard Areas (Zones A or V) must also maintain continuous federal or private flood insurance.""",
    ),
    DocumentPage(
        page_number=3,
        title="Repayment, Fees, Hardship Forbearance & Credit Exceptions",
        content="""MERIDIAN BANK — CONSUMER & RETAIL LOANS POLICY AND PRODUCT GUIDE (2026 EDITION)
PAGE 3 OF 3: REPAYMENT, FEES, HARDSHIP FORBEARANCE & CREDIT EXCEPTIONS

3.1 Grace Periods & Late Payment Fees
- Grace Period: All Unsecured Personal Loans, Auto Loans, and Fixed-Rate HELOANs carry a 15-calendar-day grace period after the scheduled due date. HELOC accounts carry a 10-calendar-day grace period.
- Late Fee Formula: Payments received after the grace period incur a late fee equal to 5% of the unpaid monthly installment or $25, whichever is greater, subject to a hard cap of $75 per billing cycle.

3.2 Prepayment Policy
- Meridian Bank charges ZERO prepayment penalties on Unsecured Personal Loans, Auto Loans, and Fixed-Rate HELOANs. Borrowers may pay off principal early in part or in full without fee.
- The only early-termination charge across retail loan products is the $450 HELOC early closure fee if the line is closed within 24 months of opening (see Section 2.2).

3.3 Hardship & Forbearance Program
Borrowers facing documented temporary financial hardship—specifically involuntary job loss, acute medical emergency, or residence/employment impact from a federally declared disaster—may apply for payment deferral.
- Deferral Limits: Up to 3 consecutive monthly payments per approved request, capped at 2 deferral approvals within any rolling 24-month period and 6 total deferred months over the life of the loan.
- Interest Accrual: During standard deferral on Personal and Auto loans, simple interest continues to accrue on the unpaid principal balance and extends the maturity date. Under Disaster Relief Tier 1 (FEMA-designated individual assistance counties), accrued interest during the deferral window is waived.
- Eligibility Cutoff: Accounts more than 60 days past due at the time of request are ineligible for standard deferral and are automatically routed to the Loss Mitigation Workout team.

3.4 Relationship Loyalty Discounts & Underwriting Exceptions
- Relationship Banking Tier: Customers maintaining at least $100,000 in combined Meridian Bank deposits and wealth balances for at least 6 consecutive months qualify for a 0.35% APR loyalty discount on Personal Loans and HELOANs.
- Discount Stacking Cap: Discounts may combine (e.g., Relationship Loyalty + Auto Autopay), but total combined rate reductions on any single loan cannot exceed 0.50% below the published tier rate.
- DTI Exceptions: Relationship Banking clients may request a discretionary DTI exception of up to +3 percentage points above the standard product cap (for example, up to 43% on a 36-month personal loan), requiring written approval from a Senior Credit Officer.

3.5 Prohibited Loan Proceeds Uses
Unsecured Personal Loans and HELOC proceeds may NOT be used for post-secondary tuition or educational expenses, cryptocurrency or leveraged securities margin trading, business capitalization exceeding $10,000, or unlawful gambling.""",
    ),
]


SUGGESTED_QUESTIONS: dict[str, str] = {
    ":blue[:material/percent:] Personal loan APR & DTI for FICO 680": (
        "If an applicant has a FICO score of 680 and wants a 60-month personal loan, "
        "what APR range, origination fee, and maximum DTI apply?"
    ),
    ":green[:material/home:] HELOC vs HELOAN fees & penalties": (
        "Compare prepayment penalties and early closure fees across Personal Loans, "
        "HELOANs, and HELOCs, and when the HELOC annual fee is waived."
    ),
    ":orange[:material/shield:] Hardship deferral & Disaster Relief": (
        "What are the limits and interest rules for the Hardship & Forbearance Program, "
        "and when is an account routed to Loss Mitigation?"
    ),
    ":violet[:material/star:] Loyalty discount & co-signer release": (
        "How does a Relationship Banking customer qualify for the loyalty discount and "
        "DTI exception, and when can a co-signer be released?"
    ),
    ":red[:material/block:] Out-of-scope test (Student loans)": (
        "Does Meridian Bank offer federal student loan refinancing or 30-year fixed mortgages?"
    ),
}


def get_full_document_text() -> str:
    """Return the complete 3-page document concatenated with page headers."""
    return "\n\n" + ("\n" + "=" * 72 + "\n\n").join(page.content for page in DOCUMENT_PAGES)
