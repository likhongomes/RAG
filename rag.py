import requests
import numpy as np
from pathlib import Path
from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

URI = "http://localhost:7687"
OLLAMA = 'http://localhost:11434'
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"

driver = GraphDatabase.driver("bolt://localhost:/7687", 
                             auth=(os.environ["NEO4J_USERNAME"],
                                   os.environ["NEO4J_PASSWORD"]))

def create_index():
    with driver.session() as session:
        #### Uncomment this line if you have to drop the DB
        # session.run(
        #     """DROP INDEX chunk_embeddings IF EXISTS;"""
        # ).consume()
        session.run(
            """
                CREATE VECTOR INDEX chunk_embeddings IF NOT EXISTS
                FOR (c:Chunk)
                ON (c.embedding)
                OPTIONS {
                    indexConfig: {
                        `vector.dimensions`:768,
                        `vector.similarity_function`: 'cosine'
                    }
                }
            """
        ).consume()
        session.run("CALL db.awaitIndexes(60)").consume()



def index_documents():
    with driver.session() as session:
        for file in Path("docs").glob("*.md"):
            chunks = [
                p.strip()
                for p in file.read_text(
                    encoding="utf-8"
                ).split("\n\n")
                if p.strip()
            ]

            if not chunks:
                continue

            vectors = embed(chunks)

            for i, (chunk, vector) in enumerate(
                zip(chunks, vectors)
            ):
                session.run(
                    """
                        MERGE (d:Document {name: $filename})
                        MERGE (c:Chunk {id: $id})

                        SET c.text = $text,
                            c.embedding = $embedding

                        MERGE (d)-[:CONTAIN]->(c)
                    """,
                    filename=file.name,
                    id=f"{file.name}:{i}",
                    text=chunk,
                    embedding=vector.tolist()
                ).consume()

def embed(texts):
    r = requests.post(f"{OLLAMA}/api/embed", json={"model":EMBED_MODEL, "input": texts})
    return np.array(r.json()["embeddings"])

def ask_llm(prompt):
    r = requests.post(f"{OLLAMA}/api/chat", json={
        "model": CHAT_MODEL, "stream":False,
        "messages": [{"role":"user", "content":prompt}]
    })
    return r.json()["message"]["content"]

chunks = []
for file in Path("docs").glob("*.md"):
    chunks += [p.strip() for p in file.read_text(encoding="utf-8").split("\n\n") if p.strip()]

chunk_vectors = embed(chunks)

def retrieve(question, k=3):
    q = embed([question])[0]

    with driver.session() as session:
        results = session.run(
            """
            CALL db.index.vector.queryNodes(
                'chunk_embeddings', $k, $embedding
            )
            YIELD node, score
            RETURN node.text AS text, score
            ORDER BY score DESC
            """, k=k, embedding=q
        )

        return [record['text'] for record in results]

    # scores = chunk_vectors @ q / (np.linalg.norm(chunk_vectors, axis=1) * np.linalg.norm(q))
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]

create_index()
index_documents()

while True:
    question = input("Ask: ")
    context = "\n\n".join(retrieve(question))
    prompt = f"""Answer the question using only the context below. 
    If the answer isn't in the context, say I don't know.
    
    Context:
    {context}

    Question: {question}"""

    print("\n"+ ask_llm(prompt) + "\n")
