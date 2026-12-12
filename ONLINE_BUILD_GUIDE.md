# Build Hriday ID Card Studio online with GitHub Actions

This package includes a GitHub Actions workflow at:
`.github/workflows/build-windows.yml`

## Steps (phone or PC browser)
1. Sign in or create a free account at https://github.com/.
2. Create a new repository. Example name: `hriday-id-card-studio`.
3. Choose **Public** or **Private**. Do not upload private customer identity images or personal documents.
4. Upload the contents of this ZIP to the repository root. Make sure `.github/workflows/build-windows.yml` is included. If GitHub's web upload does not show the hidden `.github` folder, create the folders and file manually using **Add file → Create new file**, then enter the path `.github/workflows/build-windows.yml` and paste the workflow content.
5. Commit the files to the `main` branch.
6. Open the repository's **Actions** tab. The workflow should start after the commit. If not, select **Build Hriday ID Card Studio for Windows** and press **Run workflow**.
7. Wait for the run to finish with a green check.
8. Open that successful run, scroll to **Artifacts**, and download `Hriday-ID-Card-Studio-Windows-x64`.
9. Extract the downloaded artifact ZIP. It contains:
   - `HridayIDCardStudio.exe` — single-file app
   - `HridayIDCardStudio_Portable.zip` — portable app folder

## Build environment
The workflow uses a GitHub-hosted Windows 2022 runner and CPython 3.8 x64, then installs the pinned requirements and packages the app with PyInstaller. GitHub Actions supports selecting Python versions and uploading workflow artifacts; see:
- https://docs.github.com/en/actions/tutorials/build-and-test-code/python
- https://github.com/actions/upload-artifact

## Important compatibility notes
- This workflow creates **64-bit Windows builds** only.
- It is intended to improve compatibility with Windows 7 SP1 / 8 / 8.1 / 10 / 11, but no build can be guaranteed on every old PC. Test the EXE on each target Windows version.
- Windows 7 may need Service Pack 1 and Microsoft Visual C++ runtime updates.
- A 64-bit EXE will not run on 32-bit Windows.
- The GitHub runner needs internet to download packages. After the build, the app's image processing is local/offline; the target PC does not need Python or internet.
- This workflow builds EXE files, not a signed installer. Windows SmartScreen may show an unknown-publisher warning because the app is not code-signed.

## Privacy
Do not commit real identity-card photos, scans, names, ID numbers, signatures, or other private documents to the repository. The source code and workflow are all that is needed for building.
