import ckan.plugins as p
from ckan.plugins.toolkit import add_template_directory, h, get_validator
# importing from lib to use at module level
from ckan.lib.helpers import check_ckan_version

from typing import Any
from ckanext.fluent import validators, helpers

if check_ckan_version('2.11'):
    from ckanext.datastore.interfaces import IDataDictionaryForm


class FluentPlugin(p.SingletonPlugin):
    p.implements(p.IValidators)
    p.implements(p.IConfigurer)
    p.implements(p.ITemplateHelpers)
    p.implements(p.IPackageController, inherit=True)

    def update_config(self, config):
        """
        We have some form snippets that support ckanext-scheming
        """
        add_template_directory(config, 'templates')

    def get_helpers(self):
        template_helpers = {
            'fluent_form_languages': helpers.fluent_form_languages,
            'fluent_form_label': helpers.fluent_form_label,
            'fluent_prefix_dict_keys': helpers.fluent_prefix_dict_keys
        }
        if 'truncate' not in h:
            from ckan.lib.helpers import truncate
            template_helpers['truncate'] = truncate
        return template_helpers

    def get_validators(self):
        return {
            'fluent_text': validators.fluent_text,
            'fluent_text_output':
                validators.fluent_text_output,
            'fluent_tags': validators.fluent_tags,
            'fluent_tags_output':
                validators.fluent_tags_output,
            'fluent_core_translated_output':
                validators.fluent_core_translated_output,
            }

    # IPackageController
    def before_dataset_index(self, search_data: dict[str, Any]):
        translated_keys = ['notes_translated', 'title_translated'] 

        from ckanext.scheming.plugins import SchemingDatasetsPlugin
        schemas = SchemingDatasetsPlugin.instance._expanded_schemas
        if search_data['type'] in schemas:
            translated_keys.extend([
               field['field_name'] for field in schemas[search_data['type']]['dataset_fields']
               if 'fluent' in field.get('preset', '') or 'fluent' in field.get('validators', '') 
            ])

        for key in translated_keys:
            if key in search_data and isinstance(search_data[key], dict):
                translated_key_dict = search_data.pop(key)
                for lang in translated_key_dict.keys():
                    if lang == 'en':
                        continue
                    search_data['%s-%s' % (key, lang)] = translated_key_dict[lang]
        
        return search_data

    if check_ckan_version('2.11'):
        p.implements(IDataDictionaryForm)

        def update_datastore_create_schema(self, schema):
            f = schema['fields']
            f['label_translated'] = f['notes_translated'] = [
                get_validator('fluent_text')(None, None),
                get_validator('to_datastore_plugin_data')('fluent')
            ]
            return schema

        def update_datastore_info_field(self, field, plugin_data):
            plugin_data = plugin_data.get('fluent')
            if plugin_data:
                info = field.setdefault('info', {})
                if 'label_translated' in plugin_data:
                    info['label_translated'] = get_validator('fluent_text_output')(plugin_data['label_translated'])
                    info['label'] = h.scheming_language_text(info['label_translated'])
                if 'notes_translated' in plugin_data:
                    info['notes_translated'] = get_validator('fluent_text_output')(plugin_data['notes_translated'])
                    info['notes'] = h.scheming_language_text(info['notes_translated'])
            return field

