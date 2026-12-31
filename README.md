# Portfolio Audit

A lightweight Python CLI for reviewing public GitHub repository metadata before sharing a technical portfolio. It uses the GitHub REST API to list repository descriptions, topics, detected licenses, default branches, forks and archived repositories.

## Usage

Python 3.9+; no third-party dependencies, token or account access required.

```sh
python portfolio_audit.py borhanibarbod
python portfolio_audit.py borhanibarbod --json
python -m unittest -v
```

The tool only sends read requests to `api.github.com`. It does not modify repositories, inspect private repositories, store credentials, or change account settings. GitHub's unauthenticated API rate limit applies. Missing license metadata means the API did not detect a license; it does not establish legal status. Metadata is not a code quality or security assessment.
