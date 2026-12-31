# Purple Team Automation Lab

[Objectif et contribution](https://haitamgit.github.io/cybersecurity-learning-portfolio/01-Laboratoires/Purple-Team/Contribution.html) · [Résultats et figures](https://haitamgit.github.io/cybersecurity-learning-portfolio/01-Laboratoires/Purple-Team/index.html) · [Rapport PDF](https://haitamgit.github.io/cybersecurity-learning-portfolio/01-Laboratoires/Purple-Team/Rapport.pdf)

Replay synthetic Windows and Linux event batches against two rule profiles and persist results in SQLite.

## Run locally

Requires Python 3.12 or later. No Python dependencies are required.
Run **python app.py** from this repository and open <http://127.0.0.1:8101>.
Stop the foreground server with Ctrl+C. Run **python -m unittest -v** to test.

## Architecture

~~~mermaid
flowchart LR
    Browser -->|localhost HTTP| App[Python application]
    App --> View[HTML or export]
    App --> Core[Rules, fixtures or static content]
~~~

Built with Codex assistance. See [the user and developer guide](GUIDE.md) and [LICENSE](LICENSE).

## Local demonstration

![Local application screenshot](docs/interface.png)
