"""Prompt for a fresh claimed operator name on each audited admin submission."""
from django.template.response import TemplateResponse
from django.urls import reverse

from .domain import RuleViolation
from .operator_identity import validate_operator_name


def operator_from_request(request):
    return validate_operator_name(request.POST.get("operator_name", ""))


def require_operator(request, admin_site):
    try:
        operator_from_request(request)
        return None
    except RuleViolation as error:
        fields = [(key, value) for key, values in request.POST.lists()
                  if key not in ("csrfmiddlewaretoken", "operator_name") for value in values]
        response = TemplateResponse(request, "admin/registrations/operator_confirmation.html", {
            **admin_site.each_context(request),
            "title": "تأكيد هوية المنظم",
            "operator_error": str(error) if request.POST.get("operator_name") else "",
            "preserved_fields": fields,
            "cancel_url": reverse("admin:mindclash_operations"),
        })
        response["Cache-Control"] = "no-store, private"
        return response
