# Batch Component STL Export

**A batch STL export add-in for Autodesk Fusion**

Version: **1.2.0**  
Original Author: **Kai**  
Development Date: **December 14, 2026**

---

## Overview

Batch Component STL Export is an add-in for Autodesk Fusion designed to simplify and accelerate STL export workflows for 3D printing.

Built on the native Fusion 3D Print export functionality, this add-in significantly improves export efficiency by allowing users to select multiple visible component occurrences and export them as individual STL files in a single operation.

Instead of manually selecting and exporting components one by one, users can batch-process multiple components, customize filenames, configure mesh refinement settings, and preview the output file list before exporting.

The add-in is designed to integrate naturally into existing Fusion modeling and 3D printing workflows without modifying the original design.

## Key Features

### 1. Batch Component Selection
- Select multiple component occurrences directly in the Fusion graphics viewport.
- Select multiple component occurrences from the Browser.
- Export each eligible component occurrence as an independent STL file.
- Preserve the original assembly and component structure.

### 2. Visibility-Based Export
- Automatically filter out hidden component occurrences.
- Recursively evaluate nested component visibility.
- Export only eligible visible child components when a parent assembly is selected.
- If a parent component is hidden, its entire component branch is excluded, even if individual child visibility settings are enabled.
- Prevent unintended exports of hidden geometry.

### 3. Flexible Filename Customization
- Customize the complete filename when only one component is selected.
- Apply custom filename suffixes when multiple components are selected.
- Use `V1` as the default filename suffix.
- Automatically generate unique filenames to prevent overwriting existing files.

### 4. Filename Preview
- Preview the complete list of filenames before exporting.
- Automatically update the preview when component selections or naming settings change.
- Display filenames in a clean, scrollable list.
- Exclude hidden components from the export preview.

### 5. STL Export Settings
- STL (Binary) export format.
- Selectable output units.
- Low, Medium, High, and Custom mesh refinement settings.
- Medium is the default refinement level.
- Adjustable mesh refinement parameters.

### 6. Output Management
- Choose a custom destination folder.
- Existing files are never overwritten.
- Automatically handle filename conflicts.
- Optionally open the destination folder after export.
- Canceling the folder selection returns to the add-in interface without losing the current settings.

## Workflow

Batch Component STL Export integrates directly into the existing Autodesk Fusion modeling and 3D printing workflow.

1. Complete your 3D model in Fusion.
2. Select multiple visible component occurrences in the graphics viewport or Browser.
3. Configure the STL format, output units, and mesh refinement settings.
4. Customize the filename or batch filename suffix.
5. Review the automatically generated filename preview.
6. Click **Export Selected**.
7. Choose the destination folder.
8. The add-in exports each eligible component occurrence as an individual STL file.

The exported STL files can then be imported directly into slicing applications such as Bambu Studio, OrcaSlicer, Ultimaker Cura, or PrusaSlicer.

By consolidating repetitive export operations into a single workflow, the add-in reduces manual work, improves filename consistency, and makes multi-component 3D printing preparation more efficient.

## Installation

1. Download the latest release ZIP package from the GitHub Releases section.
2. Extract the package to a local folder.
3. Open Autodesk Fusion.
4. Open the **Scripts and Add-Ins** dialog using `Shift + S`.
5. Select the **Add-Ins** tab.
6. Use the option to add an existing add-in and select the extracted `BatchComponentSTLExport` folder.
7. Select the add-in and click **Run**.
8. Enable **Run on Startup** if you want the add-in to load automatically when Fusion starts.

After installation, the add-in can be accessed through the Fusion Add-Ins interface.

## Uninstallation

To temporarily disable the add-in:

1. Open the Scripts and Add-Ins dialog.
2. Select Batch Component STL Export.
3. Click **Stop**.
4. Disable **Run on Startup** if enabled.

To permanently uninstall the add-in:

1. Close Autodesk Fusion.
2. Stop the add-in if it is running.
3. Remove the add-in from the Scripts and Add-Ins manager, if applicable.
4. Delete the `BatchComponentSTLExport` installation folder.

Uninstalling the add-in does not affect existing Fusion design files or previously exported STL files.

## Compatibility

- Application: Autodesk Fusion
- Extension Type: Python Add-In
- Export Format: STL (Binary)
- Intended Use: Component-based 3D printing workflows

Compatibility should be verified against the Autodesk Fusion version used in your environment.

## Developer Information

**Original Author:** Kai

**Development Date:** December 14, 2026

**Social Media:**
- Xiaohongshu: Kai
- Douyin: Kai
- Bilibili: 装置设计Kai
- Instagram: [@kaixiang_yang_](https://www.instagram.com/kaixiang_yang_/)

## Technical Support

For installation assistance, bug reports, feature requests, or other product-related questions, please contact the developer directly via Instagram.

**Instagram:** [@kaixiang_yang_](https://www.instagram.com/kaixiang_yang_/)

When reporting an issue, please include:
- Autodesk Fusion version.
- Add-in version.
- A description of the issue.
- Relevant screenshots or error messages.

The developer will respond as soon as possible.

## Version History

### v1.2.0 — December 14, 2026

Initial public release.

- Batch export of selected visible component occurrences.
- Viewport and Browser multi-selection.
- Recursive component visibility filtering.
- Custom filename and batch suffix support.
- Real-time filename preview.
- Adjustable STL export settings.
- Automatic filename conflict protection.
- Optional automatic opening of the output folder.
- Updated add-in interface and custom toolbar icon.

---

**Batch Component STL Export**  
*Designed to make batch STL export in Autodesk Fusion faster, simpler, and more efficient.*