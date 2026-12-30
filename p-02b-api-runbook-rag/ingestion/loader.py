from pathlib import Path
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

SUPPORT_EXTENSION = {".md", ".txt", ".pdf"}

def infer_category (file_name: str) -> str:
    file_name = file_name.lower()
    extension = Path(file_name).suffix.lower()
    name = file_name.removesuffix(extension)

    if name == "auth_runbook":
        return "auth"
    if name == "database_runbook":
        return "database"
    if name == "deployment_runbook":
        return "deployment"
    return "others"


def load_single_document (file_path: Path) -> list[Document]:
    """Load a single RunBook Document file into LangChain Document Object."""
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        pdf_loader = PyPDFLoader(str(file_path))
        docs = pdf_loader.load()
    elif extension in {".md", ".txt"}:
        txt_loader = TextLoader(str(file_path), encoding = "utf-8")
        docs = txt_loader.load()
    else:
        raise ValueError(f"Unsupported file extension '{extension}' for file: {file_path}")

    for doc in docs:
        doc.metadata["source"] = file_path.name
        doc.metadata["file_path"] = str(file_path)
        doc.metadata["file_type"] = extension.lstrip(".")
        doc.metadata["category"] = infer_category(file_path.name)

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

    all_documents: list[Document] = []
    files = sorted(
        p for p in base_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORT_EXTENSION
    )

    for file_path in files:
        try:
            loaded_doc = load_single_document(file_path)
            non_empty_doc = [d for d in loaded_doc if d.page_content and d.page_content.strip()]
            all_documents.extend(non_empty_doc)
        except Exception as ex:
            print(f"[Warning] Failed to load '{file_path.name}': {ex}")

    return all_documents
















































