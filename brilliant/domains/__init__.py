"""Domain-specific CLI commands for Brilliant."""

from . import automation, business, finance, research, tasks


def register(subparsers) -> None:
    for name, module, description in [
        ("finance", finance, "Personal finance in COP"),
        ("business", business, "Business plans, clients, and profitability"),
        ("research", research, "Research notebook and references"),
        ("tasks", tasks, "Tasks, calendar, and learning"),
        ("automation", automation, "Scheduling, events, and webhooks"),
    ]:
        parser = subparsers.add_parser(name, help=description)
        parser.add_argument(
            "--space", default="default", help="Independent data space"
        )
        module.register(parser.add_subparsers(required=True))
