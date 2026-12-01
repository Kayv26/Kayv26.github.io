"""Build the Google Tag Manager container (tags, triggers, variables) as an importable JSON file.

    python gtm/build_container.py   ->  gtm/GTM-KHSZX7PT_container.json
Import it in GTM: Admin > Import Container > choose file > Existing workspace > Merge (rename conflicts).
The tracking plan it implements is documented in TRACKING.md.
"""
import json
from pathlib import Path

GA4_ID = "G-H8C0XNE3HJ"
A, C = "0", "0"            # placeholders; GTM rewrites account/container ids on import
ALL_PAGES = "2147479553"   # GTM's built-in "All Pages" trigger id


def t(key, value):
    return {"type": "TEMPLATE", "key": key, "value": value}


def b(key, value):
    return {"type": "BOOLEAN", "key": key, "value": "true" if value else "false"}


# ---- variables ----------------------------------------------------------------------------------
def attr_var(vid, attribute):
    return {"accountId": A, "containerId": C, "variableId": vid, "name": f"attr - {attribute}", "type": "aev",
            "parameter": [b("setDefaultValue", True), t("defaultValue", "(not set)"),
                          t("varType", "ATTRIBUTE"), t("attribute", attribute)]}


def dlv(vid, name):
    return {"accountId": A, "containerId": C, "variableId": vid, "name": f"DLV - {name}", "type": "v",
            "parameter": [t("dataLayerVersion", "2"), b("setDefaultValue", False), t("name", name)]}


variables = [
    {"accountId": A, "containerId": C, "variableId": "1", "name": "Const - GA4 Measurement ID", "type": "c",
     "parameter": [t("value", GA4_ID)]},
    attr_var("2", "data-project"),
    attr_var("3", "data-link-type"),
    attr_var("4", "data-method"),
    dlv("5", "filter_name"),
    dlv("6", "results_shown"),
]

builtins = ["CLICK_ELEMENT", "CLICK_URL", "CLICK_TEXT", "PAGE_PATH", "SCROLL_DEPTH_THRESHOLD",
            "SCROLL_DEPTH_UNITS", "SCROLL_DEPTH_DIRECTION"]
builtin_names = {"CLICK_ELEMENT": "Click Element", "CLICK_URL": "Click URL", "CLICK_TEXT": "Click Text",
                 "PAGE_PATH": "Page Path", "SCROLL_DEPTH_THRESHOLD": "Scroll Depth Threshold",
                 "SCROLL_DEPTH_UNITS": "Scroll Depth Units", "SCROLL_DEPTH_DIRECTION": "Scroll Direction"}


# ---- triggers -----------------------------------------------------------------------------------
def link_trigger(tid, name, selector):
    return {"accountId": A, "containerId": C, "triggerId": tid, "name": name, "type": "LINK_CLICK",
            "filter": [{"type": "CSS_SELECTOR", "parameter": [t("arg0", "{{Click Element}}"), t("arg1", selector)]}],
            "waitForTags": {"type": "BOOLEAN", "value": "false"},
            "checkValidation": {"type": "BOOLEAN", "value": "false"},
            "waitForTagsTimeout": {"type": "TEMPLATE", "value": "2000"},
            "uniqueTriggerId": {"type": "TEMPLATE"}}


triggers = [
    link_trigger("10", "Link - project click", '[data-track="project_click"]'),
    link_trigger("11", "Link - resume download", '[data-track="resume_download"]'),
    link_trigger("12", "Link - contact click", '[data-track="contact_click"]'),
    {"accountId": A, "containerId": C, "triggerId": "13", "name": "CE - project_filter", "type": "CUSTOM_EVENT",
     "customEventFilter": [{"type": "EQUALS", "parameter": [t("arg0", "{{_event}}"), t("arg1", "project_filter")]}]},
    {"accountId": A, "containerId": C, "triggerId": "14", "name": "Scroll - 25/50/75/90%", "type": "SCROLL_DEPTH",
     "parameter": [b("verticalThresholdOn", True), t("verticalThresholdUnits", "PERCENT"),
                   t("verticalThresholdsPercent", "25,50,75,90"), b("horizontalThresholdOn", False),
                   t("triggerStartOption", "WINDOW_LOAD")]},
]


# ---- tags ---------------------------------------------------------------------------------------
def ga4_event(tid, name, event, trigger, params):
    table = [{"type": "MAP", "map": [t("parameter", k), t("parameterValue", v)]} for k, v in params.items()]
    return {"accountId": A, "containerId": C, "tagId": tid, "name": name, "type": "gaawe",
            "parameter": [b("sendEcommerceData", False), b("enhancedUserId", False), t("eventName", event),
                          t("measurementIdOverride", "{{Const - GA4 Measurement ID}}"),
                          {"type": "LIST", "key": "eventSettingsTable", "list": table}],
            "firingTriggerId": [trigger], "tagFiringOption": "ONCE_PER_EVENT",
            "monitoringMetadata": {"type": "MAP"}, "consentSettings": {"consentStatus": "NOT_SET"}}


tags = [
    {"accountId": A, "containerId": C, "tagId": "100", "name": "GA4 - Google tag (config)", "type": "googtag",
     "parameter": [t("tagId", "{{Const - GA4 Measurement ID}}")], "firingTriggerId": [ALL_PAGES],
     "tagFiringOption": "ONCE_PER_EVENT", "monitoringMetadata": {"type": "MAP"},
     "consentSettings": {"consentStatus": "NOT_SET"}},
    ga4_event("101", "GA4 event - project_click", "project_click", "10",
              {"project_name": "{{attr - data-project}}", "link_type": "{{attr - data-link-type}}",
               "link_url": "{{Click URL}}"}),
    ga4_event("102", "GA4 event - resume_download", "resume_download", "11",
              {"link_url": "{{Click URL}}", "page_path": "{{Page Path}}"}),
    ga4_event("103", "GA4 event - contact_click", "contact_click", "12",
              {"contact_method": "{{attr - data-method}}", "link_url": "{{Click URL}}"}),
    ga4_event("104", "GA4 event - project_filter", "project_filter", "13",
              {"filter_name": "{{DLV - filter_name}}", "results_shown": "{{DLV - results_shown}}"}),
    ga4_event("105", "GA4 event - scroll_depth", "scroll_depth", "14",
              {"percent_scrolled": "{{Scroll Depth Threshold}}"}),
]

container = {
    "exportFormatVersion": 2,
    "exportTime": "2026-12-01 19:00:00",
    "containerVersion": {
        "path": f"accounts/{A}/containers/{C}/versions/0", "accountId": A, "containerId": C,
        "containerVersionId": "0",
        "container": {"path": f"accounts/{A}/containers/{C}", "accountId": A, "containerId": C,
                      "name": "kayv26.github.io", "publicId": "GTM-KHSZX7PT", "usageContext": ["WEB"]},
        "tag": tags, "trigger": triggers, "variable": variables,
        "builtInVariable": [{"accountId": A, "containerId": C, "type": k, "name": builtin_names[k]} for k in builtins],
    },
}

out = Path(__file__).with_name("GTM-KHSZX7PT_container.json")
out.write_text(json.dumps(container, indent=2), encoding="utf-8")
print(f"wrote {out.name}: {len(tags)} tags, {len(triggers)} triggers, {len(variables)} variables")
