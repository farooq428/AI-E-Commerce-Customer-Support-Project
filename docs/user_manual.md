# User Manual

## Customer chat
1. Open **Customer Chat** from the Streamlit navigation.
2. Select English or Roman Urdu and enter one support question at a time.
3. Policy answers show their retrieved source files. A ticket ID appears when a human review is required.
4. Do not enter passwords, OTPs, CNIC, or full payment details.

## Order tracking
1. Open **Order Tracking**.
2. Enter both the synthetic order reference and its verification code. The frontend sends the code in an HTTP header, not a URL.
3. Only a matching pair displays the item, date, and status. Unknown references and incorrect codes produce the same message.
4. Demo values: ORD-1001 / 2471 (Wireless Earbuds), ORD-1003 / 4916 (Insulated Water Bottle).

## Admin dashboard and tickets
1. Open **Admin Dashboard** for aggregate query, intent, sentiment, response-time, and ticket metrics.
2. Open **Support Tickets** to view the human queue and change ticket status.
3. If an `ADMIN_TOKEN` is configured, enter it in the sidebar's Admin access field.

## Local demo behavior
Without an LLM key, answers are excerpts from retrieved policy text with source identifiers; no external model is invoked. SQLite, TF-IDF retrieval, and the synthetic orders work locally. The initial model and vectorization may take a little time on first start.
