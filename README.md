# CO7095 Financial Investment Assistant

Backend-focused Python application for **CO7095 Software Measurement and Quality Assurance (2026–27)**.
Implements **40 User Stories** across **4 Sprints** for a **4-member team**, featuring a pure-Python modular backend, serialized JSON text-file persistence, a text-based CLI interface, and dedicated Black-Box, White-Box, Symbolic Execution, and Concolic Testing packages.

---

## 1. Project Structure

```text
A financial investment assistant/
├── main.py                         # Interactive CLI & --demo entry point
├── run_tests.py                    # Per-member / per-technique test & coverage runner
├── requirements.txt                # Dev/test dependencies (coverage, pytest)
├── pyproject.toml                  # Python & coverage.py configuration
├── README.md                       # Setup, PyCharm lab guide, and execution instructions
├── data/                           # Serialized JSON text persistence & demo output
├── docs/
│   └── USER_STORY_MAPPING.md       # Complete mapping of US-01..US-40 to functions & tests
├── investment_assistant/           # Core backend application package (Python stdlib only)
│   ├── __init__.py
│   ├── models.py                   # Domain dataclasses & custom exceptions
│   ├── profile_manager.py          # Member 1: US-01..US-10 (Profile, Risk, Goals)
│   ├── portfolio_manager.py        # Member 2: US-11..US-20 (Trades, Rebalance, DCA)
│   ├── analytics_engine.py         # Member 3: US-21..US-30 (Returns, VaR, Alpha, Stress)
│   ├── tax_and_advisory.py         # Member 4: US-31..US-36 (CGT, TLH, Wrappers, Alerts)
│   ├── storage.py                  # Member 4: US-37..US-38 (JSON persistence & backup)
│   └── cli.py                      # Member 4: US-39..US-40 (Text reports & CLI menu)
├── tbs4/test/...              # Test suites for Thousif Basha Shaik
├── shs16/test/...              # Test suites for Sahil Hussain Shaik
├── sm1413/test/...              # Test suites for Shabana Mahammad
└── krk13/test/...              # Test suites for Komirelly Kranthi Reddy
```

Each `<student_id>/test/` directory follows the exact required package hierarchy:
- `<student_id>/test/blackbox/category_partition/`
- `<student_id>/test/blackbox/boundary_value/`
- `<student_id>/test/blackbox/random_testing/`
- `<student_id>/test/whitebox/statement_coverage/`
- `<student_id>/test/whitebox/branch_coverage/`
- `<student_id>/test/whitebox/path_coverage/`
- `<student_id>/test/whitebox/symbolic_execution/`
- `<student_id>/test/whitebox/concolic_testing/`

---

## 2. How to Uncompress and Open in PyCharm (Percy Gee Laboratory)

1. **Uncompress the Archive:**
   - Right-click the submitted `.zip` file and choose **Extract All...** (or unzip to `C:\Users\<username>\CO7095\financial-investment-assistant`).
2. **Open in PyCharm:**
   - Launch **PyCharm** on the Percy Gee Lab machine.
   - Click **File → Open...** and select the extracted root folder (`A financial investment assistant` containing `main.py` and `investment_assistant/`).
3. **Configure the Python Interpreter (Python 3.10+):**
   - Go to **File → Settings → Project → Python Interpreter** (Windows/Linux) or **PyCharm → Settings...** (macOS).
   - Select an existing lab Python 3.10+ interpreter, or click **Add Interpreter → Add Local Interpreter → Virtualenv Environment** to create `.venv`.
   - Open PyCharm's built-in **Terminal** tab and install the test coverage dependency (the core application itself uses only the Python Standard Library):
     ```bash
     pip install -r requirements.txt
     ```
4. **Verify Project Root:**
   - Ensure the project root directory is marked as the working directory (PyCharm automatically includes the project root in `PYTHONPATH`).

---

## 3. Compiling (Syntax Check) and Running the Application

### Syntax / Bytecode Check
```bash
python -m compileall investment_assistant main.py run_tests.py
```

### Non-Interactive Backend Demonstration
Runs an end-to-end sample workflow (creates investor profile, assesses risk, executes trades, runs rebalancing & stress tests, writes `data/demo_state.json` and `data/demo_report.txt`, and prints the full advisory report):
```bash
python main.py --demo
```

### Interactive Text-Based CLI
Launches the text menu for creating investors, buying/selling assets, checking valuations/rebalancing, exporting reports, and saving/loading JSON state:
```bash
python main.py
```

---

## 4. Running Test Cases and Measuring Test Coverage

### Run All Tests (All Members & All Techniques)
```bash
python -m unittest discover -s . -p "test_*.py" -v
```

### Run Tests Separately by Member and Technique
You can run any specific technique package directly using `python -m unittest discover`:
```bash
# Black-Box: Category Partition (Member 1 - tbs4)
python -m unittest discover -s tbs4/test/blackbox/category_partition -p "test_*.py" -t . -v

# Black-Box: Boundary Value Analysis (Member 2 - shs16)
python -m unittest discover -s shs16/test/blackbox/boundary_value -p "test_*.py" -t . -v

# Black-Box: Random-Based Testing (Member 3 - sm1413)
python -m unittest discover -s sm1413/test/blackbox/random_testing -p "test_*.py" -t . -v

# White-Box: Statement / Branch / Path Coverage (Member 4 - krk13)
python -m unittest discover -s krk13/test/whitebox/statement_coverage -p "test_*.py" -t . -v
python -m unittest discover -s krk13/test/whitebox/branch_coverage -p "test_*.py" -t . -v
python -m unittest discover -s krk13/test/whitebox/path_coverage -p "test_*.py" -t . -v

# Research Component: Symbolic Execution & Concolic Testing
python -m unittest discover -s tbs4/test/whitebox/symbolic_execution -p "test_*.py" -t . -v
python -m unittest discover -s tbs4/test/whitebox/concolic_testing -p "test_*.py" -t . -v
```

Or use the included `run_tests.py` helper:
```bash
python run_tests.py --member tbs4 --technique blackbox.category_partition
python run_tests.py --technique whitebox.symbolic_execution
```

### Measure Statement & Branch Coverage (`coverage.py`)
1. **Overall Combined Coverage:**
   ```bash
   coverage run --branch --source=investment_assistant -m unittest discover -s . -p "test_*.py"
   coverage report -m
   ```
2. **Individual Technique Coverage (Example: Black-Box Category Partition across all members):**
   ```bash
   python run_tests.py --technique blackbox.category_partition --coverage
   python run_tests.py --technique whitebox.branch_coverage --coverage
   python run_tests.py --technique whitebox.symbolic_execution --coverage
   python run_tests.py --technique whitebox.concolic_testing --coverage
   ```
3. **HTML Coverage Report (optional visual breakdown):**
   ```bash
   coverage html
   ```
