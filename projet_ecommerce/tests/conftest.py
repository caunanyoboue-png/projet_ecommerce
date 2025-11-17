# projet_ecommerce/tests/conftest.py
import pytest
from datetime import datetime

# 🔹 Titre du rapport
@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    report.title = "🧪 Bléou Rapport de Tests - projet_ecommerce Python"

# 🔹 Résumé personnalisé
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_summary(prefix, summary, postfix):
    prefix.extend(["Projet : E-commerce | "])
    summary.extend(["Ce rapport montre la couverture et les résultats détaillés."])

@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    """Ajoute l'en-tête pour la nouvelle colonne de couleur"""
    cells.insert(0, "<th></th>")

# 🔹 Détails supplémentaires dans le tableau des résultats
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    """Ajoute une ligne colorée selon le résultat du test"""
    if report.passed:
        color = "#e6ffe6"  # vert clair
    elif report.failed:
        color = "#ffe6e6"  # rouge clair
    else:
        color = "#ffffe6"  # jaune clair
    cells.insert(0, f'<td style="background-color:{color}"></td>')

# 🔹 Ajoute la docstring comme description dans le rapport (VERSION CORRIGÉE)
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    # On ajoute la description, c'est parfait
    report.description = item.function.__doc__ if item.function.__doc__ else ""
    
    # On ne TOUCHE PLUS au report.nodeid
    # LIGNE SUPPRIMÉE : report.nodeid = f"{item.nodeid} ({report.description})"

# 🔹 Environnement : remplace config._metadata par pytest_html_environment
@pytest.hookimpl(optionalhook=True)
def pytest_html_environment(config):
    """Ajoute des informations dans la section Environnement du rapport HTML."""
    return {
        "Projet": "E-commerce",
        "Auteur": "Bléou Christ Marie Martin",
        "Date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "Framework": "pytest + pytest-html 4.1.1",
    }

