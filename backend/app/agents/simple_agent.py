from app.services.tools import tool_time_now, tool_calc_expression

def run_agent(query: str, user_id: str):
    q = (query or "").strip().lower()

    # Tool routing BEFORE any LLM calls (Stage 5 requirement)
    if q == "time" or q.startswith("time "):
        now = tool_time_now()
        return {
            "user_id": user_id,
            "answer": f"The current time is: {now}",
            "tool_used": "time",
            "tool_output": {"now": now},
        }

    if q.startswith("calc"):
        # accepts: "calc 2+2" or "calc:2+2"
        expr = q.replace("calc", "", 1).strip()
        if expr.startswith(":"):
            expr = expr[1:].strip()

        result = tool_calc_expression(expr)
        return {
            "user_id": user_id,
            "answer": f"{expr} = {result}",
            "tool_used": "calc",
            "tool_output": {"expression": expr, "result": result},
        }

    # fallback (no paid LLM here): simple echo response
    return {
        "user_id": user_id,
        "answer": query,
        "tool_used": None,
    }
