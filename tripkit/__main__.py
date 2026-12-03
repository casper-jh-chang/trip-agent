"""`python -m tripkit <command>`: the same as `trip`, for shells where neither bin/trip nor the pip
`trip` command is on hand (e.g. Windows without an activated venv)."""
from .cli import main

main()
