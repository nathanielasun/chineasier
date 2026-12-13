import importlib


def test_the_package_imports() -> None:
    module = importlib.import_module("speech")
    assert module.__doc__ is not None
