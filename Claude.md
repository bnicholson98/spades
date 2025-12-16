# Claude Development Guidelines

This document defines the coding conventions and expectations for this project. Any AI agent working on this codebase should follow these rules.

## Code Style & Documentation

### Comments
- **NO inline comments** in the code
- Use **docstrings only** for documentation (Google style)
- All functions must have docstrings with:
  - Brief description
  - `Args:` section for parameters
  - `Returns:` section for return values
  - `Raises:` section for exceptions (when applicable)

### Example:
```python
def example_function(param1: int, param2: str) -> bool:
    """
    Brief description of what the function does.

    Args:
        param1: Description of param1.
        param2: Description of param2.

    Returns:
        Description of return value.

    Raises:
        ValueError: When this happens.
    """
    pass
```

## Testing

### Test Framework
- Use **pytest** for all unit tests
- Tests should be comprehensive and cover edge cases
- There should be separate test classes for separate units.
- There should be at least one integration test class which has at least one integrated run of the game.

### Test Documentation
- Each test can include **one comment** explaining what it tests
- Place the comment directly below the test function definition
- Format: `# Brief description of what this test validates`

### Example:
```python
def test_example_case(self):
    # This validates that the function returns True when condition is met
    result = function_under_test()
    assert result is True
```


## Git Workflow

### What to Ignore
- Python cache files (`__pycache__/`, `*.pyc`)
- pytest cache (`.pytest_cache/`)
- Virtual environments
- IDE-specific files

### Cleanup
- Always remove `__pycache__` directories before committing
- Ensure `.gitignore` is properly configured
