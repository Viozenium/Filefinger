"""Entry point di Filefinger: avvia la CLI se sono presenti argomenti, altrimenti la GUI."""

import sys


def main() -> int:
    if len(sys.argv) > 1:
        from filefinger.cli import main as cli_main

        return cli_main()

    from filefinger.gui import main as gui_main

    return gui_main()


if __name__ == "__main__":
    sys.exit(main())
