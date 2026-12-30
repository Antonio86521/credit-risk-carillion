# Would a credit model have seen Carillion coming?

Carillion, a UK construction and services group, issued a profit warning on 10 July 2017 and went into liquidation on 15 January 2018. I tested whether the Merton model, a classic way of estimating default risk from share prices and debt, would have warned a lender in time. I then looked at what that meant for bank capital under the Basel formula.

![Distance to default](comparison.png)

## What I found

1. **The model reacted, but didn't predict.** On 30 June 2017, ten days before the profit warning, Carillion's one-year probability of default (PD) was still close to zero. It reached 7.6% at the end of July and 32% at the end of December.
2. **It rated Carillion about as safe as a healthy competitor.** From June 2016 to February 2017, Carillion scored slightly *better* than Balfour Beatty. Balfour Beatty never crossed my 5% alarm level.
3. **Capital rose too late as well.** On a £10m loan, the Basel formula gives £0.14m of capital in June 2017 and £1.24m in July.
4. **The formula understates risk in a small loan book.** With 10 equal loans, simulated losses need 2.2 times the capital the formula gives. With 2,000 loans, the two match.

| Month-end | Carillion distance to default | Carillion PD | Balfour Beatty distance to default |
|---|---|---|---|
| May 2017 | 5.70 | ~0% | 6.48 |
| June 2017 | 6.00 | ~0% | 8.95 |
| July 2017 | 1.43 | 7.6% | 9.43 |
| December 2017 | 0.47 | 31.8% | 10.58 |

![Concentration](concentration.png)

## Method

- **Default risk:** the Merton model treats a company's equity as a call option on its assets. I solve for asset value and asset volatility using market cap, one-year share price volatility and debt. The default point is short-term debt plus half of long-term debt.
- **No looking ahead:** each month uses only debt figures already published at that date, and volatility from the previous 252 trading days.
- **Bank capital:** the Basel IRB formula for corporate loans, with a 40% loss given default, a 0.05% PD floor and a 2.5-year maturity.
- **Concentration:** one million simulated years for loan books of 10 to 2,000 equal loans, each with a 1% PD and a one-year maturity.

## Limitations

- **Two companies are a case study, not proof.** They can't show how often the model works.
- **The model trusts the share price.** If investors haven't spotted a problem, the model won't either.
- **One-year volatility is slow and can mislead.** Balfour Beatty's jump in June 2017 is mostly the Brexit vote dropping out of the window, not a real improvement.
- **Debt is not the whole story.** Carillion's pension deficit and supplier finance are not included. Balfour Beatty's figure includes preference shares but excludes non-recourse project loans.
- **Merton PDs are theoretical.** Banks calibrate them to real default data. I didn't.
- **Pillar 1 only.** Banks are expected to cover concentration risk separately under Pillar 2.
- **Fixed assumptions:** a 3% risk-free rate, 6% asset drift and constant share counts.

## Run it

```
pip install -r requirements.txt
python compare.py
python concentration.py
```

## Files

| File | What it does |
|---|---|
| `credit_model.xlsx` | Inputs, the Merton model in Excel, company data and the Basel calculation |
| `compare.py` | Runs the Merton model for both companies and draws the first chart |
| `concentration.py` | Tests the Basel formula against simulated losses |

## Sources

Share prices are from Investing.com. The daily data isn't included here. Debt figures are from Carillion's and Balfour Beatty's published results. The capital formula is set out in chapter CRE31 of the Basel Framework.

This is a student project, not investment advice.

**Antonio Torralba Sanchez**, ESCP Business School
