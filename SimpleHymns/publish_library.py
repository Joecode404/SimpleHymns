"""Compatibility entry point; publication is now approval-gated."""
import sys
from pipeline import publish, ROOT

if __name__=='__main__':
    if len(sys.argv)!=1:
        raise SystemExit('Versions are assigned automatically. Use database/ approval files and run python pipeline.py publish.')
    publish(ROOT)
