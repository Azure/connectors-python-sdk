# ------------------------------------------------------------
# Copyright (c) Microsoft Corporation.  All rights reserved.
# ------------------------------------------------------------

"""Apply documentation-only Swagger link normalization to loaded docstrings."""

from __future__ import annotations

from typing import Any

from griffe import Extension

from scripts.api_docstring_links import normalize_docstring_links


# These 16 generated model/operation docstrings contain bare bracket references
# with no API target. Scope that conversion to their symbols; retain valid
# cross-references in every other client. Path links are normalized everywhere.
_UNRESOLVED_REFERENCE_SYMBOLS = {
    "azure.connectors.coupaip.InvoiceLine.supplier_part_num",
    "azure.connectors.formrecognizer.FormrecognizerClient.analyze_document",
    "azure.connectors.formrecognizer.FormrecognizerClient.classify_document",
    "azure.connectors.maximizercrm.PACaseView.user_defined_fields",
    "azure.connectors.maximizercrm.AbEntryTriggerView.user_defined_fields",
    "azure.connectors.maximizercrm.CaseTriggerView.user_defined_fields",
    "azure.connectors.maximizercrm.LeadTriggerView.user_defined_fields",
    "azure.connectors.maximizercrm.OpportunityTriggerView.user_defined_fields",
    "azure.connectors.maximizercrm.PACompanyView.user_defined_fields",
    "azure.connectors.maximizercrm.PAContactView.user_defined_fields",
    "azure.connectors.maximizercrm.PAIndividualView.user_defined_fields",
    "azure.connectors.maximizercrm.PALeadView.user_defined_fields",
    "azure.connectors.maximizercrm.PAOpportunityView.user_defined_fields",
    "azure.connectors.maximizercrm.PaAbEntryView.user_defined_fields",
    "azure.connectors.profisee.ProfiseeClient.get_records_by_entity_name",
    "azure.connectors.supermcp.DataqueryInput.filters",
}


class NormalizeConnectorDocstringLinks(Extension):
    """Normalize rendered connector documentation without changing clients."""

    def on_instance(self, *, node: Any, obj: Any, agent: Any, **kwargs: Any) -> None:
        """Keep unusable Swagger link notation from becoming broken docs links."""
        if obj.path.startswith("azure.connectors.") and obj.docstring:
            obj.docstring.value = normalize_docstring_links(
                obj.docstring.value,
                normalize_bare_references=obj.path in _UNRESOLVED_REFERENCE_SYMBOLS,
            )
