<<<<<<< HEAD
from pathlib import Path
from llama_index.core import SimpleDirectoryReader
from helpers import lexical_answer, sample_documents

folder = Path(__file__).resolve().parents[1] / "data" / "policies"
files = sorted(str(path) for path in folder.glob("*.txt"))
documents = SimpleDirectoryReader(
    input_files=files, encoding="utf-8", errors="strict"
).load_data()
if len(documents) <= 3:    
    print("문서 수:", len(documents))
    for document in documents:
        print(document.metadata.get("file_name"), document.text[:60])
else:
    print("파일 개수가 초과했습니다.")


documents = sample_documents()
result = lexical_answer(documents, "반품 기한")
print(result["answer"])
print([source["name"] for source in result["sources"]])
unknown = lexical_answer(documents, "화성 중력")
=======
from pathlib import Path
from llama_index.core import SimpleDirectoryReader
from helpers import lexical_answer, sample_documents

folder = Path(__file__).resolve().parents[1] / "data" / "policies"
files = sorted(str(path) for path in folder.glob("*.txt"))
documents = SimpleDirectoryReader(
    input_files=files, encoding="utf-8", errors="strict"
).load_data()
if len(documents) <= 3:    
    print("문서 수:", len(documents))
    for document in documents:
        print(document.metadata.get("file_name"), document.text[:60])
else:
    print("파일 개수가 초과했습니다.")


documents = sample_documents()
result = lexical_answer(documents, "반품 기한")
print(result["answer"])
print([source["name"] for source in result["sources"]])
unknown = lexical_answer(documents, "화성 중력")
>>>>>>> f35a506f6b8fd87307d6dd5368b1f6ca6313576c
print(unknown["answer"])