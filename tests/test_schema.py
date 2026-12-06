"""The LinkML schema is the source of the data model; models.py must match it."""

import pathlib
import re

import pytest

from sentence_lines import Options

pytestmark = pytest.mark.ai_generated

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "src" / "sentence_lines" / "schema" / "sentence_lines.yaml"
MODELS = ROOT / "src" / "sentence_lines" / "models.py"
# The generator stamps this line with its own LinkML version, which changes every LinkML release.
METAMODEL_VERSION = re.compile(r'^metamodel_version = ".*"\n', flags=re.MULTILINE)


def test_schema_declares_the_model_classes():
    schemaview = pytest.importorskip("linkml_runtime.utils.schemaview")
    view = schemaview.SchemaView(str(SCHEMA))
    assert {"Options", "Problem", "Result", "Paragraph"} <= set(view.all_classes())
    assert view.induced_slot("line", "Problem").required
    assert view.induced_slot("abbreviations", "Options").multivalued


def test_models_are_generated_from_the_schema():
    pythongen = pytest.importorskip("linkml.generators.pythongen")
    generated = pythongen.PythonGenerator(str(SCHEMA), metadata=False).serialize()
    generated = METAMODEL_VERSION.sub("", generated).rstrip("\n")
    committed = METAMODEL_VERSION.sub("", MODELS.read_text()).rstrip("\n")
    assert generated == committed, (
        "src/sentence_lines/models.py is out of date; run "
        "`gen-python --no-metadata src/sentence_lines/schema/sentence_lines.yaml "
        "> src/sentence_lines/models.py`"
    )


def test_generated_defaults_match_the_schema():
    options = Options()
    assert options.split_lists is False
    assert options.keep_breaks_after == ".!?"
    assert options.abbreviations == []
