samples = [
    #----------------------------#
    #CURRENT QUESTION AMOUNT: 16
    #GOAL: X => 50
    #----------------------------#
    {
        "query": "What is Multi-Head Attention?",
        "grading_notes": "Multi-Head Attention is a mechanism that consists of several attention heads running in parallel",
        "category": "Fundamentals",
        "source_document": "Attention Is All You Need (https://arxiv.org/abs/1706.03762)",
        "question_type": "fact",
    },
    {
        "query": "What architectural mechanism does the Transformer use instead of recurrence and convolutions?",
        "grading_notes": "The Transformer is based entirely on self-attention mechanisms. It dispenses with recurrence and convolutions by using attention to model global relationships between input and output positions.",
        "category": "Fundamentals",
        "source_document": "Attention Is All You Need (https://arxiv.org/abs/1706.03762)",
        "question_type": "fact",
    },
    {
        "query": "What is the most common agent evaluation metric?",
        "grading_notes": "The most common agent evaluation metric is accuracy, which measures the percentage of correct responses or actions taken by the agent in a given task or environment.",
        "category": "Fundamentals",
        "source_document": "AI Agents That Matter (https://arxiv.org/abs/2407.01502)",
        "question_type": "fact",
    },
    {
        "query": "What is Kimi K2.5?",
        "grading_notes": "Kimi K2.5 is an open-source multimodal agentic model focused on advancing general agentic intelligence through joint optimization of text and vision.",
        "category": "Fundamentals",
        "source_document": "Kimi K2.5: Visual Agentic Intelligence (https://arxiv.org/abs/2602.02276)",
        "question_type": "fact",
    },
    {
        "query": "What's the main driver of ReAct's performance?",
        "grading_notes": "The paper finds that ReAct performance is driven mainly by the similarity between the example tasks in the prompt and the query. The authors argue that approximate retrieval of similar examples, rather than the reasoning traces themselves, explains much of the observed performance.",
        "category": "Prompt Engineering/Context Engineering",
        "source_document": "On the Brittle Foundations of ReAct Prompting for Agentic Large Language Models (https://arxiv.org/abs/2405.13966)",
        "question_type": "fact",
    },
    {
        "query": "How does ReAct combine reasoning and acting?",
        "grading_notes": "ReAct interleaves verbal reasoning traces with task-specific actions. This lets the model create and adjust plans while interacting with external environments such as Wikipedia to gather information.",
        "category": "Prompt Engineering/Context Engineering",
        "source_document": "ReAct: Synergizing Reasoning and Acting in Language Models (https://arxiv.org/abs/2210.03629)",
        "question_type": "fact",
    },
    {
        "query": "Why should agent benchmarks consider cost as well as accuracy?",
        "grading_notes": "Accuracy-only benchmarks can encourage researchers to develop extremely complex or costly agents. Benchmarks should control and report inference cost and jointly optimize accuracy and cost, rather than letting repeated calls or expensive architectures win leaderboards without a cost constraint.",
        "category": "Evaluating Agents",
        "source_document": "AI Agents That Matter (https://arxiv.org/abs/2407.01502)",
        "question_type": "fact",
    },
    {
        "query": "How does Reflexion improve language agents across attempts?",
        "grading_notes": "Reflexion converts feedback from a prior attempt into verbal self-reflection. The agent stores this reflective text and uses it as episodic memory to improve its decisions in later attempts instead of updating model weights.",
        "category": "Building Agents",
        "source_document": "Reflexion: Language Agents with Verbal Reinforcement Learning (https://arxiv.org/abs/2303.11366)",
        "question_type": "fact",
    },
    {
        "query": "What does the Sufficient Context lens require from a RAG system?",
        "grading_notes": "The Sufficient Context lens asks whether the retrieved context contains enough information to answer the user question. A RAG system should distinguish sufficient from insufficient context and avoid making unsupported claims when the retrieved evidence is inadequate.",
        "category": "Retrieval-Augmented Generation",
        "source_document": "Sufficient Context: A New Lens on Retrieval Augmented Generation Systems (https://openreview.net/forum?id=Jjr2Odj8DJ)",
        "question_type": "fact",
    },
    {
        "query": "What are three major categories of failure in multi-agent LLM systems?",
        "grading_notes": "The paper identifies failures in system design and specification, coordination and inter-agent misalignment, and termination or verification of the collaborative process. These can include unclear agent roles, contradictory information or goals, and failure to stop or detect that a task is complete.",
        "category": "Building Agents",
        "source_document": "Why Do Multi-Agent LLM Systems Fail? (https://arxiv.org/abs/2503.13657)",
        "question_type": "fact",
    },
    {
        "query": "What is the purpose of DSPy?",
        "grading_notes": "DSPy is a framework for representing language model pipelines as declarative modules instead of brittle manual prompts. It can compile and optimize the pipeline using training examples and evaluation feedback.",
        "category": "AI Agent Frameworks",
        "source_document": "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines (https://arxiv.org/abs/2310.03714)",
        "question_type": "fact",
    },
    {
        "query": "Summarize the central design principle of Anthropic's guide to building effective agents.",
        "grading_notes": "Build only the level of autonomy and complexity the task requires. Prefer simple, composable workflows when possible, and use autonomous agents mainly for open-ended tasks that need repeated iteration and tool use.",
        "category": "Building Agents",
        "source_document": "Building effective agents (https://www.anthropic.com/engineering/building-effective-agents)",
        "question_type": "summary",
    },
    {
        "query": "How does SelfCompact decide when to compact an agent's context, and what benefit does the paper report?",
        "grading_notes": "SelfCompact gives the model a compaction tool and a rubric for when to use it, such as after a subtask is resolved or the trajectory is converging, and when not to use it, such as during a derivation. The paper reports that it can match or exceed fixed-interval summarization at lower token cost.",
        "category": "Building Agents",
        "source_document": "Self-Compacting Language Model Agents (https://arxiv.org/abs/2606.23525)",
        "question_type": "fact",
    },
    {
        "query": "What are ethical concerns about the malicious use of advanced AI assistants?",
        "grading_notes": "Potential malicious uses include cyberattacks, interference in elections, and spreading misinformation.",
        "category": "Ethics",
        "source_document": "The Ethics of Advanced AI Assistants (https://arxiv.org/abs/2404.16244)",
        "question_type": "fact",
    },
    {
        "query": "What risk does Prompt Infection create in multi-agent systems, and what mitigation do the authors propose?",
        "grading_notes": "Prompt Infection is a prompt-injection attack in which malicious prompts can replicate across interconnected agents, potentially spreading silently and causing harms such as data theft, scams, misinformation, or system-wide disruption. The authors propose LLM Tagging, used with existing safeguards, to mitigate its spread.",
        "category": "Challenges: Safety and Security",
        "source_document": "Prompt Infection: LLM-to-LLM Prompt Injection within Multi-Agent Systems (https://arxiv.org/abs/2410.07283)",
        "question_type": "fact",
    },
    {
        "query": "How are agent skills tested and benchmarked?",
        "grading_notes": "Agent skills are benchmarked with different test sets to see how well they handle different tasks. In a paper, a benchmark called 'SkillsBench' was developed. It consists of different tasks across 8 domains, it showcases how different models perform with different Skills.",
        "category": "Evaluating agents",
        "source_document": "SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks (https://arxiv.org/abs/2602.12670)",
        "question_type": "fact",
    }
]
