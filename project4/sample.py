"""Benign sample. Count labels in the supplied text and write a summary."""
from collections import Counter
from pathlib import Path

def summarize():
    labels = Path('labels.txt').read_text().splitlines()
    counts = Counter(labels)
    summary = ''.join(f'{k} {counts[k]}\n' for k in sorted(counts))
    Path('summary.txt').write_text(summary)

if __name__ == '__main__':
    summarize()
