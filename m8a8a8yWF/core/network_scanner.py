import nmap
import socket

class NetworkScanner:
    def __init__(self, target_range="192.168.1.0/24"):
        self.target_range = target_range
        self.scanner = nmap.PortScanner()

    def scan(self, args="-sP"):
        """
        Perform a network scan.
        args: nmap arguments (default -sP for ping scan)
        """
        try:
            self.scanner.scan(hosts=self.target_range, arguments=args)
            hosts_list = []
            for host in self.scanner.all_hosts():
                hosts_list.append({
                    'ip': host,
                    'hostname': self.scanner[host].hostname(),
                    'state': self.scanner[host].state(),
                    'mac': self.scanner[host]['addresses'].get('mac', 'Unknown'),
                    'vendor': self.scanner[host]['vendor'].get(self.scanner[host]['addresses'].get('mac'), 'Unknown')
                })
            return hosts_list
        except Exception as e:
            return {"error": str(e)}

    def scan_ports(self, target_ip, ports="1-1000"):
        try:
            self.scanner.scan(target_ip, ports)
            return self.scanner[target_ip]
        except Exception as e:
            return {"error": str(e)}
