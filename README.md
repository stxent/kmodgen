# KModGen

![Python 3.6](https://img.shields.io/badge/Python-3.6-blue.svg)
![CMake](https://img.shields.io/badge/CMake-3.12+-blue)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

**KModGen** is a collection of Python scripts designed to automate
the generation of 3D models and component footprints for use in **KiCad**.

## Features

KModGen supports the automated generation of both 3D models (in X3D/VRML format)
and PCB footprints for a wide range of common electronic components. The tool
is compatible with multiple KiCad footprint formats, ensuring broad usability
across different KiCad versions:

* **Legacy KiCad format** — for compatibility with older KiCad versions
  (prior to KiCad 5.0).
* **S‑Expression format** — the modern, human‑readable format used in
  KiCad 5.0 and later versions.

Currently, it can generate models and footprints for:

* Chip capacitors and resistors
* Chip shunt resistors
* Radial through‑hole (THT) capacitors
* Surface‑mount device (SMD) crystals
* SMD LEDs
* SMD shielded and unshielded inductors
* SMD tantalum capacitors
* SOD and MELF diode packages
* SOT and DPAK transistors
* SOT multi‑pin packages
* SOP, QFP, QFN, and DFN packages
* Pin headers and Box headers

Additionally, KModGen includes an **internal viewer** for previewing
VRML and X3D 3D models directly, allowing you to visually verify the generated
geometry before integrating it into your KiCad projects.

## Installation

To run KModGen, you’ll need the following dependencies:

* **Python 3.6 or later**, with the following packages:
  * `glfw`
  * `lxml`
  * `numpy`
* **CMake 3.12 or later** — required for building the library and
  managing the build process

For optional features (such as the internal 3D model viewer), you’ll also need:

* `Pillow` — for image handling within the viewer
* `PyOpenGL` — to render 3D graphics in the internal viewer

## Cloning the Repository

Once your system meets the requirements, you can clone the KModGen
repository and initialize its submodules:

```sh
git clone https://github.com/stxent/kmodgen.git
cd kmodgen
git submodule update --init --recursive
```

## Configuration Options

KModGen provides several CMake configuration options to customize
the generation process:

* **CONFIG_FILE**:  
  Path to the configuration file. This file contains parameters for:
  * silkscreen (silk layer) settings
  * color schemes for 3D models
  * level of detail for 3D model geometry

* **DESC_DIR**:  
  Path to the directory containing component descriptions in JSON format.
  These descriptions define the physical dimensions, pin layouts, and
  other properties required to generate footprints and 3D models.

* **USE_SEXPRESSION**:  
  Enables the use of the modern **S‑Expression** format for PCB footprints
  (compatible with KiCad 5.0+). Enabled by default. Set to `OFF` to generate
  footprints in the legacy format for older KiCad versions.

* **USE_SEXPRESSION_OLD**:  
  Uses the **old S‑Expression format** for footprints. This option is intended
  for compatibility with specific older toolchains or workflows that require
  this particular variant.

* **USE_X3D**:  
  Generates 3D package models in **X3D format** instead of the default VRML.
  X3D is a more modern and feature‑rich 3D format.

## Quickstart

This section walks you through a basic workflow to build all footprints and
3D models from the descriptions included in the repository.

Create a build directory and navigate into it:

```sh
mkdir build
cd build
```

Configure the build using CMake. You can customize the output format and paths
using the options described above. Example for modern KiCad format and
X3D models:

```sh
cmake .. \
  -DUSE_SEXPRESSION=ON \
  -DUSE_X3D=ON \
  -DCMAKE_INSTALL_PREFIX=~/kicad
```

If you need to use a custom configuration file and description directory, add:

```sh
  -DCONFIG_FILE=/path/to/your/config.json \
  -DDESC_DIR=/path/to/your/descriptions
```

Build and install the models and footprints:

```sh
make install
```

After the process completes, all generated footprints (either in legacy format
or S‑Expression, depending on your CMake setting) and 3D models (VRML or X3D)
will be installed into the specified directory (~/kicad), ready for use
in your KiCad projects.
