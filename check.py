import importlib

for name in ["numpy", "onnxruntime", "tokenizers", "mmh3", "grpc", "jiter",
             "pydantic_core", "httpx", "openai", "qdrant_client", "redis",
             "pypdf", "sqlalchemy"]:
    try:
        importlib.import_module(name)
        print(f"OK       {name}")
    except Exception as error:
        print(f"BLOCKED  {name}  ({type(error).__name__})")