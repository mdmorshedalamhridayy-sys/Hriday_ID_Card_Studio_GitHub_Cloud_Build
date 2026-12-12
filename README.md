# Hriday ID Card Studio — Legacy Offline Edition

Target: Windows 7 SP1 / 8 / 8.1 / 10 / 11, **64-bit only**.
This is a source/build package. It is not a precompiled Windows EXE.

## Compatibility and limitations
- Build on a Windows 10/11 64-bit PC using CPython 3.8 64-bit.
- PySide2 and the pinned dependency set are selected for older Windows compatibility.
- Windows 7 requires Service Pack 1 and current platform/runtime updates. Some PCs may need Microsoft Visual C++ 2015–2022 Redistributable (x64).
- Windows 7/8/8.1 are legacy operating systems; Microsoft no longer provides normal security support.
- No single x64 EXE can run on 32-bit Windows. This package does not include a 32-bit build.
- Actual compatibility must be tested on each Windows version and hardware. It cannot be guaranteed for every PC.

## Offline operation
After the EXE has been built and installed, image processing is local. The app does not upload images or call cloud APIs. The build machine needs internet once to download Python packages unless you prepare a local wheel cache. The target PC does not need Python or internet.

## Build on Windows
1. Install CPython 3.8.x **64-bit**.
2. Open Command Prompt in this folder.
3. Run `build_portable.bat` for a portable folder, or `build_setup.bat` for an installer-ready folder.
4. For a single-file EXE, run `build_onefile.bat`.
5. Installer: install Inno Setup 6 on the build PC, then compile `installer.iss`.

The batch scripts download pinned packages on the build PC. They do not make an EXE without a Windows build environment.

## Features
- Open JPG, PNG, BMP, TIFF
- Detect four-sided card/document contours
- Perspective correction / straighten
- Rotate, readability enhancement, reset
- Resize with ID-1 proportion or custom dimensions
- Export JPG, PNG, PDF

## Safe-use boundary
This app is a scanner/editor for documents you own or are authorized to process. It does not edit identity details, portraits, signatures, issuer marks, barcodes, or security features on official identity documents.
