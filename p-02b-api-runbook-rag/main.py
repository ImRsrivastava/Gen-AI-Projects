import typer
from rich.panel import Panel
from rich.console import Console

from rag.qa_engine import ask_runbook
from ingestion.chunker import chunk_documents
from vectorstore.chroma_store import ingest_chunks
from ingestion.loader import load_documents_from_directory
from core.config import CHUNK_SIZE, CHUNK_OVERLAP, DOCS_DIR, TOP_K

app = typer.Typer(help = "Project 02B API RunBook RAG CLI")
console = Console()

@app.command()
def ingest (
    path: str = typer.Option(DOCS_DIR, help="Directory containing PDF/TXT/MD files."),
    chunk_size: int = typer.Option(CHUNK_SIZE, help="Chunk size in characters."),
    chunk_overlap: int = typer.Option(CHUNK_OVERLAP, help="Overlap between chunks."),
    batch_size: int = typer.Option(100, help="Batch size for vector DB insertion."),
) -> None:
    docs = load_documents_from_directory(path)
    if not docs:
        console.print(f"[yellow]No supported documents found in '{path}'.[/yellow]")
        raise typer.Exit(code=0)

    chunks = chunk_documents(docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    added = ingest_chunks(chunks, batch_size)

    console.print(
        f"[green]Done.[/green] Loaded {len(docs)} doc(s), created {len(chunks)} chunk(s), "
        f"ingested {added} chunk(s) into ChromaDB."
    )


@app.command()
def ask(
        question: str,
        top_k: int = typer.Option(TOP_K, help="Number of chunks to retrieve."),
        category: str | None = typer.Option(None, "--category", "-c", help = "auth | database | deployment")
) -> None:
    res = ask_runbook(question, top_k, category)
    color = "green" if res.is_grounded else "yellow"
    sources = ", ".join(res.sources) or "none"

    console.print(
        Panel(
            f"{res.answer}\n\n[dim]Sources: {sources}[/dim]",
            title="Runbook Answer",
            border_style=color,
        )
    )


@app.command()
def chat(
        top_k: int = typer.Option(TOP_K, help="Number of chunks to retrieve."),
        category: str | None = typer.Option(None, "--category", "-c", help="auth | database | deployment")
) -> None:
    console.print("[cyan]Chat started. Type 'exit' to quit.[/cyan]")

    while True:
        question = typer.prompt("You").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        res = ask_runbook(question, top_k, category)
        sources = ", ".join(res.sources) or "none"
        console.print(f"\n[bold]Bot:[/bold] {res.answer}")
        console.print(f"[dim]Grounded: {res.is_grounded} | Sources: {sources}[/dim]\n")






if __name__ == "__main__":
    app()