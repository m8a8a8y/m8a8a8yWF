import nmap

class VulnScanner:
    def __init__(self):
        self.scanner = nmap.PortScanner()

    def scan_vulns(self, target_ip, ports="1-1000", script="vuln"):
        """
        Scan for vulnerabilities using Nmap NSE scripts.
        """
        try:
            # -sV: Version detection
            # --script: Use NSE scripts
            arguments = f"-sV --script {script} -p {ports}"
            self.scanner.scan(target_ip, arguments=arguments)

            # Parse results slightly for better consumption
            results = {}
            if target_ip in self.scanner.all_hosts():
                host_data = self.scanner[target_ip]
                results['hostnames'] = host_data.get('hostnames', [])
                results['state'] = host_data.state()
                results['ports'] = {}

                for proto in host_data.all_protocols():
                    lport = host_data[proto].keys()
                    for port in lport:
                        port_data = host_data[proto][port]
                        results['ports'][port] = {
                            'state': port_data['state'],
                            'service': port_data['name'],
                            'version': port_data.get('product', '') + " " + port_data.get('version', ''),
                            'script_output': port_data.get('script', {})
                        }
            return results
        except Exception as e:
            return {"error": str(e)}
