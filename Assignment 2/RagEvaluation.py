#https://docs.ragas.io/en/stable/tutorials/rag/

import asyncio
import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from ragas import experiment
import requests
from openai import OpenAI
from ragas.llms import llm_factory
from TestDataset import samples
from ragas.metrics.collections import AnswerAccuracy, ContextPrecision, Faithfulness, SummaryScore

load_dotenv(Path(__file__).parent.parent / ".env")


def load_samples():
    generated_testset_path = Path(__file__).parent / "data" / "generated_testset.json"
    with generated_testset_path.open(encoding="utf-8") as testset_file:
        generated_samples = json.load(testset_file)

    if not isinstance(generated_samples, list):
        raise ValueError(f"Expected a list in {generated_testset_path}")

    normalized_samples = []
    for index, row in enumerate(generated_samples):
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("user_input"), str)
            or not isinstance(row.get("reference"), str)
        ):
            raise ValueError(
                f"Invalid generated test set row {index} in {generated_testset_path}: "
                "expected string 'user_input' and 'reference' fields."
            )
        normalized_samples.append(
            {
                **row,
                "query": row["user_input"],
                "grading_notes": row["reference"],
            }
        )

    return [*samples, *normalized_samples]


#Setting up API
class RagClient:
    def __init__(self, base_url, api_key):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    #Does the query
    #set up timer for latency
    #send a request
    #format it
    #check for errors
    #check if we got anything
    #return what we got
    def query(self, query):
        start = time.perf_counter()
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"messages": [{"role": "user", "content": query}]},
            timeout=60,
        )
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        response.raise_for_status()
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer:
            raise ValueError("The RAG endpoint returned an empty answer.")
        return {"answer": answer, "logs": result, "latency_ms": latency_ms}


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
    max_tokens=4096,
)
large_llm = llm_factory(
    os.environ["LEHMUS_LARGE_MODEL_ID"],
    client=lehmus_client,
)
evaluator_llm = small_llm

#28 different categories
#come up with questions and answers for them

#EVALUATION
#CHOSEN METRICS
#------------------
#CONTEXT PRECISION - 
#FAITHFULNESS
#ANSWER ACCURACY
#SUMMARIZATION

#Further reading https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/
#Basic summaries below, check the link for the math
#this note is for me, not for you reviewer!

#Context precision
#Literature explorer has a lot of papers to look at, we need to see if it is good at that
#Checks if the chosen context is fitting/good for the questions/generated output
#Is it looking at useful stuff?
context_precision_scorer = ContextPrecision(llm=evaluator_llm)
#contenxt_precision_Scorer = ContextUtilization(llm=llm)   If we don't have references

#Faithfulness
#LLMs can hallucinate, a good tool shouldn't
#Checks if the output makes sense from the context, truthful and not lying
#Is it lying?
faithfulness_scorer = Faithfulness(llm=evaluator_llm)

#Answer accuracy
#How well the output aligns with the reference
#Is it getting things right?
answer_accuracy_scorer = AnswerAccuracy(llm=evaluator_llm)

#Summarization
#Literature explorer should be able to summarize literature, speeds up workflow to help find texts
#How well can it summarize the chosen context
summarization_scorer = SummaryScore(llm=evaluator_llm)


async def run_metrics(row, response):
    query = row["query"]
    reference = row["grading_notes"]
    answer = response["answer"]
    contexts = [
        context["text"]
        for context in response["logs"].get("contexts", [])
    ]

    async def evaluate():
        scores = {
            "context_precision": await context_precision_scorer.ascore(
                user_input=query,
                reference=reference,
                retrieved_contexts=contexts,
            ),
            "faithfulness": await faithfulness_scorer.ascore(
                user_input=query,
                response=answer,
                retrieved_contexts=contexts,
            ),
            "answer_accuracy": await answer_accuracy_scorer.ascore(
                user_input=query,
                response=answer,
                reference=reference,
            ),
        }

        #can't summarize a question, only a summary request
        if row.get("question_type", "").lower() in ("summary", "summarization"):
            scores["summary_score"] = await summarization_scorer.ascore(
                reference_contexts=contexts,
                response=answer,
            )

        return scores

    scores = await evaluate()
    return {
        name: {
            "value": result.value,
            "reason": result.reason,
        }
        for name, result in scores.items()
    }


#experiment part
@experiment()
async def run_experiment():
    output_path = Path(__file__).parent / "results.jsonl"
    cached_results = {}
    if output_path.exists():
        with output_path.open(encoding="utf-8") as output_file:
            for line in output_file:
                result = json.loads(line)
                key = (result["query"], result["grading_notes"])
                cached_results[key] = result

    final_results = []
    for row in load_samples():
        key = (row["query"], row["grading_notes"])
        if key in cached_results:
            print(f"Using cached result: {row['query']}")
            result = cached_results[key]
            response = {
                "answer": result["response"],
                "logs": result["raw_response"],
            }
        else:
            response = rag_client.query(row["query"])
            result = {
                **row,
                "response": response["answer"],
                "raw_response": response["logs"],
                "latency_ms": response["latency_ms"],
            }

        if "ragas_scores" not in result:
            result["ragas_scores"] = await run_metrics(row, response)

        final_results.append(result)

    with output_path.open("w", encoding="utf-8") as output_file:
        for result in final_results:
            output_file.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    asyncio.run(run_experiment())
