"""Domain-specific CLI commands for Brilliant."""

from . import automation, business, finance, research, tasks


def register(subparsers) -> None:
    for name, module, description in [
        ("finance", finance, "Finanzas personales en COP"),
        ("business", business, "Planes de negocio, clientes y rentabilidad"),
        ("research", research, "Cuaderno de investigación y referencias"),
        ("tasks", tasks, "Tareas, calendario y aprendizaje"),
        ("automation", automation, "Programación, eventos y webhooks"),
    ]:
        parser = subparsers.add_parser(name, help=description)
        parser.add_argument(
            "--space", default="default", help="Espacio de datos independiente"
        )
        module.register(parser.add_subparsers(required=True))
