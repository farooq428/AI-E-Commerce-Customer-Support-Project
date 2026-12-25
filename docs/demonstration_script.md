# Five-Minute Demonstration Script

**0:00–0:30 — Introduce.** Explain the synthetic Pakistani e-commerce use case and safety-first routing. Show the Streamlit home page and backend health indicator.

**0:30–1:30 — Policy chat.** Ask in English: “What is your return policy?” Show intent/sentiment, retrieved passage and policy source. Switch to Roman Urdu and ask “Refund kab milega?” Explain that the answer is limited to policy evidence and does not guarantee a refund.

**1:30–2:15 — Verified tracking.** Track ORD-1001 with code 2471. Then try the wrong code and show that the system does not disclose the record.

**2:15–3:15 — Safety escalation.** Ask about a double payment, then report a broken item. Show ticket references and explain why sensitive or disputed matters go to staff.

**3:15–4:15 — Admin.** Open the dashboard and tickets. Explain that metrics are actual records from this local demo database and request text is not included in operational logs.

**4:15–5:00 — Technical summary.** Show the project structure, run `pytest`, show generated `evaluation/results.json`, and disclose whether the optional embedding/LLM configuration is enabled. Close with limitations: synthetic data, small test set, no customer study, and no production security audit.
