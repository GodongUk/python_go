import argparse
from llama_index.core import Settings, VectorStoreIndex
from helpers import make_models, sample_documents

parser = argparse.ArgumentParser()
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
llm, embed = make_models("live" if args.live else "demo")
Settings.llm = llm
Settings.embed_model = embed
index = VectorStoreIndex.from_documents(sample_documents())
engine = index.as_query_engine(similarity_top_k=1)
answer = engine.query("반품 기한은?")
print(str(answer))
print("실제 API" if args.live else "모의 연결 검사")
