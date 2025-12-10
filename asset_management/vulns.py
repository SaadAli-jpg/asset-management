import requests

def get_high_critical_vulns(os_name, version):
    keyword = f"{os_name} {version}"
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    params = {"keywordSearch": keyword}

    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    results = []
    for item in data.get("vulnerabilities", []):
        cve = item.get("cve", {})
        cve_id = cve.get("id")
        severity = None
        description = ""

        metrics = cve.get("metrics", {})
        if "cvssMetricV31" in metrics:
            severity = metrics["cvssMetricV31"][0]["cvssData"]["baseSeverity"]
        elif "cvssMetricV3" in metrics:
            severity = metrics["cvssMetricV3"][0]["cvssData"]["baseSeverity"]

        descs = cve.get("descriptions", [])
        if descs:
            description = descs[0].get("value", "")

        if severity in ("HIGH", "CRITICAL"):
            results.append({
                "cve_id": cve_id,
                "severity": severity,
                "description": description
            })

    return results
