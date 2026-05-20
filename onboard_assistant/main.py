import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_classic.retrievers.multi_query import MultiQueryRetriever
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_community.document_compressors import FlashrankRerank
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser 

# loading env variables
load_dotenv()

def get_rag_chain():
    """
    initialize the full advanced rag
    args: none
    return: tuple(chain,rerank_retriever)
    """
    
    # llm setup
    llm = ChatOllama(model="llama3.1", temperature=0)

    # data loading
    loader= PyPDFDirectoryLoader("./data")
    pdf_docs=loader.load()
    # wiki_doc = WikipediaLoader(query="Microsoft", load_max_docs=2).load()
    # chart_doc = UnstructuredImageLoader("./chart.png").load()
    all_docs = pdf_docs

    # splitting
    text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=200)
    chunks = text_splitter.split_documents(all_docs)

    #vector store
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
    vector_store = Chroma.from_documents(chunks, embeddings)

    #advanced retrievel
    mq_retriever = MultiQueryRetriever.from_llm(
        retriever=vector_store.as_retriever(search_kwargs={"k": 5}),
        llm=llm
    )
    
    compressor = FlashrankRerank(model="ms-marco-MultiBERT-L-12")
    rerank_retriever = ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=mq_retriever
    )

    # prompt+chain
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a professional HR Assistant. Answer the question based ONLY on the provided context.
If the answer is not contained related to the context, exactly say: 
"I am sorry, but I do not have information regarding this in the company policies."""),
        ("user", "Question: {question} \nContext: {context}")
    ])

    chain = prompt | llm | StrOutputParser()

    return chain,rerank_retriever


if __name__ == "__main__":
    chain, rerank_retriever = get_rag_chain()
    
    while True:
        query = input("\nEnter your question (type 'exit' to quit): ")
        if query.lower() == "exit":
            break
            
        docs = rerank_retriever.invoke(query)
        
        response = chain.invoke({"question": query, "context": docs})
        print(f"\nResponse: \n{response}")