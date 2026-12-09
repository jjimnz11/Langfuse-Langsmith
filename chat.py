"""Terminal común a las cinco etapas del ejercicio."""
import argparse
from contextlib import nullcontext
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver

from grafo import crear_grafo, crear_modelo


def main(etapa=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--etapa", type=int, choices=range(1, 6), default=etapa or 5)
    cli.add_argument("--hilo", default="soporte-a")
    cli.add_argument("--db", type=Path, default=Path(__file__).resolve().parent / "datos" / "soporte.sqlite")
    cli.add_argument("--mensaje", help="Un único turno; después cierra el programa")
    args = cli.parse_args()
    if not args.hilo.strip():
        cli.error("El identificador de conversación no puede estar vacío")
    persistente = args.etapa in (4, 5)
    if persistente:
        args.db.parent.mkdir(parents=True, exist_ok=True)
    contexto = SqliteSaver.from_conn_string(str(args.db)) if persistente else nullcontext(InMemorySaver())
    with contexto as saver:
        grafo = crear_grafo(None if args.etapa == 1 else crear_modelo(), checkpointer=saver,
                            con_herramientas=args.etapa in (3, 5), fijo=args.etapa == 1)
        config = {"configurable": {"thread_id": args.hilo}, "recursion_limit": 16}
        print(f"Etapa {args.etapa} | hilo: {args.hilo} | memoria: {'SQLite' if persistente else 'RAM'}", flush=True)
        while True:
            try:
                texto = args.mensaje if args.mensaje is not None else input("Tú (/salir para cerrar): ")
            except (EOFError, KeyboardInterrupt):
                break
            if texto.strip() == "/salir":
                break
            if not texto.strip():
                if args.mensaje is not None:
                    cli.error("El mensaje no puede estar vacío")
                continue
            estado = grafo.invoke({"messages": [HumanMessage(content=texto)]}, config)
            print("Soporte:", estado["messages"][-1].content, flush=True)
            print("Ruta:", " → ".join(estado["ruta"]), flush=True)
            print(f"Intentos: {estado['tool_count']}/2 | Errores: {estado['errors']}", flush=True)
            if args.mensaje is not None:
                break


if __name__ == "__main__":
    main()
