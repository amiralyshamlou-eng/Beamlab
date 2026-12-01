BeamLab – Structural Beam Analysis Software

## 1. Project Overview

BeamLab is a Python-based software project developed for the analysis of statically determinate structural beams.

The software aims to calculate support reactions, determine internal shear forces and bending moments, and generate Shear Force Diagrams (SFD) and Bending Moment Diagrams (BMD).

The project is being developed as an academic engineering software project with an emphasis on structural mechanics, numerical accuracy, modular software architecture, and software testing.

## 2. Project Objectives

The main objectives of BeamLab are:

- Calculate support reactions for statically determinate beams.
- Determine internal shear force and bending moment distributions.
- Identify minimum and maximum shear force and bending moment values.
- Generate graphical representations of SFD and BMD.
- Provide a structured and maintainable Python software architecture.
- Verify engineering calculations through systematic software testing.

## 3. MVP Scope

The initial Minimum Viable Product (MVP) supports the following beam configurations:

### 3.1 Supported Beam Types

- Simply Supported Beams:
  - Pin support at the left and roller support at the right.
  - Roller support at the left and pin support at the right.
- Cantilever Beams:
  - Fixed support at the left and free end at the right.
  - Free end at the left and fixed support at the right.

### 3.2 Supported Loads

- Concentrated vertical forces.
- Uniformly Distributed Loads (UDL) over specified intervals.
- Concentrated external moments.

Multiple loads may act at the same location. Overlapping UDL intervals are also permitted.

### 3.3 Expected Outputs

The MVP is intended to provide:

- Vertical support reactions.
- Shear Force Diagram (SFD).
- Bending Moment Diagram (BMD).
- Minimum and maximum shear force values.
- Minimum and maximum bending moment values.
- Visualization and saving of analysis results and diagrams.

## 4. Project Limitations

The initial MVP is limited to statically determinate beam systems.

The following features are outside the current project scope:

- Statically indeterminate structures.
- Overhanging beams.
- Variable distributed loads.
- Deflection and deformation analysis.
- Stress and strain analysis.
- Dynamic structural analysis.
- Frames and three-dimensional structural systems.
## 5. Software Architecture

BeamLab follows a modular, layered software architecture. Each layer has a specific responsibility to improve maintainability, separation of concerns, and testability.

### 5.1 Project Structure

```text
BeamLab/
├── main.py
├── models/
│   ├── init.py
│   ├── beam.py
│   ├── supports.py
│   ├── loads.py
│   └── results.py
├── analysis/
│   ├── init.py
│   ├── reactions.py
│   └── diagrams.py
├── application/
│   ├── init.py
│   ├── workflow.py
│   └── validation.py
├── presentation/
│   ├── init.py
│   ├── interface.py
│   └── plotting.py
├── tests/
│   ├── test_reactions.py
│   ├── test_diagrams.py
│   └── test_validation.py
├── docs/
├── README.md
├── requirements.txt
├── pytest.ini
└── .gitignore
```

### 5.2 Software Layers

Data Model ("models/")

Defines the data structures for beams, supports, loads, and analysis results. This layer is responsible for representing project data.

Analysis Engine ("analysis/")

Contains the engineering calculation modules, including support reaction calculations and shear force and bending moment diagram generation.

Application Layer ("application/")

Manages input validation and coordinates the analysis workflow.

Presentation Layer ("presentation/")

Handles the user interface and graphical visualization of analysis results. Engineering calculations are not performed in this layer.

Entry Point ("main.py")

Serves as the main entry point of the application.

## 6. Installation and Setup

### 6.1 Requirements

- Python 3.12
- NumPy 2.5.5
- Matplotlib 3.11.2
- pytest 9.2.0

### 6.2 Install Dependencies

Clone the repository and navigate to the project directory.

Install the required packages using:

py -m pip install -r requirements.txt

## 7. Running Tests

BeamLab uses pytest for automated software testing.

To run the complete test suite:

py -m pytest -v

To inspect test collection without executing tests:

py -m pytest --collect-only -v

Test results should be reviewed to verify the correctness of implemented software components.