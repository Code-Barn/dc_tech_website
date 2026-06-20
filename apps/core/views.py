import logging

from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from .forms import IntakeForm
from .models import CapabilityCard, RemediationLog, VerifiedImpact

logger = logging.getLogger(__name__)

NODE_CONFIGS = {
    "root": {
        "theme_style": "cyber_grit",
        "display_terminal": True,
        "headline": "> Enterprise-grade identity hardening and rapid incident response for Northern Illinois business infrastructure.",
        "sub_indicator": "> Deploying phishing-resistant architecture and securing operational environments across Chicagoland, DeKalb County, and Rockford.",
        "terminal_lines": [
            ("[HOST]", "dctech.iyou.me RUNNING"),
            ("[TARGET AREA]", "CHICAGOLAND / DEKALB / ROCKFORD DETECTED"),
            ("[THREAT MITIGATION]", "ACTIVE"),
            ("[MFA ENFORCEMENT]", "SMS DISABLED // PASSKEYS MANDATED"),
        ],
    },
    "legal": {
        "theme_style": "cyber_grit",
        "display_terminal": True,
        "headline": "> Hardened data custody and compliance-insulated digital perimeters for modern practice environments.",
        "sub_indicator": "> Shielding attorney-client communications, automating secure forensic intakes, and remediating high-risk external vulnerability vectors across northern Illinois.",
        "terminal_lines": [
            ("[AUDIT TARGET]", "LEGAL_PRACTICE_ENVIRONMENT"),
            ("[DATA SURFACE]", "CONFIDENTIAL ATTACHMENTS DETECTED // UNENCRYPTED EMAIL"),
            ("[COMPLIANCE INSULATION]", "ABA MODEL RULE 1.6(C) ENFORCED"),
            ("[POSTURE TRANSFORMATION]", "ACTIVE"),
        ],
    },
    "local": {
        "theme_style": "clean_utility",
        "display_terminal": False,
        "headline": "Professional Tech Support, Network Solutions & Web Development for DeKalb County Businesses & Homes.",
        "sub_indicator": "From small business consulting and secure asset deployment to optimizing your home wireless internet infrastructure—reliable technical expertise right when you need it.",
        "terminal_lines": [],
    },
}

DEFAULT_NODE = "root"


@ensure_csrf_cookie
def landing_page(request, node_path="root"):
    if request.method == "POST":
        form = IntakeForm(data=request.POST)
        if form.is_valid():
            intake_instance = form.save(commit=False)
            intake_instance.node_path = node_path
            intake_instance.save()

            route_display = f"/solutions/{node_path}/" if node_path != "root" else "/ (root)"
            subject = f"[DC_TECH ALERT] New Intake Connection Request - Node: {node_path}"
            message = (
                "================═══════════════════════════════════════\n"
                "[SYSTEM TELEMETRY ALERT]: INBOUND LOG CAPTURED\n"
                "================═══════════════════════════════════════\n"
                f"TIMESTAMP: {intake_instance.created_at:%Y-%m-%d %H:%M:%S UTC}\n"
                f"INGRESS ROUTE LAYER: {route_display}\n"
                "\n"
                f"IDENTITY / COMPANY:\n"
                f"> {intake_instance.identity}\n"
                "\n"
                "SECURE COMMUNICATION NODE:\n"
                f"> {intake_instance.email}\n"
                "\n"
                "INCIDENT DESCRIPTION / HARDENING DIAGNOSTICS:\n"
                "-------------------------------------------------------\n"
                f"{intake_instance.telemetry}\n"
                "-------------------------------------------------------\n"
                "STATUS: COPIED TO COLD PERSISTENCE DATABASE\n"
                "================═══════════════════════════════════════\n"
            )
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    ["dc_tech@iyou.me"],
                    fail_silently=False,
                )
            except Exception:
                logger.exception("Failed to send intake email alert")

            return JsonResponse({"ok": True})
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)

    capabilities = CapabilityCard.objects.filter(node_path=node_path).order_by("order")
    testimonials = VerifiedImpact.objects.filter(node_path=node_path, is_active=True)
    remediation_log = RemediationLog.objects.filter(
        node_path=node_path, is_active=True
    ).order_by("-created_at").first()
    config = NODE_CONFIGS.get(node_path, NODE_CONFIGS[DEFAULT_NODE])

    return render(request, "core/landing.html", {
        "capabilities": capabilities,
        "testimonials": testimonials,
        "remediation_log": remediation_log,
        "hero_headline": config["headline"],
        "hero_sub_text": config["sub_indicator"],
        "terminal_lines": config.get("terminal_lines", []),
        "theme_style": config["theme_style"],
        "display_terminal": config["display_terminal"],
    })
