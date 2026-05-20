from main import get_rag_chain
from langsmith import traceable
from langsmith import Client
from openevals.llm import create_llm_as_judge
from openevals.prompts import ANSWER_RELEVANCE_PROMPT
from langsmith.evaluation import evaluate

client = Client()
chain,rerank_retriever=get_rag_chain()
@traceable
def ask_retriever(query):
    docs=rerank_retriever.invoke(query)
    if not docs:
        return "I'm sorry, I cannot find any official documents regarding this."
    response=chain.invoke({"question":query,"context":docs})
    return response

def predict(inputs):
    return {"output":ask_retriever(inputs["question"])}

conciseness_evaluator=create_llm_as_judge(
    prompt=ANSWER_RELEVANCE_PROMPT,
    model="ollama:llama3.1"
)

results=evaluate(
    predict,
    data="Hr_Assistant_Test",
    evaluators=[conciseness_evaluator],
    experiment_prefix="v12"
)
