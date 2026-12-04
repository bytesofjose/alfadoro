# Contributing

Solo-maintainer project. Small, focused pull requests only.

## How to contribute

1. Open an issue first describing the change and its proof.
2. Fork, branch off `main`, keep the diff to one concern.
3. Run the gate: `.venv/bin/python -m pytest` (80% coverage enforced).
4. Follow the code rules: no code comments, no hardcoded values
   (tunables go to args or env), keep the `run` exit contract
   (0 finish / 1 quit / 2 usage / 3 skip) intact for `tb`.
5. Open the PR with `Fixes: #N`, commands run, and observed output.

## Install for development

```sh
./install.sh --yes
.venv/bin/python -m pip install pytest pytest-cov
.venv/bin/python -m pytest
```
