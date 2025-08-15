import pytest

from ckan.tests.helpers import call_action

# Imported from lib for initialization order reasons
from ckan.lib.helpers import check_ckan_version


@pytest.mark.skipif(
    not check_ckan_version("2.11"),
    reason="IDataDictionaryForm is not supported on CKAN2.10",
)
# The scheming_datasets plugin is only pulled in here because we do need the
# scheming_language_text helper in a couple places
@pytest.mark.ckan_config("ckan.plugins", "datastore scheming_datasets fluent")
@pytest.mark.ckan_config("ckan.locales_offered", "en ga")
@pytest.mark.usefixtures("with_plugins", "with_request_context")
class TestDataDictionary:
    def test_basic_create(self, package):
        res = call_action(
            "datastore_create",
            resource={"package_id": package["id"], "name": "resource"},
            fields=[
                {
                    "id": "id",
                    "type": "int",
                    "label_translated": {"en": "Label", "ga": "[GA] Label"},
                    "notes_translated": {"en": "Notes", "ga": "[GA] Notes"},
                }
            ],
        )
        result = call_action("datastore_info", resource_id=res["resource_id"])
        assert result["fields"][0]["info"] == {
            "label_translated": {"en": "Label", "ga": "[GA] Label"},
            "notes_translated": {"en": "Notes", "ga": "[GA] Notes"},
            "label": "Label",
            "notes": "Notes",
        }

    
    def test_form_format_create(self, package):
        res = call_action(
            "datastore_create",
            resource={"package_id": package["id"], "name": "resource"},
            fields=[
                {
                    "id": "id",
                    "type": "int",
                    "label_translated-en": "Label",
                    "label_translated-ga": "[GA] Label",
                    "notes_translated-en": "Notes",
                    "notes_translated-ga": "[GA] Notes",
                }
            ],
        )
        result = call_action("datastore_info", resource_id=res["resource_id"])
        assert result["fields"][0]["info"] == {
            "label_translated": {"en": "Label", "ga": "[GA] Label"},
            "notes_translated": {"en": "Notes", "ga": "[GA] Notes"},
            "label": "Label",
            "notes": "Notes",
        }
