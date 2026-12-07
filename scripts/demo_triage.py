"""LR4 defense demo without network.

Usage: .venv\\Scripts\\python.exe scripts\\demo_triage.py [basic|agent]
On one issue (TRI-03) shows: a valid provider answer, broken JSON and a timeout (basic), or both agent paths
(TRI-03 finish at once, TRI-13 lookup_card -> finish). After every call the issue and comments are re-read.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import create_app  # noqa: E402
from app.triage import MockLLM  # noqa: E402

TRI_03 = "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють."
TRI_13 = "Після входу користувач бачить чужі приватні заявки. Порушення розмежування доступу підтверджено."
OK_03 = '{"category":"frontend","priority":"low","summary":"Колір рамки відрізняється від макета, кнопка працює."}'


def show(title: str, description: str, mock: MockLLM, algorithm: str) -> None:
    with tempfile.TemporaryDirectory() as d:
        client = TestClient(create_app(Path(d) / "demo.db", mock, "mock", algorithm))
        iid = client.post("/issues", json={"title": "Навчальна заявка", "description": description}).json()["id"]
        client.post(f"/issues/{iid}/comments", json={"author_id": 1, "text": "Коментар до виклику"})
        before = (client.get(f"/issues/{iid}").json(), client.get(f"/issues/{iid}/comments").json())
        body = client.post(f"/issues/{iid}/triage").json()
        after = (client.get(f"/issues/{iid}").json(), client.get(f"/issues/{iid}/comments").json())
        print(f"\n=== {title} (algorithm={algorithm}, provider=mock) ===")
        print(json.dumps(body, ensure_ascii=False, indent=2))
        print(f"provider calls: {len(mock.prompts)}; issue and comments unchanged: {before == after}")


def main() -> None:
    algorithm = sys.argv[1] if len(sys.argv) > 1 else "basic"
    if algorithm == "basic":
        show("TRI-03: правильна відповідь", TRI_03, MockLLM(OK_03), "basic")
        show("TRI-03: пошкоджений JSON", TRI_03, MockLLM("{"), "basic")
        show("TRI-03: тайм-аут", TRI_03, MockLLM(TimeoutError()), "basic")
    else:
        fin03 = f'{{"action":"finish","suggestion":{OK_03}}}'
        show("TRI-03: агент одразу завершує (finish)", TRI_03, MockLLM(fin03), "agent")
        fin13 = ('{"action":"finish","suggestion":{"category":"account","priority":"high",'
                 '"summary":"Користувач бачить чужі приватні заявки."}}')
        show("TRI-13: агент читає картку C-ACCOUNT, потім finish", TRI_13,
             MockLLM('{"action":"lookup_card","card_id":"C-ACCOUNT"}', fin13), "agent")


if __name__ == "__main__":
    main()
