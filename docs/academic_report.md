# Design and Development of an AI-Powered E-Commerce Customer Support System Using NLP and Retrieval-Augmented Generation

## Abstract

This work presents a local, demonstrable support application for a synthetic Pakistani e-commerce business. It combines TF-IDF and Logistic Regression classifiers for seven intents and three sentiment classes, secure order verification through SQLite, retrieval over original policy documents, an optional language-model provider, and human escalation. FastAPI exposes the service, while Streamlit provides chat, tracking, administration, and ticket workflows. English and Roman Urdu examples are included. A separate synthetic golden set and automated tests support reproducible evaluation. No real customer information, interviews, or production performance claims are used. See [Abstract](abstract.md) for the concise project summary.

## 1. Introduction

Online retailers receive repeated questions about delivery, cancellations, returns, refunds, and damaged goods. A first-line support assistant can classify routine requests and retrieve approved policy wording, but incorrect statements about order status or refund eligibility can create financial and trust harms. This capstone explores an auditable hybrid approach: statistical NLP for routing, retrieval for policy grounding, database verification for order facts, and human review for uncertain or sensitive cases.

## 2. Problem Statement

Small Pakistani e-commerce operations may need to respond to customer messages in English, Roman Urdu, and mixed spelling styles. Manual handling of repetitive requests can be slow, while unconstrained text generation may invent policies or disclose private information. The project asks how to build a low-cost prototype that automates only evidence-backed routine support and explicitly routes decisions beyond its verified knowledge to a human.

## 3. Objectives

1. Classify seven customer-support intents with a reproducible scikit-learn baseline.
2. Estimate coarse positive, neutral, and negative sentiment.
3. Retrieve policy passages with source metadata and constrain answer generation to retrieved evidence.
4. Provide verified order tracking using synthetic records and an additional verification code.
5. Create human-support tickets for risky or unresolved queries.
6. Deliver a usable FastAPI + Streamlit demonstration with automated tests and honest evaluation.

## 4. Scope

Included: local single-store prototype, English/Roman Urdu synthetic examples, five original policy documents, twelve synthetic orders, SQLite tickets and operations, policy retrieval, optional OpenAI API integration, configurable Chroma dense vector storage, dashboard, and documentation. Excluded: real commerce integrations, real customer identity, actual courier/payment APIs, production-scale load, independently adjudicated answer quality, user studies, and legal or regulatory certification.

## 5. Literature Review

Text classification has traditionally used sparse word representations with linear classifiers, a practical baseline for small labeled corpora. Scikit-learn provides reproducible pipelines, vectorizers, and classification metrics [1]. Retrieval-Augmented Generation (RAG) combines a non-parametric retrieved knowledge source with a text generator, improving the ability to condition outputs on supplied information [2]. Sentence-BERT provides sentence embeddings suited to semantic similarity tasks [3]. ChromaDB provides persistent collection and vector search functionality [4]. FastAPI's typed request schemas and OpenAPI support help define service interfaces [5], while Streamlit supports rapid Python-based interactive applications [6].

The system follows a conservative human-in-the-loop principle: a language model is not treated as an authority for private orders, payment disputes, damage adjudication, or unsupported policy claims. Retrieval can improve traceability but does not itself prove that an answer is correct; independent evaluation remains necessary.

## 6. Methodology

The project uses an iterative engineering method: define a small policy and data domain, generate synthetic labeled examples, train deterministic baseline models, implement persistence and retrieval, compose the API and user interface, and run tests against critical and ordinary scenarios. Configuration is environment-driven. For installations without the optional dense embedding model or API credentials, local retrieval returns matching policy excerpts directly.

## 7. System Architecture

The Streamlit client submits validated messages to FastAPI. The service runs intent and sentiment prediction, applies explicit risk rules, and routes requests to one of three paths: (a) verified SQLite order lookup through a separate tracking endpoint; (b) policy chunk retrieval followed by evidence-only text or optional LLM response; or (c) human ticket creation. The service records intent, sentiment, latency, and escalation metadata without recording raw messages in operational logs. Admin endpoints expose aggregate metrics and ticket records under an optional token gate.

## 8. Technology Stack

- Python 3.11/3.12; Pandas and NumPy for dataset and ranking operations.
- scikit-learn TF-IDF + Logistic Regression for intent and sentiment.
- FastAPI, Pydantic, Uvicorn, and Requests for service integration.
- Streamlit for the chat, order, dashboard, and ticket pages.
- SQLite with parameterized SQL for records and tickets.
- Sentence Transformers + ChromaDB as an opt-in dense vector store; TF-IDF cosine retrieval is the offline fallback.
- OpenAI Python SDK as a replaceable optional hosted LLM connector; no key is bundled.
- Pytest and FastAPI TestClient for automated tests; dotenv for local configuration.

## 9. Dataset Preparation

`scripts/generate_dataset.py` deterministically produces 168 synthetic utterances (seven intents × eight phrase pairs × three sentiment labels) with English/Roman Urdu variation. These examples remain the intent model's training source. Sentiment is now trained separately on TweetEval/SemEval-2017 Task 4's 45,615 genuine English social-media training posts; its official validation (2,000) and test (12,284) splits remain held out. The dataset source, pinned repository commit, license, checksums, and results are in `evaluation/real_world_sentiment_report.json`. It is not e-commerce-specific or bilingual, and must not be presented as representative of store support. The independent 28-case synthetic golden set is not used to fit either model. Twelve synthetic records with verification codes are in `data/orders.csv`; none represent actual customer records.

## 10. NLP Model Development

The preprocessing step normalizes Unicode, lowercase, whitespace, and URLs while retaining Roman Urdu text and punctuation. The intent model uses word-level TF-IDF features with unigram/bigram terms, sublinear term frequency, and a class-weighted Logistic Regression classifier. A small explicit bilingual cue layer handles high-precision spelling/synonym variants before the classifier fallback. An 80/20 stratified split with fixed seed 42 reports the underlying estimator's validation metrics; golden metrics measure the complete prediction function including the cue layer. The serialized artifact is created at first initialization in `models/intent_model.joblib`. The class probabilities are used as a routing confidence heuristic, not as calibrated probabilities.

## 11. Sentiment Analysis

Sentiment is a separate three-class TF-IDF + Logistic Regression classifier trained on the TweetEval/SemEval-2017 Task 4 English sentiment training split. Its output supplements but does not determine escalation by itself. This is authentic social-media text, but not a customer-support or Roman Urdu dataset. Lexical sentiment can misunderstand sarcasm, politeness, code-switching, and individual emotional context; consequential decisions are therefore not assigned to this classifier. Provenance and held-out results are recorded in `evaluation/real_world_sentiment_report.json`.

## 12. RAG Implementation

Original documents in `knowledge_base/policies/` cover delivery, cancellation, returns, refunds, and damaged products. The loader splits text into overlapping word chunks and stores source filename and chunk number. With `ENABLE_SENTENCE_TRANSFORMERS=true`, the configured Sentence Transformer creates normalized vectors in a persistent Chroma collection. If disabled/unavailable, a local TF-IDF vectorizer and cosine similarity rank chunks. Retrieval exposes scores and source metadata. With no LLM key, the assistant returns retrieved evidence passages directly. When an LLM is configured, its system instructions require policy-only answers, citations, no invented order facts or guarantees, and escalation where evidence is insufficient. A lexical overlap heuristic rejects answers with weak overlap; it is a lightweight safeguard, not a formal entailment proof.

## 13. Database Design

SQLite contains three tables. `orders` stores synthetic reference, hashed verification code, product, date, and statuses; lookup requires both reference and code, with the code sent as an HTTP header rather than a URL parameter. `support_tickets` stores ticket category, minimally necessary/redacted message, status, priority, and timestamps. `operational_logs` stores request identifier, predicted intent/sentiment, response time, escalation flag, and timestamp—but not the customer message. Parameterized statements protect against SQL injection. Same not-found behavior for invalid reference and code limits order enumeration.

## 14. Backend Implementation

FastAPI implements `GET /health`, `POST /chat`, `GET /orders/{order_id}`, `GET /tickets`, and supporting admin metrics and ticket-status update endpoints. Pydantic constrains message length and language values. Errors avoid returning internal exception details. Admin endpoints fail closed when no `ADMIN_TOKEN` is configured, unless an explicit local-demo override is enabled. API CORS is restricted to local Streamlit addresses.

## 15. Frontend Implementation

The Streamlit multipage interface contains customer chat, verified order tracking, an aggregate admin dashboard, and support ticket management. It uses API requests with timeouts, clear backend error messages, visible sources, intent/sentiment/latency metadata, and a reminder not to submit sensitive credentials. The dashboard renders stored query aggregates and recent metadata rather than fabricated values.

## 16. Testing and Evaluation

Automated tests cover text normalization and model loading; SQLite order verification; policy loading, retrieval, and source metadata; health/chat/order/admin endpoints; invalid payloads; escalation paths; and exclusion/redaction of sensitive text. The independent golden-set script reports accuracy, macro-F1, classification report, confusion matrix, sentiment accuracy, and critical escalation checks to `evaluation/results.json`. The measured values must be regenerated after model/data changes. The test corpus is small and synthetic, so measured scores indicate only behavior on these examples.

## 17. Results

Final run (Python 3.12.9): intent model trained on 168 synthetic examples; 28 disjoint, separately authored synthetic golden examples produced 53.57% intent accuracy and 0.5420 macro-F1, below thresholds. Sentiment model trained on all 45,615 genuine English TweetEval training posts; official held-out test produced 59.50% accuracy and 0.5922 macro-F1 (validation: 66.85% and 0.6450). These are general social-media scores and do not estimate customer-support or Roman Urdu performance. Critical escalation passed 4/4 synthetic scripted checks, too few to establish general performance. Retrieval source hit rate was 10/10 (100%) at top-1 over ten authored policy queries; this is retrieval selection, not answer groundedness. The final 80-request in-process offline benchmark measured p50 6.32 ms and p95 12.46 ms on the current machine, excluding HTTP/UI and hosted LLM latency. Answer correctness, semantic groundedness, real user usefulness, median handling-time reduction, and production p95 remain unmeasured. No interviews have been conducted or claimed. See `evaluation/results.json`, `evaluation/real_world_sentiment_report.json`, `evaluation/rag_results.json`, and `evaluation/performance_results.json` for generated records.

## 18. Responsible AI

The design uses synthetic records, minimal operational logging, verification before order disclosure, evidence citation, a non-guarantee rule for refunds, and human escalation for payment, sensitive, damage, low-confidence, and unresolved requests. The system warns against entering passwords, OTPs, identity numbers, or full payment details. Prompt-injection pattern checks and instructions reduce common risks but are not complete defenses. Human agents still need access controls and policies for ticket retention and deletion.

## 19. Limitations

The corpus is small, template-based, and not independently annotated. Roman Urdu support is a phrase-level baseline, not a robust language model. Confidence is uncalibrated. Sentiment and escalation patterns may miss nuanced meaning. Dense embedding model download and hosted LLM access need internet and may add latency/cost. Lexical evidence validation cannot guarantee semantic entailment. The demo lacks real order/payment/courier integrations, production authentication, rate limiting, encryption-at-rest governance, load tests, and an external security review. Dashboard operational samples are aggregate demo data, not business KPIs.

## 20. Future Enhancements

Gather consented, de-identified, representative bilingual messages with expert labels; evaluate by store, intent, language, and spelling variation; calibrate confidence; compare multilingual transformer baselines; adopt human-rated answer-groundedness and adversarial evaluation; add role-based access, identity verification, audit and retention controls; connect approved commerce and courier APIs; and conduct realistic latency/load and usability evaluations.

## 21. Conclusion

The capstone delivers an integrated local prototype that combines classical NLP routing, evidence retrieval, verified synthetic order lookup, human escalation, API, interface, tests, and documentation. It prioritizes transparent evidence and cautious escalation over pretending to know unsupported facts. Current capabilities are suitable for demonstration and further research, not unattended production support.

## 22. References

1. F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011. https://jmlr.org/papers/v12/pedregosa11a.html
2. P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” *Advances in Neural Information Processing Systems*, vol. 33, 2020. https://arxiv.org/abs/2005.11401
3. N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” *Proceedings of EMNLP-IJCNLP*, 2019. https://aclanthology.org/D19-1410/
4. Chroma, “Chroma Documentation: Getting Started,” https://docs.trychroma.com/getting-started
5. FastAPI, “FastAPI Documentation,” https://fastapi.tiangolo.com/
6. Streamlit, “Streamlit Documentation,” https://docs.streamlit.io/
7. OpenAI, “API Reference,” https://platform.openai.com/docs/api-reference (optional provider documentation; this project does not require the service in offline mode).

## 23. MLOps and Release Management

The service exposes baseline 1.0.0 and candidate 1.1.0 through a validated inference endpoint. MLflow records two comparable runs with library/runtime versions, data hashes, Git revision, metrics, and model/evaluation artifacts. The release gate reads fixed thresholds and the final synthetic golden report; failures leave the active baseline pointer unchanged. The current candidate is intentionally blocked because its final unseen golden metrics are below threshold. Request monitoring records request IDs, model version, HTTP status, latency, and a lexical OOV input-drift score without saving the request body to the monitoring table. A 36-request local HTTP simulation injects invalid payloads and high-OOV inputs, triggering threshold alerts. A rollback demonstration switches to candidate, checks health, then restores baseline and checks health again. These mechanisms demonstrate a local workflow, not production-grade model registry, deployment or alerting guarantees. See [MLOps release guide](mlops_release.md).
