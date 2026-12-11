# Generative AI - AI Agents Project

Valentina Capocci | Group 10

## Overview

A municipal helpdesk application developed throughout the weekly practical sessions, using local models through Ollama.

The project report, including design decisions, experimental results and limitations, can be found in [DECISIONS.md](DECISIONS.md).

All evaluation evidence is available in the [artifacts](artifacts/) folder.

## Verification

The saved results can be checked without running Ollama.

```bash
python -m project.verify
python -m scripts.score_full_batch --check
python -m scripts.compare_tool_batches
```