# 1. Go to your project
cd D:\Projects\langgraph-loop-engg

# 2. Check installed Python versions
py -0p

# 3. Verify Python 3.12
py -3.12 --version

# 4. Create virtual environment using Python 3.12.10
py -3.12 -m venv .venv

# 5. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 6. Verify Python version
python --version

# 7. Verify pip
python -m pip --version

# 8. Upgrade pip
python -m pip install --upgrade pip

# 9. Install project + dependencies from pyproject.toml
python -m pip install -e .

# 10. Verify installed packages
python -m pip list

# 11. Verify LangGraph
python -c "import langgraph; print('LangGraph:', langgraph.__version__)"

# 12. Verify Pydantic
python -c "import pydantic; print('Pydantic:', pydantic.__version__)"

# 13. Verify LangChain
python -c "import langchain; print('LangChain:', langchain.__version__)"

# 14. Check project status
git status