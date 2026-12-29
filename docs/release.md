# Release checklist

- Confirm ownership and contributor permissions for code, examples and glossary.
  Apache-2.0 is proposed. Replace the hold notice only after explicit approval.
- Review every tracked file, package contents, history, dependency licenses,
  secrets and advisories. Verify repository and registry name availability.
- Enable private security reporting, check CI and test physical devices.
- Build from a clean checkout with python -m build. Test the wheel in an
  empty environment outside the tree. Review checksums and sign approved files.
- Obtain approval before pushing, tagging v0.1.0-beta.1 or publishing to PyPI.
