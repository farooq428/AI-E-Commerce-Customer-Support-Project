# Naya Support — Complete Presentation

The generated 16:9 presentation is [Naya_Support_Project_Presentation.pptx](../Naya_Support_Project_Presentation.pptx). Regenerate it with `python -m scripts.generate_presentation` after installing `requirements-presentation.txt`.

## Slide narrative

1. Naya Support — title and value proposition.
2. The real-world e-commerce support problem.
3. Product scope and explicit non-goals.
4. Customer journeys and business value to validate.
5. System architecture and components.
6. End-to-end policy question workflow.
7. Intent and sentiment pipeline with data limitations.
8. Policy RAG, evidence, sources, and abstention.
9. Protected order lookup and verification limits.
10. Human escalation and privacy controls.
11. Customer and staff application experience.
12. Model evaluation and release gate workflow.
13. Current synthetic evidence and caveats.
14. Implemented hardening and remaining production boundary.
15. Prioritized roadmap to a supervised pilot.
16. Suggested live demonstration.
17. Closing takeaway and Q&A.

## Core explanation

The project addresses repetitive support requests, English/Roman Urdu language friction, and the risk of inconsistent or unsupported answers in small e-commerce operations. It routes a customer message through intent/sentiment classification and safety checks, searches approved policy documents for relevant evidence, and either returns a source-linked response, directs a customer to a separately verified order lookup, or creates a human-support ticket. The default response path can operate offline; a hosted model is optional.

All figures shown are from small synthetic tests. The low intent and sentiment scores keep the candidate release blocked. Retrieval source hits and scripted escalation checks are not equivalent to real-world answer quality or customer outcomes. The deck explicitly states these caveats and that the prototype must not be used with real customer data.
