from pathlib import Path
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

def load_single_file (file_path: Path) -> list[Document]:
    """Load a single PDF, TXT, or MD file into LangChain Document Objects"""
    ext = file_path.suffix.lower()

    if ext == ".pdf":
        loader = PyPDFLoader(str(file_path))
        docs = loader.load()
    elif ext in {".txt", ".md"}:
        loader = TextLoader(str(file_path), encoding = "utf-8")
        docs = loader.load()
    else:
        raise ValueError(f"Unsupported file extension '{ext}' for file: {file_path}")

    # Normalize metadata so every chunk/doc downstream has clean source info
    for doc in docs:
        doc.metadata["source"] = file_path.name
        doc.metadata["file_path"] = str(file_path)
        doc.metadata["file_type"] = ext.lstrip(".")

    return docs


def load_documents_from_directory (directory_path: str | Path) -> list[Document]:
    """
    Scan a directory recursively and load all supported documents (.pdf, .txt, .md)
    Args:
        directory_path: Path of the folder containing sample documents.
    Return:
        List of LangChain Document objects with normalize metadata.
    """

    base_dir = Path(directory_path)
    if not base_dir.exists():
        raise FileNotFoundError(f"Document directory does not exist: {base_dir}")

    if not base_dir.is_dir():
        raise NotADirectoryError(f"Expected a directory path, got: {base_dir}")

    all_document: list[Document] = []
    files = sorted(
        p for p in base_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    for file_path in files:
        try:
            loaded_docs = load_single_file(file_path)
            # Skip completely empty/whitespace-only documents
            non_empty_docs = [d for d in loaded_docs if d.page_content and d.page_content.strip()]
            all_document.extend(non_empty_docs)
        except Exception as ex:
            print(f"[Warning] Failed to load '{file_path.name}': {ex}")

    return all_document






































































































