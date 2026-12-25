from app.rag.retriever import PolicyRetriever, load_policy_chunks


def test_policy_documents_load_and_retrieve_with_sources():
    chunks = load_policy_chunks()
    assert len(chunks) >= 5
    retriever = PolicyRetriever()
    results = retriever.retrieve("How long may I request a return?")
    assert results
    assert any("return" in item["source"] for item in results)
    assert all("score" in item and "chunk" in item for item in results)


def test_unrelated_query_does_not_claim_policy_evidence():
    retriever = PolicyRetriever()
    assert retriever.retrieve("quantum astrophysics nebula") == []
