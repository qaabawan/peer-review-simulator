# backend/services/fhir_service.py
import os
import httpx


class FHIRValidationService:
    """
    For papers in the 'clinical' or 'medical' domain, this service performs a
    lightweight FHIR-format validation check using Epic's public FHIR sandbox
    (R4 metadata/CapabilityStatement) - used here to verify that any structured
    clinical data referenced in a paper (e.g. sample patient resource excerpts
    authors include for reproducibility) conforms to FHIR R4 resource shape.

    This is a sandbox/demo-level integration: Epic's open FHIR sandbox is used
    for connectivity verification rather than real patient data (real PHI access
    requires an approved Epic on FHIR app registration, out of scope for coursework).
    """

    # Epic's public, non-PHI FHIR R4 sandbox base URL
    FHIR_SANDBOX_BASE = "https://fhir.epic.com/interconnect-fhir-oauth/api/FHIR/R4"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=15.0)

    async def check_sandbox_connectivity(self) -> dict:
        """Verifies the Epic FHIR sandbox is reachable (capability statement check)."""
        try:
            response = await self.client.get(f"{self.FHIR_SANDBOX_BASE}/metadata")
            return {
                "reachable": response.status_code == 200,
                "status_code": response.status_code,
            }
        except Exception as e:
            return {"reachable": False, "error": str(e)}

    def validate_fhir_resource_shape(self, resource: dict) -> dict:
        """
        Validates that a clinical data excerpt (provided by authors in their paper,
        e.g. an example Patient or Observation resource) has the minimum required
        FHIR R4 fields. This is a structural check, not a full FHIR profile validation.
        """
        required_top_level = ["resourceType"]
        missing = [f for f in required_top_level if f not in resource]

        resource_type = resource.get("resourceType", "")
        type_specific_required = {
            "Patient": ["id"],
            "Observation": ["status", "code"],
            "Condition": ["subject"],
        }

        type_missing = []
        if resource_type in type_specific_required:
            type_missing = [f for f in type_specific_required[resource_type] if f not in resource]

        is_valid = not missing and not type_missing

        return {
            "valid": is_valid,
            "resource_type": resource_type or "unknown",
            "missing_fields": missing + type_missing,
        }

    async def close(self):
        await self.client.aclose()
