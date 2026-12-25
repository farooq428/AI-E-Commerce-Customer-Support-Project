# Viva Questions and Suggested Answers

1. **What problem does the project address?** It provides a safe first response for common e-commerce support messages and escalates cases needing human judgment.
2. **Why use NLP?** Customer messages are free-form text; NLP extracts likely intent and sentiment for routing.
3. **What are the seven intents?** Order status, delivery delay, cancellation, return, refund, damaged item, and other.
4. **Why TF-IDF?** It is fast, interpretable, lightweight, and effective as a small-data baseline.
5. **Why Logistic Regression?** It provides probabilistic multiclass outputs and performs well on sparse text features.
6. **What does an n-gram capture?** One-word and two-word token sequences, including short phrases.
7. **What is macro-F1?** The unweighted mean of per-class F1 scores, preventing frequent classes from dominating.
8. **How is data split?** A stratified random 80/20 split with a fixed seed; the independent golden set is not used for training.
9. **Is the data real?** No, all customer utterances and orders are synthetic.
10. **How is sentiment used?** As a coarse signal alongside intent and explicit rules; it does not make eligibility decisions.
11. **What is RAG?** Retrieval-Augmented Generation retrieves relevant documents and supplies them as evidence to response generation.
12. **Why chunk documents?** Smaller passages improve retrieval granularity and source attribution.
13. **What metadata is retained?** Source filename and chunk number, plus a relevance score.
14. **What is the embedding option?** Sentence Transformers encodes passages for similarity search in persistent ChromaDB.
15. **What happens offline?** A TF-IDF cosine retriever selects policy passages, which are shown directly without claiming an LLM call.
16. **How are unsupported policies handled?** If no evidence is retrieved, the assistant says it cannot verify and routes for human help.
17. **How are order details protected?** The customer must supply a reference and matching verification code; SQL is parameterized.
18. **Can an incorrect code reveal that an order exists?** No, unknown references and invalid codes return the same not-found response.
19. **How are payment issues handled?** They are identified by explicit patterns and escalated to a human queue.
20. **How is sensitive data handled?** Specific sensitive requests are routed and ticket text is redacted; operational logs do not include raw messages.
21. **What is prompt injection?** Untrusted user content attempts to override instructions or expose secrets; the generator detects common forms and its system prompt isolates evidence.
22. **What are the limits of injection defenses?** Pattern detection and prompt constraints are not complete security guarantees; production needs additional review and controls.
23. **What does FastAPI provide?** Typed request validation, REST endpoints, error handling, and API documentation.
24. **Why Streamlit?** It enables a compact Python-first interactive demonstration.
25. **What is in SQLite?** Synthetic orders, human-support tickets, and privacy-limited operational metrics.
26. **How are tickets resolved?** Admin users can move their status among open, in progress, and resolved.
27. **How are credentials protected?** LLM and admin credentials are read from environment variables, not frontend code.
28. **What test coverage exists?** Unit and API tests exercise classification, retrieval, order privacy, invalid inputs, and escalation.
29. **Are the target metrics met?** Only if measured values generated in the current evaluation output meet them; other user-study and latency targets remain unmeasured.
30. **What are the main limitations?** Small synthetic dataset, uncalibrated confidence, simplistic language handling, and no production security or load test.
31. **How could the model improve?** Add consented bilingual examples, human annotation, spelling normalization, cross-validation, and confidence calibration.
32. **How could groundedness improve?** Use human-rated evidence/answer pairs, entailment checks, strict citation requirements, and adversarial tests.
33. **Why use human review?** Refunds, payment disputes, damage, and privacy decisions can have financial or personal consequences.
34. **What is data leakage?** Information from evaluation examples influences training; golden examples are stored separately and never used by the training script.
35. **What is the next deployment step?** Add identity and authorization, HTTPS, rate limiting, secure retention, observability, and real operational validation.
