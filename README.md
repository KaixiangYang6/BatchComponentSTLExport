# Batch Component STL Export

**A batch STL export add-in for Autodesk Fusion**

- **Version:** 1.2.1
- **Original author:** Kai
- **Original development date:** December 14, 2026

## Overview

Batch Component STL Export is a Python add-in for Autodesk Fusion. It batch-exports eligible visible component occurrences as separate binary STL files, reducing repetitive work in multi-component 3D-printing workflows.

## Features

- Select multiple component occurrences in the graphics viewport or Browser.
- Export eligible visible component occurrences as individual STL files.
- Filter hidden occurrences and apply the add-in's parent/child visibility rules.
- Choose STL output units.
- Use Low, Medium, High, or Custom mesh refinement; Medium is the default.
- Customize the full filename for a single selected component.
- Apply a filename suffix to multiple selected components; the default suffix is `V1`.
- Preview the complete output filename list before exporting.
- Never overwrite existing files; resolve filename collisions with unique names.
- Optionally open the destination folder after export.

## Manual Installation

This download is a standard Fusion API Python Add-In folder. It is intended to be installed manually through Fusion's Add-Ins workflow.

### Windows

1. Close Autodesk Fusion.
2. Extract the ZIP file.
3. Copy the entire `BatchComponentSTLExport` folder to:

   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

4. Confirm the resulting structure is:

   `...\API\AddIns\BatchComponentSTLExport\BatchComponentSTLExport.py`

   `...\API\AddIns\BatchComponentSTLExport\BatchComponentSTLExport.manifest`

5. Start Autodesk Fusion.
6. Open **Utilities → Add-Ins → Scripts and Add-Ins** (or press `Shift + S`).
7. Open the **Add-Ins** tab, select **Batch Component STL Export**, and click **Run**.
8. Optionally enable **Run on Startup** to load the add-in automatically when Fusion starts.

### macOS

Copy the entire `BatchComponentSTLExport` folder to:

`~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`

Then restart Fusion and run the add-in from **Utilities → Add-Ins → Scripts and Add-Ins**.

### Load from another folder

If the add-in is stored elsewhere, open **Scripts and Add-Ins**, click the **+** menu, choose the option to add an add-in from your device, and select the `BatchComponentSTLExport` folder. Fusion will remember the linked folder.

## Uninstallation

1. In **Scripts and Add-Ins → Add-Ins**, select **Batch Component STL Export** and click **Stop**.
2. Disable **Run on Startup** if it is enabled.
3. Close Fusion.
4. Delete the `BatchComponentSTLExport` folder from the AddIns directory, or unlink it in the Scripts and Add-Ins dialog if it was loaded from another location.

Removing the add-in does not delete existing Fusion designs or previously exported STL files.

## Developer and Support

- **Original author:** Kai
- **Xiaohongshu username:** Kai
- **Douyin nickname:** Kai
- **Bilibili ID:** 装置设计Kai
- **Instagram:** [@kaixiang_yang_](https://www.instagram.com/kaixiang_yang_/)

For installation help, bug reports, or feature requests, contact the developer via Instagram: **@kaixiang_yang_**.

When reporting an issue, include your Fusion version, add-in version, a description of the issue, and relevant screenshots or error messages.

## Version History

### v1.2.1

- Updated command panel sizing and interface layout.
- Preserved the existing component-selection and STL-export workflow.
- Retained filename customization, suffixes, filename preview, and output-folder options.

### v1.2.0

- Initial public release.
- Batch export of selected visible component occurrences.
- Viewport and Browser multi-selection.
- Visibility-aware component processing.
- Custom filename and batch suffix support.
- Filename preview and STL export settings.
