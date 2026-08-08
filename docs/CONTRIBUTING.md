# Contributing to SentinelNIDS

We welcome contributions to SentinelNIDS! Please follow these guidelines:

1. **Fork the Repository**: Create a topic branch for your feature or bugfix.
2. **Follow Python PEP8**: Maintain strict typing, clean modular structure, docstrings, and dataclasses.
3. **Write Unit Tests**: Add tests under `tests/` for any new service, parser, or API endpoint.
4. **Test Verification**: Ensure all Pytest unit tests pass before submitting a Pull Request:
   ```bash
   pytest tests/ -v
   ```
5. **Submit a Pull Request**: Provide a clear explanation of your changes and reference any related issue.
