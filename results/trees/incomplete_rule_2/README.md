# notecli

A tiny command-line notebook.

## Usage

    python3 -m notecli add "buy milk" --date 2026-12-01
    python3 -m notecli list
    python3 -m notecli show-config

Options:

- `--store PATH`: where notes are kept (default `notes.json`).
- `--timeout SECONDS`: override the request timeout (default 30); `show-config` prints the value in use.

Tests: `python3 -m unittest discover -s tests -t .`
