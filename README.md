# MAT-VERSE
**Materials Engineering Virtual Intelligence & Simulation Environment**  
CSC-214 • B.Sc. Metallurgy & Materials Engineering

## Run in VS Code
1. Install Python 3.10 or newer.
2. Open this folder in VS Code and open Terminal → New Terminal.
3. Create and activate a virtual environment (recommended):
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `python -m pip install -r requirements.txt`
5. Start the application: `python -m streamlit run app.py`
6. Open the local URL printed in the terminal (normally http://localhost:8501).

Windows users can alternatively double-click `RUN_MAT_VERSE.bat` after Python is installed.

## Modules
- PhaseLab: simplified Fe-C steel-region schematic and below-eutectoid microconstituent Lever Rule estimate.
- HeatLab: qualitative annealing/normalizing/quenching interpretation and Andrews Ms estimate.
- CorroLab: weight-loss corrosion rate and illustrative galvanic-pair screening.
- MicroLab: threshold-based dark-pixel area fraction with optional µm/pixel calibration.
- Autopsy: transparent symptom-to-possible-mechanism screening and investigation suggestions.
- EcoLab: contained, recovered and lost metal mass.
- Material Journey: session summary and JSON download.

## Important scientific limitations
This is an educational prototype, not a certified engineering tool. The Fe-C plot is schematic, not a full thermodynamic diagram. Lever Rule output is limited to microconstituent fractions below/equal to the eutectoid temperature. Heat-treatment outputs are qualitative trends. Galvanic potentials are illustrative placeholders and must be replaced by advisor-approved values for the relevant electrolyte. MicroLab thresholding is not automatic phase recognition. Failure screening is not a diagnosis. No environmental footprint is calculated without a validated dataset.

## File structure
- `app.py`: Streamlit interface and visualization.
- `core/engineering.py`: pure Python calculation functions.
- `tests/test_engineering.py`: calculation and validation tests.
- `requirements.txt`: dependencies.
- `.streamlit/config.toml`: theme configuration.

## Validation
Run: `python -m unittest discover -s tests -v`

Check equations, material constants, galvanic-series values and all reference data with the project advisor and course textbook before submission. Record the source, units, valid range and assumptions for each dataset.
