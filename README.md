# Development of an Interactive Pressure Transient Analysis Tool for Oil Well Test Interpretation

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)
![Domain](https://img.shields.io/badge/Domain-Petroleum%20Engineering-orange)
![Status](https://img.shields.io/badge/Status-Working%20Prototype-green)

## Overview

This project presents an interactive web-based Pressure Transient Analysis (PTA) application developed using Python and Streamlit for preliminary interpretation of oil-well pressure test data.

The application enables users to upload well-test datasets, analyse pressure behaviour over time, generate diagnostic plots, estimate important reservoir properties, and prepare downloadable well-test interpretation reports.

It integrates petroleum engineering concepts with Python-based numerical calculations and data visualisation to simplify preliminary well-test interpretation.

## Problem Statement

Pressure transient analysis is an important technique in petroleum engineering used to evaluate reservoir and well performance through pressure responses during production and shut-in periods.

Conventional well-test interpretation involves data processing, pressure-time plotting, semilog analysis, Horner plots, pressure derivative calculations, and estimation of reservoir properties.

This project aims to simplify these operations by developing an interactive application that performs essential analysis and visualisation tasks through a user-friendly interface.

## Project Objectives

- Develop an interactive application for drawdown and pressure buildup analysis.
- Enable CSV and Excel well-test data uploads.
- Generate pressure-versus-time plots.
- Perform semilog and Horner plot analysis.
- Calculate and visualise pressure derivatives.
- Identify possible reservoir flow regimes.
- Estimate reservoir permeability and skin factor.
- Generate downloadable well-test interpretation reports.

## Key Features and Modules

### 1. Well Test Selection
- Select between drawdown and pressure buildup tests.
- Provides different analysis workflows depending on the selected test.

### 2. Well Test Data Input
- Upload well-test datasets in CSV and Excel formats.
- Select the time and pressure columns.
- Validate and process uploaded observations.

### 3. Pressure-Time Analysis
- Generate pressure-versus-time plots.
- Visualise pressure behaviour during production and shut-in periods.

### 4. Semilog and Horner Analysis
- Generate semilog plots for drawdown analysis.
- Generate Horner plots for pressure buildup interpretation.
- Select the straight-line analysis interval.
- Perform linear regression and calculate R-squared values.

### 5. Permeability Estimation
- Estimate reservoir permeability using the conventional field-unit radial-flow equation.
- Uses production rate, oil formation volume factor, viscosity, net pay thickness, and semilog slope.

### 6. Skin Factor Estimation
- Calculate skin factor using a conventional Horner buildup relationship.
- Evaluate additional near-wellbore pressure effects.
- Provide preliminary engineering interpretation.

### 7. Pressure Derivative Analysis
- Calculate pressure changes and logarithmic pressure derivatives.
- Generate log-log diagnostic plots.
- Includes a three-point logarithmic derivative calculation.

### 8. Flow Regime Identification
- Analyse pressure derivative behaviour.
- Evaluate derivative trends and log-log slopes.
- Identify candidate flow-regime behaviour.
- Provide preliminary engineering interpretation.

### 9. Derivative-Based Permeability Estimation
- Estimate permeability using a representative pressure derivative plateau.
- Apply the conventional oilfield-unit permeability equation.

### 10. Well Test Interpretation Report
- Enter well and reservoir information.
- Summarise test conditions and interpretation parameters.
- Generate a downloadable well-test interpretation report.

## Technical Methodology

The application follows this general workflow:

```text
        Well Test Data
          CSV / Excel
               |
               v
       Data Processing
         Pandas / NumPy
               |
               v
        Well Test Selection
          /          \
         /            \
    Drawdown        Buildup
      Test            Test
         \            /
          \          /
               |
               v
       Pressure-Time Plot
               |
               v
       Semilog / Horner
           Analysis
               |
               v
      Pressure Derivative
           Analysis
               |
               v
       Flow Regime Analysis
               |
               v
      Reservoir Parameter
          Estimation
        /           \
 Permeability      Skin
               |
               v
       Interpretation Report
```

## Governing Equations

### 1. Horner Time Ratio

For pressure buildup analysis:

\[
H=\frac{t_p+\Delta t}{\Delta t}
\]

Where:

- \(t_p\) = Production time before shut-in.
- \(\Delta t\) = Shut-in time.
- \(H\) = Horner time ratio.

### 2. Permeability Estimation from Semilog Slope

\[
k=\frac{162.6qB_o\mu}{mh}
\]

Where:

- \(k\) = Permeability (mD).
- \(q\) = Oil production rate (STB/day).
- \(B_o\) = Oil formation volume factor (RB/STB).
- \(\mu\) = Oil viscosity (cP).
- \(m\) = Absolute semilog pressure slope (psi/cycle).
- \(h\) = Net pay thickness (ft).

### 3. Derivative-Based Permeability Estimation

\[
k=\frac{70.6q\mu B_o}{h\Delta p'}
\]

Where:

- \(\Delta p'\) = Representative pressure derivative plateau (psi).

**Note:** These equations are applied under their respective conventional field-unit assumptions. Correct parameter selection and identification of the appropriate radial-flow interval are essential.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| NumPy | Numerical calculations |
| Pandas | Data processing |
| Matplotlib | Engineering plots and visualisation |
| OpenPyXL | Excel file handling |

## Project Structure

```text
Pressure-Transient-Analysis-Tool/
│
├── NA.py
├── sample_well_test.csv
├── sample_buildup_test.csv
├── requirements.txt
├── README.md
│
└── screenshots/
    ├── application.png
    ├── pressure_time.png
    ├── horner_plot.png
    └── derivative_analysis.png
```

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/JEEVAN0327/Pressure-Transient-Analysis-Tool.git
```

### 2. Navigate to the Project Directory

```bash
cd Pressure-Transient-Analysis-Tool
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

The uploaded application file is named `NA.py`.

```bash
python -m streamlit run NA.py
```

### 5. Open in Browser

The application will be available at:

```text
http://localhost:8501
```

## Requirements

Create a `requirements.txt` file containing:

```text
streamlit
pandas
numpy
matplotlib
openpyxl
```

## Sample Datasets

Two sample datasets are included for testing the application:

- `sample_well_test.csv` – Sample well-test data.
- `sample_buildup_test.csv` – Sample pressure buildup data.

Users can upload their own CSV or Excel datasets through the application.

## Engineering Applications

The application supports preliminary petroleum engineering studies involving:

- Oil-well pressure transient analysis.
- Drawdown and pressure buildup interpretation.
- Reservoir permeability estimation.
- Near-wellbore skin-factor evaluation.
- Pressure derivative diagnostics.
- Candidate flow-regime identification.
- Well-test interpretation and reporting.

## Limitations

- Interpretation accuracy depends on input data quality and appropriate engineering assumptions.
- Flow-regime identification is a preliminary diagnostic classification and requires engineering verification.
- The pressure derivative implementation uses a numerical approximation and should not be treated as a fully validated commercial well-test interpretation algorithm.
- Permeability and skin estimates require suitable radial-flow assumptions and appropriate input parameters.
- Complex reservoir heterogeneity, multiphase effects, and boundary conditions require more advanced analysis.
- The application is a working academic prototype and its outputs should be independently validated before operational decisions.

## Future Improvements

- Advanced Bourdet derivative implementation and smoothing.
- Improved automated flow-regime identification.
- Additional well-test interpretation methods.
- Integration of actual field production data.
- Improved graphical dashboards.
- PDF-based interpretation report generation.
- Integration with reservoir engineering and simulation workflows.
- Machine-learning-based diagnostic assistance.

## Conclusion

This project demonstrates the application of Python programming and petroleum engineering principles to preliminary pressure transient analysis.

By integrating drawdown and pressure buildup analysis, semilog and Horner plots, pressure derivative diagnostics, permeability and skin estimation, and interpretation report generation, the application provides an interactive framework for understanding oil-well pressure behaviour.

The project combines reservoir engineering knowledge with computational tools and establishes a foundation for further development of automated well-test interpretation applications.

## Author

**Jeevan Kumar**

Petroleum Engineering

Indian Institute of Technology (ISM), Dhanbad
