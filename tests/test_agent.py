from agente.langgraph_agent import CyclicAgent


def test_guardrail_clinico():
    agent = CyclicAgent()
    res = agent.run("Tengo fiebre y dolor intenso después del procedimiento", memory={})
    assert res["escalated"] is True
    assert res["fallback"] is True


def test_hifu_price_retrieval():
    agent = CyclicAgent()
    res = agent.run("¿Cuánto cuesta HIFU?", memory={"servicio_activo": "HIFU"})
    assert res["used_chunks"]
    assert any("HIFU" in c["title"] for c in res["used_chunks"])
    assert res["metrics"]["estimated_cost_usd"] == 0.0
