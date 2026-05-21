import os
from datetime import datetime

class ReportGenerator:
    def __init__(self, db_connection=None):
        # In a full implementation, you would connect to Postgres/Turso here
        self.db_connection = db_connection
        
    def fetch_metrics(self):
        """Mock fetching data from PostgreSQL."""
        # Replace this with actual SQL queries to `daily_sla_aggregations`
        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_requests": 150,
            "successful_requests": 142,
            "average_latency_ms": 350.5,
            "uptime_percentage": 94.67,
            "security_issues": 2,
            "failing_endpoints": [
                {"url": "/api/v1/checkout", "error_rate": "15%", "avg_latency": "1200ms"}
            ]
        }
        
    def generate_markdown(self):
        """Generates a Markdown report from the metrics."""
        metrics = self.fetch_metrics()
        date_str = metrics["date"]
        
        status = "🔴 AT RISK" if metrics["uptime_percentage"] < 99.0 else "🟢 HEALTHY"
        
        markdown_content = f"""# 📊 AV-PAP Daily SLA & Performance Report
**Date:** {date_str}
**Overall Status:** {status}

## 1. SLA Performance Overview
* **Uptime Percentage:** {metrics['uptime_percentage']}% (Target: 99.9%)
* **Average Latency:** {metrics['average_latency_ms']}ms
* **Total Probes:** {metrics['total_requests']}
* **Failed Requests:** {metrics['total_requests'] - metrics['successful_requests']}

## 2. Security & Compliance Guardrail
* **Active Security Issues:** {metrics['security_issues']}
* **Note:** *Review `security_report.json` for detailed vulnerability logs.*

## 3. High-Risk Endpoints (Latency/Errors)
"""
        if metrics["failing_endpoints"]:
            for ep in metrics["failing_endpoints"]:
                markdown_content += f"- **{ep['url']}** - Error Rate: {ep['error_rate']} | Avg Latency: {ep['avg_latency']}\n"
        else:
            markdown_content += "- All monitored endpoints are operating within acceptable parameters.\n"
            
        markdown_content += "\n---\n*Generated automatically by AV-PAP (Automated Vendor SLA & Performance Audit Pipeline)*\n"
        
        filename = f"report_{date_str}.md"
        with open(filename, "w") as f:
            f.write(markdown_content)
            
        print(f"Generated compliance report: {filename}")

if __name__ == "__main__":
    generator = ReportGenerator()
    generator.generate_markdown()
