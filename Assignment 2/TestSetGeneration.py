import os
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ragas.llms import llm_factory
from ragas.embeddings import embedding_factory
from ragas.testset import TestsetGenerator
from ragas.run_config import RunConfig

#Writing stuff by hand takes longs, so let's have ragas generate a test set
#https://docs.ragas.io/en/stable/getstarted/rag_testset_generation/?utm_source=chatgpt.com#knowledgegraph-creation
#find papers
#load papers
#process papers

load_dotenv()

SCRIPT_DIR = Path(__file__).resolve().parent
PAPERS_DIR = SCRIPT_DIR / "papers"
DATA_DIR = SCRIPT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base",
    chunk_size=350,
    chunk_overlap=50,
    add_start_index=True
)

chunks = []
pdf_files = sorted(PAPERS_DIR.rglob("*.pdf"))
print(f"Found {len(pdf_files)} PDFs")
if not pdf_files:
    raise FileNotFoundError(f"No PDFs found in {PAPERS_DIR.resolve()}")

for pdf_path in pdf_files:
    pages = PyMuPDFLoader(str(pdf_path)).load()

    for page in pages:
        if not page.page_content.strip():
            continue

        page.metadata["source_document"] = pdf_path.name
        chunks.extend(splitter.split_documents([page]))

print(f"Extracted {len(chunks)} text chunks")
if not chunks:
    raise ValueError("No text chunks extracted from PDFs")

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

embeddings = embedding_factory(
    provider="openai",
    model=os.environ["LEHMUS_EMBEDDING_MODEL_ID"],
    client=lehmus_client,
)

generator = TestsetGenerator(
    llm=small_llm,
    embedding_model=embeddings,
)

testset = generator.generate_with_chunks(
    chunks=chunks,
    testset_size=50,
    run_config=RunConfig(max_workers=4)
)

with open(DATA_DIR / "generated_testset.json", "w", encoding="utf-8") as f:
    json.dump(testset.to_list(), f, ensure_ascii=False, indent=2)

testset.to_pandas().to_csv(
    DATA_DIR / "generated_testset.csv",
    index=False
)
print("Test set saved")