# The small Linux systems that tools/run_checks.py runs our checks in.
# Each image is pinned to its fingerprint, so everyone gets the same one:
# docs/engineering/dependency-policy.md

# The version that a build uses, unless the script names another one.
ARG PYTHON=3.15

FROM python:3.11.18-slim@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d AS python-3.11
FROM python:3.12.16-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76 AS python-3.12
FROM python:3.13.18-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f AS python-3.13
FROM python:3.14.11-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 AS python-3.14
FROM python:3.15.3-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a AS python-3.15

# What the tests need: Python and git.
FROM python-${PYTHON} AS tests
RUN apt-get update \
    && apt-get install --yes --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    # The project belongs to you, and git wants to know that's fine.
    && git config --system --add safe.directory /project
# The project can't be written to in here.
ENV PYTHONDONTWRITEBYTECODE=1 RUFF_NO_CACHE=true
WORKDIR /project
USER nobody

# What the other checks need as well: the tools that pyproject.toml
# pins, and the official validator at the same commit as in ci.yml.
FROM tests AS tools
USER root
COPY pyproject.toml /tools/
RUN cd /tools \
    && python -m pip install --no-cache-dir --root-user-action=ignore --group dev --group validator \
    && git init --quiet agentskills \
    && cd agentskills \
    && git fetch --quiet --depth=1 https://github.com/agentskills/agentskills.git \
        f130f348f502d9804278a617f86929846896d2e9 \
    && git checkout --quiet FETCH_HEAD
ENV PYTHONPATH=/tools/agentskills/skills-ref/src
USER nobody
