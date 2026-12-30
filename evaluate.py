"""Evaluation on synthetic test cases: accuracy, consistency and reply quality.

python evaluate.py      all cases
python evaluate.py 5    first 5 cases (saves API calls)
"""
import json
import sys

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from pipeline import flush_traces, make_model, process_ticket


class Score(BaseModel):
    relevance: int = Field(ge=1, le=5, description="1 = off topic, 5 = fully addresses the ticket")


judge = ChatPromptTemplate.from_messages([
    ("system", "Score how relevant and polite the support reply is for the ticket."),
    ("user", "Ticket: {ticket}\nReply: {reply}"),
]) | make_model()[0].with_structured_output(Score)

cases = [json.loads(line) for line in open("data/test_cases.jsonl", encoding="utf-8")]
if len(sys.argv) > 1:
    cases = cases[: int(sys.argv[1])]

totals = {"category": [], "priority": [], "consistency": [], "relevance": []}
results = []
for number, case in enumerate(cases, 1):
    try:
        ticket, info = process_ticket(case["ticket_text"], use_cache=False)
        for field in ("category", "priority"):
            if case[field]:  # None means more than one answer is acceptable
                totals[field].append(ticket[field] == case[field])
        if number <= 5:  # run again and compare
            again, _ = process_ticket(case["ticket_text"], use_cache=False)
            totals["consistency"].append(
                (again["category"], again["priority"]) == (ticket["category"], ticket["priority"]))
        if info["status"] == "ok":
            totals["relevance"].append(
                judge.invoke({"ticket": case["ticket_text"], "reply": ticket["response_draft"]}).relevance)
        results.append({**case, "got": ticket, "info": info})
        print(number, ticket["category"], ticket["priority"], "| expected", case["category"], case["priority"])
    except Exception as error:
        results.append({**case, "error": str(error)})
        print(number, "ERROR:", error)

print(f"\nResults ({sum('error' in r for r in results)} errors)")
for name, values in totals.items():
    if not values:
        continue
    average = sum(values) / len(values)
    print(f"{name:12}", f"{average:.1f}/5" if name == "relevance" else f"{average:.0%}", f"(n={len(values)})")
with open("evaluation_results.json", "w", encoding="utf-8") as file:
    json.dump(results, file, indent=2, ensure_ascii=False)
flush_traces()
