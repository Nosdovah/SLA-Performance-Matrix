import requests
import json
import logging
import argparse
from typing import List, Dict

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')

class VendorSecurityScanner:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.results = []

    def check_cors_headers(self):
        """Checks if CORS headers are excessively permissive."""
        logging.info("Running CORS Header Check...")
        try:
            response = requests.options(self.base_url)
            access_control_origin = response.headers.get('Access-Control-Allow-Origin')
            
            if access_control_origin == '*':
                self._log_issue("CORS", "Excessively permissive CORS header (Access-Control-Allow-Origin: *)")
            else:
                logging.info(f"[OK] CORS headers seem secure or restricted: {access_control_origin}")
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to check CORS: {e}")

    def check_exposed_env_files(self):
        """Checks for commonly exposed configuration files."""
        logging.info("Checking for exposed environment files...")
        common_paths = ['/.env', '/config.json', '/.git/config', '/phpinfo.php']
        
        for path in common_paths:
            url = f"{self.base_url}{path}"
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    self._log_issue("EXPOSED_FILE", f"Found potentially sensitive file exposed at: {url}")
                else:
                    logging.info(f"[OK] Path {path} is not accessible (Status: {response.status_code})")
            except requests.exceptions.RequestException as e:
                logging.error(f"Failed to check path {path}: {e}")

    def check_sql_injection_endpoints(self, endpoints: List[str]):
        """Basic check for simple SQL injection vulnerabilities on given endpoints."""
        logging.info("Running Basic SQL Injection Check...")
        payloads = ["'", "\"", "1=1", "' OR '1'='1"]
        
        for endpoint in endpoints:
            url = f"{self.base_url}{endpoint}"
            for payload in payloads:
                # Appending payload to URL params as a naive check
                # In a real scenario, this needs to be mapped to specific query parameters
                test_url = f"{url}?id={payload}&query={payload}"
                try:
                    response = requests.get(test_url, timeout=5)
                    # Check if error message contains common SQL syntax errors
                    if "syntax error" in response.text.lower() or response.status_code == 500:
                        self._log_issue("SQL_INJECTION", f"Potential SQL injection vulnerability at {test_url}")
                except requests.exceptions.RequestException as e:
                    logging.error(f"Failed to check SQL injection at {test_url}: {e}")
                    
    def _log_issue(self, issue_type: str, details: str):
        """Logs a security issue and stores it in the results."""
        logging.warning(f"[{issue_type}] {details}")
        self.results.append({
            "type": issue_type,
            "details": details
        })

    def generate_report(self):
        """Generates a JSON summary of findings."""
        report = {
            "target": self.base_url,
            "issues_found": len(self.results),
            "findings": self.results
        }
        
        with open("security_report.json", "w") as f:
            json.dump(report, f, indent=4)
            
        logging.info(f"Security scan complete. Found {len(self.results)} issues. Report saved to security_report.json.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Security & Compliance Guardrail for AV-PAP")
    parser.add_argument("--url", type=str, required=True, help="Base URL of the vendor staging site")
    args = parser.parse_args()

    scanner = VendorSecurityScanner(args.url)
    
    # Run Checks
    scanner.check_cors_headers()
    scanner.check_exposed_env_files()
    
    # Example endpoints to test for simple SQLi
    endpoints_to_test = ["/api/v1/products", "/api/v1/users"]
    scanner.check_sql_injection_endpoints(endpoints_to_test)
    
    scanner.generate_report()
