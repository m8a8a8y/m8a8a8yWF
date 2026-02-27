from scapy.all import sniff, Dot11, Dot11Beacon, Dot11Elt
import threading
import time
import re
import os
import subprocess

class WifiScanner:
    def __init__(self, interface="wlan0mon"):
        self.interface = interface
        self.networks = {}
        self.scanning = False
        self.thread = None
        self.channel_hopper_thread = None

    def packet_handler(self, pkt):
        if pkt.haslayer(Dot11Beacon):
            bssid = pkt[Dot11].addr2
            ssid = pkt[Dot11Elt].info.decode(errors="ignore")
            try:
                channel = int(ord(pkt[Dot11Elt:3].info))
            except:
                channel = 0

            crypto = set()
            cap = pkt.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}")
            if re.search("privacy", cap):
                crypto.add("WEP")
            if pkt.haslayer(Dot11Elt):
                if pkt.type == 0 and pkt.subtype == 8:
                    if (pkt.haslayer(Dot11Elt) and (pkt.ID == 48)):
                        crypto.add("WPA2")
                    if (pkt.haslayer(Dot11Elt) and (pkt.ID == 221) and pkt.info.startswith(b'\x00P\xf2\x01\x01\x00')):
                        crypto.add("WPA")

            if bssid not in self.networks:
                self.networks[bssid] = {
                    "ssid": ssid,
                    "bssid": bssid,
                    "channel": channel,
                    "crypto": list(crypto) if crypto else ["OPEN"],
                    "signal": pkt.dBm_AntSignal if hasattr(pkt, "dBm_AntSignal") else -100
                }

    def start_scan(self):
        self.scanning = True
        self.networks = {}
        self.thread = threading.Thread(target=self._scan)
        self.thread.daemon = True
        self.thread.start()

        self.channel_hopper_thread = threading.Thread(target=self._hop_channels)
        self.channel_hopper_thread.daemon = True
        self.channel_hopper_thread.start()

    def _hop_channels(self):
        # Hop channels every 0.5 seconds
        channel = 1
        while self.scanning:
            try:
                # Using iwconfig to switch channels. Note: Requires root permissions in real deployment.
                # In sandbox, this will likely fail but won't crash the app due to try/except.
                subprocess.run(["iwconfig", self.interface, "channel", str(channel)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                channel = channel + 1 if channel < 14 else 1
                time.sleep(0.5)
            except Exception:
                # If hopping fails (e.g., no permissions or not supported), just sleep
                time.sleep(1)

    def _scan(self):
        try:
            sniff(iface=self.interface, prn=self.packet_handler, store=0, stop_filter=lambda x: not self.scanning)
        except Exception as e:
            print(f"Error scanning: {e}")
            self.scanning = False

    def stop_scan(self):
        self.scanning = False
        if self.thread:
            self.thread.join(timeout=1)
        if self.channel_hopper_thread:
            self.channel_hopper_thread.join(timeout=1)

    def get_results(self):
        return list(self.networks.values())
