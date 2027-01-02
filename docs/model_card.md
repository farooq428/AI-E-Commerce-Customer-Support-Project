# Model Card

## Intent model
- **Purpose:** Route customer messages to order status, delivery delay, cancellation, return, refund, damaged item, or other.
- **Algorithm:** Scikit-learn TF-IDF word unigram/bigram features and class-weighted Logistic Regression.
- **Data:** 168 deterministic synthetic English and Roman Urdu utterances produced by `scripts/generate_dataset.py`; 80/20 stratified train-validation split with seed 42. A separate 28-case golden set is held out from training. This remains a prototype-only intent dataset.
- **Limitations:** Synthetic and small; phrase patterns are repetitive; Roman Urdu has spelling variation; domain shift, code-switching, typos, and regional expressions can reduce performance. Confidence is not calibrated.
- **Measured snapshot:** held-out 28-case synthetic golden intent accuracy 53.57%, macro-F1 0.5420; separate stratified training-validation accuracy 76.47%, macro-F1 0.7503. The 90% accuracy and 0.85 F1 targets were not reached on the final unseen golden set.
- **Use:** Assist routing only. Low confidence is escalated; never use for consequential eligibility decisions.

## Sentiment model
- **Purpose:** Coarse positive/neutral/negative routing signal.
- **Algorithm:** Separate TF-IDF + Logistic Regression pipeline trained on the official TweetEval/SemEval-2017 sentiment training split (45,615 genuine English social-media posts). Source commit, split hashes, per-class results, and licenses are recorded in `evaluation/real_world_sentiment_report.json`; source code and license: [TweetEval sentiment](https://github.com/cardiffnlp/tweeteval/tree/3eb5e91dd5070b5a5931df4e70cbab5978e3c50c/datasets/sentiment), [dataset card](https://huggingface.co/datasets/cardiffnlp/tweet_eval).
- **Measured snapshot:** final artifact fit on all 45,615 official training posts; held-out official test accuracy 59.50%, macro-F1 0.5922; official validation accuracy 66.85%, macro-F1 0.6450. These measure general Twitter sentiment, not e-commerce customer-support sentiment. The app's candidate rule layer can also override model output.
- **Limitations:** English-only social-media distribution, domain/date shift, and no Roman Urdu coverage. Sentiment is culturally contextual and can misread sarcasm, politeness, or mixed-language text. It cannot determine a customer's actual emotional state. The original source has its own license and X/Twitter terms; check them before commercial or redistributed use.

## RAG and generation
- Policy corpus consists of original sample policies in this repository. Sentence Transformers plus persistent Chroma is configurable; local TF-IDF cosine retrieval is the no-download fallback. With no API key, retrieved evidence is returned directly. With a configured API key, generated answers are limited to retrieved excerpts and checked by a basic lexical evidence heuristic.

## Safety
Payment-related, sensitive, damaged-item, uncertain, and unsupported cases are routed to human review. Customer messages are excluded from operational request logs; ticket text is retained for agent follow-up with sensitive strings redacted when detected. These controls are prototypes, not a production security guarantee.
