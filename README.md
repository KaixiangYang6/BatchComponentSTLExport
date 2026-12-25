# Batch Component STL Export

[简体中文使用说明](README.zh-CN.md)

The add-in reads Fusion’s interface language at startup. Both Chinese language settings use Simplified Chinese. All other languages use English. Restart Fusion after changing its language.

**A batch STL export add-in for Autodesk Fusion**

**Version:** 1.2.4<br>
**Original Author:** Kai  
**Original Development Date:** December 14, 2026  
**Latest Update:** December 25, 2026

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
- If a component has its own visible solid or mesh bodies, export that occurrence as one STL. Its children are not exported separately unless you select them explicitly.
- If it has no visible bodies of its own, check its visible children recursively. Skip empty components and components that contain only sketches.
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
- Display up to nine filename preview rows in the command interface.

### 5. STL Export Settings

- STL (Binary) export format.
- Selectable output units.
- Low, Medium, High, and Custom mesh refinement settings.
- Medium is the default refinement level.
- Adjustable mesh refinement parameters.
- Native Fusion refinement presets with read-only parameter values.
- Custom refinement values can be configured when needed.

### 6. Output Management

- Choose a custom destination folder.
- Existing files are never overwritten.
- Automatically handle filename conflicts.
- Optionally open the destination folder after export.
- Canceling the folder selection returns to the add-in interface without losing the current settings.

### 7. Command Panel

- The panel resizes to fit its contents as you expand or collapse sections.
- **Refinement Settings** starts collapsed. Expand it to inspect or change the mesh settings.
- The preview adjusts its row count to the available space to keep **Export Selected** in view at the bottom of the panel.

## Workflow

Batch Component STL Export integrates directly into the existing Autodesk Fusion modeling and 3D printing workflow.

1. Complete your 3D model in Fusion.
2. Select multiple visible component occurrences in the graphics viewport or Browser.
3. Choose the output units. To change the default **Medium** mesh quality, expand **Refinement Settings**.
4. Customize the filename or batch filename suffix.
5. Review the automatically generated filename preview.
6. Click **Export Selected**.
7. Choose the destination folder.
8. The add-in exports each eligible component occurrence as an individual STL file.

The exported STL files can then be imported directly into slicing applications such as Bambu Studio, OrcaSlicer, Ultimaker Cura, or PrusaSlicer.

By consolidating repetitive export operations into a single workflow, the add-in reduces manual work, improves filename consistency, and makes multi-component 3D printing preparation more efficient.

## Installation

Choose **one** installation method. You can load the add-in directly from the manual install package or install the bundle in Fusion's `ApplicationPlugins` directory.

### Option 1 — Load from your device (Windows and macOS)

1. Download [BatchComponentSTLExport_v1.2.4_ManualInstall.zip](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.2.4/BatchComponentSTLExport_v1.2.4_ManualInstall.zip) and extract the entire ZIP to a permanent location. Keep the Python file, manifest, and `resources` folder together.
2. In Autodesk Fusion (Fusion 360), press `Shift + S` to open **Scripts and Add-Ins**.
3. Click the arrow next to **+** at the top of the dialog and choose **Script or add-in from device**.
4. Open the extracted `BatchComponentSTLExport` folder, select **`BatchComponentSTLExport.py`**, and click **Open**.
5. Find **Batch Component STL Export** in the list and turn on its **Running** switch if it is off. To narrow the list, select **Add-ins** under **Type** and **From device** under **Source**.
6. Optionally, check **Run on Startup** to load the add-in whenever Fusion starts.

Keep the extracted folder in place. This completes the manual installation. You can skip the bundle instructions below.

### Option 2 — Install the bundle

Download [BatchComponentSTLExport_v1.2.4_bundle.zip](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.2.4/BatchComponentSTLExport_v1.2.4_bundle.zip). Extract the ZIP. It already contains the `BatchComponentSTLExport.bundle` folder with `PackageContents.xml` and `Contents` directly inside it. Copy this folder as is, without creating another `.bundle` folder.

#### Windows

1. Copy the entire `BatchComponentSTLExport.bundle` folder.
2. In File Explorer, enter the following path in the address bar:

```text
%APPDATA%\Autodesk\ApplicationPlugins
```

3. Paste `BatchComponentSTLExport.bundle` into the `ApplicationPlugins` folder.
4. Restart Autodesk Fusion.

#### macOS — Autodesk Website / Web Install

1. Open Finder.
2. Press **Command + Shift + G** to open **Go to Folder**.
3. Enter the following path:

```text
~/Library/Application Support/Autodesk/ApplicationPlugins
```

4. Copy the entire `BatchComponentSTLExport.bundle` folder into `ApplicationPlugins`.
5. Restart Autodesk Fusion.

If the `ApplicationPlugins` folder does not exist, create it at the path above.

#### macOS — Mac App Store (MAS) Build

For a Fusion installation running in the Mac App Store sandbox, use the sandbox-specific location instead:

```text
~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins
```

Use Finder's **Go to Folder** command (**Command + Shift + G**) to open this location. If the `ApplicationPlugins` folder does not exist, create it, then copy the entire `BatchComponentSTLExport.bundle` folder into it.

**Important:** Use the path that matches the way Autodesk Fusion is installed on your Mac. The regular web installation and the Mac App Store sandbox use different locations.

#### Launch the Add-In

1. Restart Autodesk Fusion after copying the bundle.
2. Open **Scripts and Add-Ins** using `Shift + S`, or open it from the **Utilities** workspace.
3. Select the **Add-Ins** tab.
4. Locate **Batch Component STL Export** and click **Run** if it has not started automatically.
5. Enable **Run on Startup** if you want the add-in to load automatically when Fusion starts.

The `.bundle` package includes `PackageContents.xml`, the add-in manifests, the Python program, icons, and supporting resources.

#### macOS Installation Notes

- The macOS `Library` folder is normally hidden in Finder. **Command + Shift + G** lets you enter the full path directly.
- Copy the `.bundle` folder itself. Do not rename it or move only its internal `Contents` folder.
- To inspect the bundle contents in Finder, right-click the `.bundle` folder and choose **Show Package Contents**. This is for inspection only; keep the original bundle structure intact.
- If macOS reports a permissions problem while copying, select the `ApplicationPlugins` folder in Finder, choose **File > Get Info**, and check that your user account has **Read & Write** access.

## Uninstallation

### Temporarily Disable the Add-In

1. Open the Scripts and Add-Ins dialog.
2. Select **Batch Component STL Export**.
3. Click **Stop**.
4. Disable **Run on Startup** if enabled.

### Permanently Uninstall on Windows

1. Close Autodesk Fusion.
2. Open:

```text
%APPDATA%\Autodesk\ApplicationPlugins
```

3. Delete the entire `BatchComponentSTLExport.bundle` folder.

### Permanently Uninstall on macOS

1. Stop the add-in and disable **Run on Startup**.
2. Quit Autodesk Fusion.
3. In Finder, press **Command + Shift + G**.
4. Open the same `ApplicationPlugins` location used during installation:
   - **Autodesk website / web install:**

```text
~/Library/Application Support/Autodesk/ApplicationPlugins
```

   - **Mac App Store (MAS) build:**

```text
~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins
```

5. Delete the entire `BatchComponentSTLExport.bundle` folder.
6. Restart Autodesk Fusion.

Uninstalling the add-in does not affect existing Fusion design files or previously exported STL files.

## Compatibility

- **Application:** Autodesk Fusion
- **Extension Type:** Python Add-In (`.bundle`)
- **Export Format:** STL (Binary)
- **Supported Operating Systems:** Windows and macOS (Autodesk website/web installation and Mac App Store sandbox paths)
- **Intended Use:** Component-based 3D printing workflows

Compatibility should be verified against the Autodesk Fusion version used in your environment.

## macOS Troubleshooting

If the add-in does not appear in the Scripts and Add-Ins dialog:

- Confirm that the bundle was copied to the correct `ApplicationPlugins` directory for your Fusion installation type.
- Confirm that the folder is named exactly `BatchComponentSTLExport.bundle`.
- Confirm that `PackageContents.xml` is directly inside the `.bundle` folder.
- Check that your macOS user account has permission to read the bundle and write to the `ApplicationPlugins` folder.
- Quit and restart Fusion after correcting the installation.

For reference, Autodesk documents the bundle locations and package structure in its Fusion publishing and installation guidance:
- [Autodesk Fusion publishing guidelines](https://aps.autodesk.com/marketplace/publisher-center/fusion-publisher-guidelines)
- [Autodesk Fusion add-in installation locations](https://autodeskfusion360.github.io/Installation.html)

## Developer Information

**Original Author:** Kai

**Original Development Date:** December 14, 2026

**Social Media:**

- Xiaohongshu: Kai
- Douyin: Kai
- Bilibili: 装置设计Kai
- Instagram: @kaixiang_yang_

## Technical Support

For installation assistance, bug reports, feature requests, or other product-related questions, please contact the developer directly via Instagram.

**Instagram:** @kaixiang_yang_

When reporting an issue, please include:

- Autodesk Fusion version.
- Add-in version.
- A description of the issue.
- Relevant screenshots or error messages.

The developer will respond as soon as possible.

## Version History

### v1.2.4 — December 25, 2026

- Follow the Fusion interface language when the add-in starts. Chinese locales use Simplified Chinese. Other locales use English.
- Localize the export panel, button, folder prompt, results and failure reports. Keep component names, output filenames and STL settings unchanged.
- Include a Simplified Chinese guide in both packages.

### v1.2.3 — December 22, 2026

- The panel now fits its contents when you open it or expand and collapse a section. This removes the large gap below **Export Selected**.
- **Refinement Settings** starts collapsed with **Medium** selected. Expand it to change the mesh settings.
- The filename preview shows up to nine rows and shortens when space is limited. Scroll inside the preview to see all filenames.

### v1.2.2 — December 21, 2026

- Export a component with visible solid or mesh bodies even when it contains sketch-only children. Assemblies without visible bodies of their own still expand into eligible children.
- Skip empty and sketch-only components in the filename preview and STL export.
- Refresh **Export Selected** after a failed or cancelled export and when the selection changes.

### v1.2.1 — December 15, 2026

First updated release following the initial v1.2.0 release.

**User Interface Improvements**

- Removed the redundant Structure display row to simplify the command interface.
- Reduced the Native Fusion preset status display from two lines to one line.
- Increased the filename preview area from eight to nine visible rows.
- Optimized the vertical spacing of the Refinement Settings and Output sections.
- Improved the initial command panel height calculation using the active graphics viewport.
- The panel now requests an initial height based on the viewport height, leaving a 40-pixel margin to make better use of available screen space.
- Preserved the original Export Selected button and its existing HTML control structure.

**Bundle Packaging**

- Converted the original add-in folder structure into an Autodesk Fusion `.bundle` package.
- Added `PackageContents.xml` for Fusion bundle registration.
- Organized the Python program, manifest, icons, HTML resources, and documentation into the standard `Contents` directory.
- Preserved the original add-in ID and core export functionality.

**Core Functionality**

- Batch component selection and visibility filtering remain unchanged.
- Filename customization and conflict protection remain unchanged.
- STL export settings and mesh refinement functionality remain unchanged.
- Existing export behavior is preserved.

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
