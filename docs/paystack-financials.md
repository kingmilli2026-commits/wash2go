# Paystack collections, refunds and washer payouts

## Paystack account setup

1. The app reads `PAYSTACK_API_SECRET_KEY` on the server. Keep the existing test key for sandbox work. Real customer charges and bank transfers require the matching live secret key after end-to-end testing.
2. Enable Paystack Transfers for the merchant account and confirm that the account permits unattended API transfers. If the Paystack account requires transfer OTP approval, transfers are held for administrator review rather than bypassing that control.
3. Set `PUBLIC_BASE_URL` to the deployed HTTPS origin. Local HTTP is accepted only for localhost development.
4. Configure this public webhook URL in the Paystack dashboard:
   `https://your-domain/customer/payments/paystack/webhook`
   Subscribe to charge success, transfer success/failure/reversal, and refund processed events. Webhooks are HMAC-SHA512 signature-checked, deduplicated, and transaction/transfer references are checked against Paystack before financial state is updated.
5. Washer users set a Nigerian bank account under **Washer space → Payout account**. The account name is resolved by Paystack. Wash2Go stores the Paystack recipient code, bank name, resolved account name and last four digits only; it does not persist the full account number.
6. Paystack must have enough available NGN balance for transfers and refunds. No split is used at checkout: customer payments settle to Wash2Go, and a separate transfer is initiated after the eligible wash is completed.

## Business rules

- Customers pay the full saved booking price. Client-supplied amounts are never trusted.
- A booking is visible to washers only after the transaction is verified server-side.
- The default commission is 15%; the amount/rate are snapshotted per verified booking.
- A customer who cancels before the washer records arrival receives a full refund. After recorded arrival, the refund is reduced by a call-out fee of 15% of the booking price, capped at NGN 1,000; that fee is recorded for the washer.
- Washer cancellation before work starts returns the full customer payment. A cancellation after the wash starts or a post-completion complaint requires an administrator-reviewed refund.
- Administrator-reviewed refunds are available while a wash is in progress or after completion. Commission and washer earnings are reversed pro rata. If the washer was already paid, their share of the refund is added to an outstanding recovery balance and deducted from later washer earnings before any transfer. If a payout is still queued, its amount is reduced first. Transfers with uncertain outcomes must be reconciled before an administrator can issue a refund.
- Existing bookings without a verified Paystack settlement are legacy records: they are neither charged nor paid automatically.

## Database migration

Back up the MySQL database, then apply `database/migrations/paystack_financials.sql` once before deploying this code. It adds recipient references, the recorded-arrival state, and payment/commission/refund/payout ledgers. It does not infer payments for existing bookings.

## Scheduled retry worker

The app attempts an eligible washer payout immediately when a paid wash is marked complete. It queues transfers/refunds that need available funds and reconciles uncertain transfer outcomes without sending a duplicate.

Run this command every 15 minutes using Windows Task Scheduler (or cron in Linux deployment):

```powershell
C:\path\to\wash2go_latest\venv\Scripts\python.exe -m flask --app starter process-financial-retries
```

The job retries only queued payouts/refunds and reconciles transfers using their unique Paystack references. Payouts marked for review—such as account OTP approval or uncertain provider state—are not blindly resubmitted. Administrators can review records and safely retry eligible blocked payouts/refunds at **Admin → Payments & payouts**.
