# Release checklist

- Confirm ownership and contributor permissions for code, examples and glossary.
  Review the [personal-use license draft](personal-use-license-draft.md). Replace
  the hold notice only after explicit approval and remove the draft-only paragraph.
- Review every tracked file, package contents, history, dependency licenses,
  secrets and advisories. Verify repository and registry name availability.
- Enable private security reporting, check CI and test physical devices.
- Build from a clean checkout with python -m build. Test the wheel in an
  empty environment outside the tree. Review checksums and sign approved files.
- Obtain approval before pushing, tagging v0.1.0-beta.1 or publishing to PyPI.
