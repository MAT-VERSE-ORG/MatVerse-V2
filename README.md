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

## Application Modules
• PhaseLab: Simplified Fe-C steel-region schematic and below-eutectoid microconstituent lever-rule calculator. 
• HeatLab: Qualitative annealing, normalizing, and quenching interpretation. 
• CorroLab: Weight-loss corrosion rate calculation and illustrative galvanic-pair screening. 
• MicroLab: Threshold-based dark-pixel area fraction analysis with optional µm/pixel calibration. 
• Autopsy: Transparent symptom-to-possible-mechanism screening and investigation guide. 
• EcoLab: Contained, recovered, and lost metal mass estimator. 
• Material Journey: Session summary and JSON export download. 

## Important Scientific Limitations

Note: This is an educational prototype, not a certified engineering tool.
• The Fe-C plot is a simplified schematic diagram, and Lever Rule output is limited to microconstituent fractions below/equal to eutectoid composition.
• HeatLab outputs represent qualitative trends rather than exact experimental values.
• Galvanic potentials are illustrative placeholders; always verify exact values for the relevant electrolyte.
• MicroLab thresholding is not an automatic phase identification or clinical diagnosis tool.
• No environmental footprint is calculated without a validated dataset.

## File Structure

• app.py — Main Streamlit interface and visualization dashboard.
• core/engineering.py — Pure Python engineering calculation functions.
## Validation
Run: `python -m unittest discover -s tests -v`

Check equations, material constants, galvanic-series values and all reference data with the project advisor and course textbook before submission. Record the source, units, valid range and assumptions for each dataset.
