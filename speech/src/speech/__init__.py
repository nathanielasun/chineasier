"""The pronunciation scoring service, which the Rust core and the pipeline start as a child
process and speak to in one JSON message per line.

`docs/architecture/06-pronunciation-scoring.md` specifies it. It runs on Python 3.14, apart
from the pipeline's 3.15, and the two never meet: the pipeline starts its service.
"""
