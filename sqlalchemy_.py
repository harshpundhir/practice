from sqlalchemy import create_engine, text
import pandas as pd
from openai import OpenAI
from tqdm import tqdm
client = OpenAI()

DATABASE_URL = "postgresql+psycopg://postgres:harsh@localhost:5432/regai_vector"
engine = create_engine(DATABASE_URL)


def get_embedding(text,pg_format=False):
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-large"
    )
    if not pg_format:
        return response.data[0].embedding
    else:
        embedding_str = "[" + ", ".join(str(x) for x in response.data[0].embedding) + "]"
        return embedding_str

input_ = 'country'
base_query = """SELECT term FROM workbench_definitions WHERE term ILIKE '{input}%'"""

input_query = """
SELECT data_requirement FROM workbench_project_results LIMIT 20;
"""

query1 = """
SELECT term,similarity(term, {input}) AS sim
FROM workbench_definitions
WHERE term % {input}
ORDER BY sim DESC;""" # input - 'date'

query_lev = """SELECT term, levenshtein(term, {input}) AS lev
FROM workbench_definitions
WHERE levenshtein(term, {input}) < 5
ORDER BY lev ASC;
""" 

query_embedding_cosine = """
    SELECT term, ABS(embedding <#> '{embedding_str}') AS distance
    FROM workbench_definitions
    ORDER BY distance DESC
    LIMIT 30; 
    """ # computes cosine similarity magnitude, larger the similarity, more similar the vectors

query_embedding_euclidean = """
    SELECT term,embedding <=> '{embedding_str}' AS distance 
    FROM workbench_definitions
    ORDER BY distance ASC
    LIMIT 30;
    """  # computes euclidean distance between two vectors, smaller the distance, more similar the vectors

hybrid_query = """
    WITH trgm AS (
        SELECT term, similarity(term, '{input}') AS score
        FROM workbench_definitions
        WHERE similarity(term, '{input}') > 0.4
    ),
    embedding AS (
    SELECT term, ABS(embedding <#> '{embedding_str}') AS score
    FROM workbench_definitions
    WHERE ABS(embedding <#> '{embedding_str}') > 0.5
        ),
    combined AS (
    SELECT term, score FROM trgm
    UNION ALL
    SELECT term, score FROM embedding
    )
    SELECT term, MAX(score) AS best_score
    FROM combined
    GROUP BY term
    ORDER BY best_score DESC;
"""
input_list = [
    "date",
    "Amount due at the legal final maturity date",
    "Default status of the entity",
    "City real estate",
    "Cash and cash equivalents at most recent reported figures",
    "Date of performing status",
    "Date of initiation of legal proceedings counterparty (LE)",
    "Date of previous fiscal year financial statements that were used for the previous internal rating",
    "Default status of the instrument",
    "Debt yield",
    "Performing status"
]

with engine.connect() as connection:
    inp = connection.execute(text(input_query)).fetchall()
    inp = ['Date']
    # print(inp)
    results = pd.DataFrame()
    for term in tqdm(input_list, total=len(inp)):
        input_ = term#[0]
        # Example: Query all rows from a table called "my_table"
        result_base = pd.DataFrame(connection.execute(text(base_query.format(input=input_))).fetchall())
        # rename term to term_base
        # print(result_base)
        if not result_base.empty:
            result_base.columns = ['term_base']
        # print(result_base)
        result_trgm = pd.DataFrame(connection.execute(text(query1.format(input=f"'{input_}'"))).fetchall())
        if not result_trgm.empty:
            result_trgm.columns = ['term_trgm', 'trgm_sim']    
        result_lev = pd.DataFrame(connection.execute(text(query_lev.format(input=f"'{input_}'"))).fetchall())
        if not result_lev.empty:
            result_lev.columns = ['term_lev', 'lev']
        result_embed_e = pd.DataFrame(connection.execute(text(query_embedding_euclidean.format(embedding_str=get_embedding(input_,pg_format=True)))).fetchall())
        if not result_embed_e.empty:
            result_embed_e.columns = ['term_embed_e', 'euclidean_dist']
        result_embed_c = pd.DataFrame(connection.execute(text(query_embedding_cosine.format(embedding_str=get_embedding(input_,pg_format=True)))).fetchall())
        if not result_embed_c.empty:
            result_embed_c.columns = ['term_embed_c', 'cosine_dist']
        result_hybrid = pd.DataFrame(connection.execute(text(hybrid_query.format(input=input_, embedding_str=get_embedding(input_,pg_format=True)))).fetchall())
        if not result_hybrid.empty:
            result_hybrid.columns = ['term_hybrid', 'score']
        # print(result_embed)
        # join the two dataframes horizontally
        result = pd.concat([result_hybrid], axis=1)
        # result = pd.concat([result_base, result_trgm, result_lev, result_embed_e, result_embed_c], axis=1)
        # in result add column - input term - input_
        result['input_term'] = input_
        results = pd.concat([results, result], axis=0)
        
    results.to_csv('resultsample_hybrid2.csv', index=False)
        

# solution - trgm similarity threshold - 0.4, cosine similarity threshold - 0.45, remove duplicates
    
def generate_and_store_embeddings():
    """
    Fetch rows that need embeddings (e.g., where embedding IS NULL),
    compute embeddings, and store them.
    """
    with engine.begin() as conn:
        # Fetch rows that don't have an embedding yet (or fetch all, if you prefer)
        rows = conn.execute(
            text("SELECT definition_id, term FROM workbench_definitions WHERE embedding IS NULL")
        ).fetchall()

        for row in tqdm(rows, total=len(rows)):
            row_id, term = row[0], row[1]

            # Get the embedding for the term
            embedding_vector = get_embedding(term)

            # Convert the Python list of floats to a string in pgvector's bracketed format
            # e.g. [0.123, 0.456, ...]
            embedding_str = "[" + ", ".join(str(x) for x in embedding_vector) + "]"

            # Update the row with the embedding
            conn.execute(
                text("UPDATE workbench_definitions SET embedding = :embedding WHERE definition_id = :definition_id"),
                {"embedding": embedding_str, "definition_id": row_id}
            )

        # The context manager with engine.begin() will commit if all goes well
# def store_embedding
# close the connection
# generate_and_store_embeddings()
connection.close()