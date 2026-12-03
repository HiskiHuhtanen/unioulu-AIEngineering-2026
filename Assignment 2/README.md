# RAG evaluation

Run these commands from this folder (`Assignment 2`).

## Setup

Install the requirements:

```powershell
python -m pip install -r requirements.txt
```

Create a `.env` file in the repository root with these variables:

```text
ENDPOINT_BASE_URL=your_RAG_API_base_URL
ENDPOINT_API_KEY=your_RAG_API_key
LEHMUS_API_KEY=your_Lehmus_API_key
LEHMUS_BASE_URL=your_Lehmus_API_base_URL
LEHMUS_SMALL_MODEL_ID=your_small_model_ID
LEHMUS_LARGE_MODEL_ID=your_large_model_ID
```

## Run

Run the RAG endpoint evaluation and save responses and scores to `results.jsonl`:

```powershell
python RagEvaluation.py
```

The evaluation also needs `data/generated_testset.json`, which is included in this folder.

Print score and latency summaries from the saved results:

```powershell
python Results.py
```

