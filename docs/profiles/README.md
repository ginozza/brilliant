# Profiles

| ID | Purpose | Initial workflow |
|---|---|---|
| engineering | Software and systems | explore |
| ai-ml | Models and evaluation | evaluate |
| founder | Entrepreneurship | idea |
| operations | Operations and business | profitability |
| creator-studio | Video | storyboard |
| personal-finance | Personal budgeting | budget |
| research-lab | Research | literature |
| productivity | Planning | weekly |
| design-studio | Brand, UI, and visual direction | system |
| automation | Workflows and events | automate |

Check the effective contract with `brilliant profiles inspect engineering`. List workflows with `brilliant workflows list`. Design and strategy workflows are specialized instructions for generating proposals with a model or guiding manual work. Domain commands can be used even when the profile is not active.

Try `brilliant profiles register stats examples/profile.json`, `brilliant profiles install stats`, and `brilliant profiles enable stats`. The manifest defines agents as name and objective separated by a pipe (`|`), and flows as identifier, comma-separated zero-based agent indexes, and objective. Only `read-context` is granted. `dependencies` with PEP 440 constraints, `conflicts`, and `compatibility` for the Brilliant version are supported. Names and flows must be unique. Disabling a profile with `brilliant profiles disable stats` excludes it from runs. `brilliant --approve profiles remove stats` removes its skill while keeping the registry entry. Dependent projects prevent removal.
