# tally

tally counts the words in a text file or standard input, printing the total word count and the most frequent words, with optional JSON output.

## Install

    python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'

## Usage

    .venv/bin/tally [FILE] [--top N] [--json]
