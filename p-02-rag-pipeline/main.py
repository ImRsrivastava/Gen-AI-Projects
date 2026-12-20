import typer
from rich.console import Console
from rich.panel import Panel

from core.config import CHUNK_OVERLAP, CHUNK_SIZE, DOCS_DIR, TOP_K
from ingestion.chunker import chunk_documents
from ingestion.loader import load_documents_from_directory
from rag.qa_engine import answer_question
from vectorstore.chroma_store import ingest_chunks

app = typer.Typer(help="Project 02: CLI RAG Document Q&A Engine")
console = Console()


@app.command()
def ingest(
    docs_dir: str = typer.Option(DOCS_DIR, help="Directory containing PDF/TXT/MD files."),
    chunk_size: int = typer.Option(CHUNK_SIZE, help="Chunk size in characters."),
    chunk_overlap: int = typer.Option(CHUNK_OVERLAP, help="Overlap between chunks."),
    batch_size: int = typer.Option(100, help="Batch size for vector DB insertion."),
) -> None:
    """Load documents, split into chunks, and persist embeddings into ChromaDB."""
    docs = load_documents_from_directory(docs_dir)
    if not docs:
        console.print(f"[yellow]No supported documents found in '{docs_dir}'.[/yellow]")
        raise typer.Exit(code=0)

    chunks = chunk_documents(docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    added = ingest_chunks(chunks, batch_size=batch_size)

    console.print(
        f"[green]Done.[/green] Loaded {len(docs)} doc(s), created {len(chunks)} chunk(s), "
        f"ingested {added} chunk(s) into ChromaDB."
    )


@app.command()
def ask(
    question: str = typer.Argument(..., help="Question to ask against ingested docs."),
    top_k: int = typer.Option(TOP_K, help="Number of chunks to retrieve."),
    source: str | None = typer.Option(None, help="Optional filename filter (e.g. policy.md)."),
) -> None:
    """Ask a single grounded question and print answer + citations."""
    result = answer_question(question=question, top_k=top_k, source_filter=source)
    sources_str = ", ".join(result.sources) if result.sources else "None"

    body = (
        f"{result.answer}\n\n"
        f"[bold]Grounded:[/bold] {result.is_grounded}\n"
        f"[bold]Sources:[/bold] {sources_str}"
    )
    console.print(Panel(body, title="RAG Answer", expand=False))


@app.command()
def chat(
    top_k: int = typer.Option(TOP_K, help="Number of chunks to retrieve."),
    source: str | None = typer.Option(None, help="Optional filename filter (e.g. policy.md)."),
) -> None:
    """Start an interactive CLI Q&A loop over ingested documents."""
    console.print("RAG CLI started. Type 'exit', 'quit', or 'bye' to stop.\n")

    while True:
        try:
            question = input("Question: ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\nGood Bye 👋")
            break

        if not question:
            continue

        if question.lower() in {"exit", "bye", "quit"}:
            console.print("Good Bye 👋")
            break

        result = answer_question(question=question, top_k=top_k, source_filter=source)
        console.print(f"\n[bold cyan]Answer:[/bold cyan] {result.answer}")
        console.print(f"[dim]Grounded: {result.is_grounded}[/dim]")
        if result.sources:
            console.print(f"[dim]Sources: {', '.join(result.sources)}[/dim]")
        console.print()


if __name__ == "__main__":
    app()