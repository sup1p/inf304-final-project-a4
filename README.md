# What do developers in Kazakhstan build?

INF304 Data Collection and Analysis, project A4

Toleubayev Didar, Sembek Omar, Nurkali Aitore

This project studies public GitHub repositories owned by users who list Kazakhstan or a recognized Kazakh city in their profile. It compares primary languages and project topics, tracks the creation dates of observed repositories, and uses PLDB to connect language history with recent push activity. A smaller sample looks at issues, pull requests and reviews. The notebook also tests whether repository metadata can identify projects with at least one star.

The cleaned snapshot contains **2,349 repositories from 568 owners**, with **19 named cities** and a separate group for unspecified cities. Python, TypeScript and JavaScript are the most common known primary languages. On 572 test repositories from held-out owners, the star classifier reached **0.583 average precision**, compared with **0.292** for the always-zero baseline. These results describe the sampled public GitHub activity at collection time.

## Run the notebook

Use Python 3.14. From a terminal:

```bash
git clone https://github.com/sup1p/inf304-final-project-a4.git
cd inf304-final-project-a4
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab numpy pandas matplotlib scikit-learn
jupyter lab analysis.ipynb
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1`. Then run **Run → Run All Cells** in JupyterLab.

The notebook reads the snapshots in `data/raw/` and rebuilds the tables in `data/clean/`, the charts and the model results. No GitHub token or new collection is needed for this run. Library versions used to verify the notebook are listed in [project-notes.md](project-notes.md#финальная-проверка-и-запуск).

## Repository files

| File or folder | Contents |
|---|---|
| [analysis.ipynb](analysis.ipynb) | Cleaning, data dictionary, charts, analysis and baseline comparison |
| [collection/collect.py](collection/collect.py) | Collector for GitHub REST, GitHub GraphQL and the PLDB CSV |
| [data/raw/](data/raw/) | Saved GitHub snapshots and the PLDB reference file |
| [data/clean/](data/clean/) | Clean repository and collaboration tables |
| [report.pdf](report.pdf) and [slides.pdf](slides.pdf) | Written report and defence slides |
| [project-notes.md](project-notes.md) and [roles.md](roles.md) | Detailed methodology, model experiments and proposed team roles |

## Optional: collect a fresh snapshot

Use a separate copy if you want to preserve the supplied snapshot. The GitHub collector uses an authenticated GitHub CLI session or the `GH_TOKEN` environment variable. From the project root:

```bash
gh auth login
python collection/collect.py repositories --limit 10
python collection/collect.py pldb
```

The first command for the collector requests a small GitHub sample. The PLDB command downloads the independent reference file. The full workflow and additional collector modes are described in [project-notes.md](project-notes.md).
