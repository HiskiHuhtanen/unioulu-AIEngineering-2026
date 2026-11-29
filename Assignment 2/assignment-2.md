# General information

Type: Individual assignment
Points:  15
Submission: a short report (2–3 pages), plus your code, test set, and raw responses, as a ZIP file or a link to a public GitHub repository, uploaded in Moodle

# Assignment

It is your first day on the job at a consultancy. Their client, XYZ Inc., has developed a new product: a RAG system.
Here is what you know about the system:

"""
The product is called LiteratureExplorer, a knowledge base on AI Engineering. It was developed to assist developers in learning about AI Engineering. The system uses retrieval-augmented generation (RAG) over a set of scientific articles. To create the system, the company's trainee uploaded documents into an online knowledge base. The trainee then made the knowledge base available through a RAG API (the "endpoint"), and shared the list of documents and the source files with you (see below). The system uses 'Titan Text Embeddings v2' as embedding model and 'Amazon Nova Lite v1:0' for generating the answer.
"""

Before XYZ Inc. proceeds to develop a user interface for this endpoint, they want to know about its quality.
They have asked you to test and evaluate the endpoint, using the Ragas framework: https://www.ragas.io/

First, familiarize yourself with Ragas. Not all Ragas metrics are applicable to this system: part of your task is to decide which ones are.
Then make a plan on how to evaluate the endpoint, and execute the evaluation.

## Resources

You have access to the following resources.

### Source files

XYZ Inc. shared the list of documents with you:
https://docs.google.com/spreadsheets/d/1D5OBPuy1aj7od7OCEr76brFXTEWnvQQrU2Ylq8nagcY/edit?usp=sharing

XYZ Inc. has also made the documents available for download as a ZIP file (>1 GB), if needed:
https://literatureexplorer-sourcefiles.s3.eu-north-1.amazonaws.com/papers.zip

### The endpoint (system under test)

You have read access to the endpoint:

API base URL: https://47renim63tivpbtha5er4p3hqi0yrtwi.lambda-url.eu-north-1.on.aws
API key: 0a578fc1f4d9f1f71c9b9c3bb6aeefb9cbe3f1458a8aef18

The endpoint has two routes:

- `POST /v1/chat/completions` – retrieval + generation (OpenAI-compatible chat completions format)
- `POST /v1/context` – retrieval only (returns the chunks relevant to a query, without generating an answer)

Example for retrieval + generation:
```bash
curl -s -X POST https://47renim63tivpbtha5er4p3hqi0yrtwi.lambda-url.eu-north-1.on.aws/v1/chat/completions \
  -H "Authorization: Bearer 0a578fc1f4d9f1f71c9b9c3bb6aeefb9cbe3f1458a8aef18" \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"What is WOLF?"}]}'
```

Example for retrieval only:
```bash
curl -s -X POST https://47renim63tivpbtha5er4p3hqi0yrtwi.lambda-url.eu-north-1.on.aws/v1/context \
  -H "Authorization: Bearer 0a578fc1f4d9f1f71c9b9c3bb6aeefb9cbe3f1458a8aef18" \
  -H "Content-Type: application/json" \
  -d '{"query":"What is WOLF?"}'
```

Since the first route is OpenAI-compatible, you can also use the `openai` Python package (set `base_url` to the API base URL followed by `/v1`).

Rules for using the endpoint (these apply to the two routes above, not to the Lehmus models below):
- Send at most 2–3 requests in parallel.
- If you receive HTTP 429 (Too Many Requests) or 502, wait a few seconds before retrying. Do not retry immediately in a loop.
- Keep your total below about 1,000 requests to the endpoint, including development and testing. Cache the responses you receive, so you do not need to request them again.
- Stress testing is out of scope. Do not try to overload the endpoint.

### Models for your evaluation (Lehmus AI)

For your evaluation itself (e.g., as LLM-as-a-Judge in Ragas), you can use the following models, hosted by Lehmus AI at the University of Oulu.
These models are only reachable from the university network or via the university VPN. (The endpoint above is reachable from anywhere.)

API base URL (OpenAI-compatible): https://api.lehmus-ai.oulu.fi/v1
API key: cm_api_vzcz6Xk0EhGXNdgELuoI4DZFdk0ded27ToEcOo5MCur

A smaller, faster model:
  Model: Gemma4 26B MoE
  Model ID: wnofibsjlomanbprgbdp

A larger model:
  Model: GPT OSS 120B
  Model ID: azsydsttjnlbfjbgqnwd

An embedding model (for Ragas metrics that need embeddings):
  Model ID: sxnzyzvwqxurdogkfxoe
  Maximum input length: 512 tokens
  Note: this is not the embedding model used by the endpoint.

Examples:
```bash
curl --request POST --url https://api.lehmus-ai.oulu.fi/v1/responses \
  --header 'authorization: Bearer cm_api_vzcz6Xk0EhGXNdgELuoI4DZFdk0ded27ToEcOo5MCur' \
  --header 'content-type: application/json' \
  --data '{"model": "wnofibsjlomanbprgbdp", "input": [{"role": "user", "content": "Why are bananas yellow?"}]}'

curl --request POST --url https://api.lehmus-ai.oulu.fi/v1/embeddings \
  --header 'authorization: Bearer cm_api_vzcz6Xk0EhGXNdgELuoI4DZFdk0ded27ToEcOo5MCur' \
  --header 'content-type: application/json' \
  --data '{"model": "sxnzyzvwqxurdogkfxoe", "input": "Bananas are yellow."}'
```

The two chat models also support the chat completions format (`/v1/chat/completions`), which is what Ragas uses.

Tips for using these models:
- There is no fixed request limit for these models (judge and embedding calls do not count toward the 1,000 endpoint requests), but please use them considerately.
- Use the smaller model for bulk work, and the larger one where quality matters (e.g., as the main judge, or on a subset).
- Limit Ragas' parallelism (e.g., `RunConfig(max_workers=4)`).
- Cache the judge's outputs, and do not rerun evaluations that have already completed.
- Do not leave the evaluation for the last day.

### Keep the API keys secret

The API URLs and API keys must be kept secret. Load them from a `.env` file (or environment variables). Do not hard-code them in your scripts, and never commit the `.env` file to GitHub.

## Important additional info

Lecture 2 distinguished between evaluating (1) the RAG system end-to-end and evaluating (2) the RAG outputs.
In this assignment, you should do both: evaluate the outputs with Ragas, and test the system (e.g., latency, error handling, coverage of the document collection).
Note:
- Evaluation with humans is out of scope (XYZ Inc. did not allocate a budget for this).
- The system is not in use yet, so there are no logs to analyze (e.g., for usage patterns).
- You can only test the system from the outside, through its API (black-box testing). Within these limits, choose tests that tell XYZ Inc. something useful.

# Deliverables

Provide a ZIP file with your report, code, test set and raw responses (or a link to a public GitHub repository).

1. **Report** (PDF or DOCX, at most 3 pages, excluding an optional appendix). Use the template `Evaluation-report.docx`, which has three sections:
   - *Evaluation approach:* a concise summary of the approaches and techniques you implemented (Ragas evaluation of the outputs, and tests of the system), including which Ragas metrics you used and why, how you built your test set, and which models you used (e.g., as judge).
   - *Findings:* your results and the most important problems you found, with concrete examples, and the limits of your own evaluation.
   - *Final verdict and areas to improve:* a brief verdict for XYZ Inc., and prioritised recommendations.

2. **Code** that runs your evaluation, with a `README.md` (for human consumption) explaining how to run the scripts (e.g., which command line parameters to use).

3. **Test set:** the complete test set you used for your evaluation, as a file (e.g., CSV or JSON). For each question, include the question type (if you used types) and, where applicable, the reference answer and the source document it was based on. If you generated questions automatically (e.g., with Ragas), include the final, filtered set you actually used.

4. **Raw responses:** the responses you received from the endpoint (e.g., JSON/JSONL), so your results can be checked without calling the endpoint again.

# Assessment

The report and code are assessed together. We value:
- a sound choice of Ragas metrics for this system, correctly applied, with results you interpret critically (what can your numbers show, and what not?),
- a test set that is not biased toward questions the system finds easy,
- meaningful tests of the system, beyond the Ragas scores,
- concrete, well-justified findings and recommendations for XYZ Inc.,
- reproducibility (code runs, with clear instructions in the README; test set and raw responses are included).
