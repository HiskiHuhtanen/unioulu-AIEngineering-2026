#https://docs.ragas.io/en/stable/tutorials/rag/

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from ragas import experiment
import requests
from openai import OpenAI
from ragas.llms import llm_factory
from ragas.metrics import DiscreteMetric
from TestDataset import samples

load_dotenv(Path(__file__).parent.parent / ".env")


class RagClient:
    def __init__(self, base_url, api_key):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def query(self, query):
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"messages": [{"role": "user", "content": query}]},
            timeout=60,
        )
        response.raise_for_status()
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer:
            raise ValueError("The RAG endpoint returned an empty answer.")
        return {"answer": answer, "logs": result}


rag_client = RagClient(
    base_url=os.environ["ENDPOINT_BASE_URL"],
    api_key=os.environ["ENDPOINT_API_KEY"],
)

lehmus_client = OpenAI(
    api_key=os.environ["LEHMUS_API_KEY"],
    base_url=os.environ["LEHMUS_BASE_URL"],
)
small_llm = llm_factory(
    os.environ["LEHMUS_SMALL_MODEL_ID"],
    client=lehmus_client,
)
large_llm = llm_factory(
    os.environ["LEHMUS_LARGE_MODEL_ID"],
    client=lehmus_client,
)
llm = large_llm

#28 different categories
#come up with questions and answers for them


#evaluation
#CHOSEN METRICS
#------------------
#CONTEXT PRECISION - 
#FAITHFULNESS
#ANSWER ACCURACY
#SUMMARIZATION
#
my_metric = DiscreteMetric(
    name="correctness",
    prompt="Check if the response contains points mentioned from the grading notes and return 'pass' or 'fail'.\nResponse: {response} Grading Notes: {grading_notes}",
    allowed_values=["pass", "fail"],
)


#experiment part
@experiment()
def run_experiment():
    output_path = Path(__file__).parent / "results.jsonl"
    cached_results = {}
    if output_path.exists():
        with output_path.open(encoding="utf-8") as output_file:
            for line in output_file:
                result = json.loads(line)
                key = (result["query"], result["grading_notes"])
                cached_results[key] = result

    with output_path.open("a", encoding="utf-8") as output_file:
        for row in samples:
            key = (row["query"], row["grading_notes"])
            if key in cached_results:
                print(f"Using cached result: {row['query']}")
                continue

            response = rag_client.query(row["query"])
            score = my_metric.score(
                llm=llm,
                response=response["answer"],
                grading_notes=row["grading_notes"],
            )
            result = {
                **row,
                "response": response["answer"],
                "score": score.value,
                "raw_response": response["logs"],
            }
            output_file.write(json.dumps(result, ensure_ascii=False) + "\n")
            output_file.flush()
            cached_results[key] = result
            print(f"{row['query']}: {score.value}")


if __name__ == "__main__":
    run_experiment()
